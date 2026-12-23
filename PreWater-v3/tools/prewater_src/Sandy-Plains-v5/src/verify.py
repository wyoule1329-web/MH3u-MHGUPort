from release import *
import sbc,mod,tower,gather
from port import arc
from collections import Counter
import re
def sizes(b,sizes,pos):
    for size in sizes:
        n=struct.unpack_from('<I',b,pos)[0];pos+=4
        yield [b[i:i+size] for i in range(pos,pos+n*size,size)]
        pos+=n*size
    assert pos==len(b)
def validate_models(read):
    count=Counter()
    for a in range(12):
        rows=list(arc(read(f'arc/stage/m40d/a{a:02}.arc')))
        data={(k,t):b for k,t,b in rows}
        assert len(data)==len(rows)
        for n,t,b in rows:
            if t==tower.TEX:
                im=tex.decode(b)
                assert im.shape[-1]==4
                count['textures']+=1
            if t!=tower.MOD:continue
            obj=mod.parse(b)
            lib=data[n,tower.MRL]
            magic,ver,nm,nt,_,to,mo=struct.unpack_from('<4s6I',lib)
            assert nm==len(obj['material_names'])
            for i,s in enumerate(obj['material_names']):
                w=struct.unpack_from('<15I',lib,mo+60*i)
                assert w[1]==tower.namehash(s)
                j=struct.unpack_from('<I',lib,w[13]+124)[0]-1
                assert 0<=j<nt
                key=lib[to+76*j+12:to+76*j+76].split(b'\0')[0].decode().replace('\\','/')
                assert (key,tower.TEX) in data
            pos=np.frombuffer(obj['vb'],'u1').reshape(-1,24)[:,:12].copy().view('<f4')
            assert np.isfinite(pos).all()
            for r in obj['mesh_list']:
                assert r['visible'] and r['material']<nm and r['stride']==24
                idx=np.frombuffer(obj['ib'],'<u2',r['numIndices']+1,r['indexStart']*2).reshape(-1,4)
                assert (idx[:,3]==65535).all()
                assert idx[:,:3].min()>=r['minV'] and idx[:,:3].max()<=r['maxV']<len(pos)
                if n.endswith(f'm05a{a:02}d'):
                    count['meshes']+=1;count['triangles']+=len(idx)
    print('Scene checks',dict(count))
def obstacles(a,p):
 t,i,att=geom(a,True)
 cm=(att[i,0]&65535)!=0x3f
 points=t[cm]
 seg=points[:,[0,1,2]];tail=points[:,[1,2,0]]
 u=(seg[:,:,1]>p[1]+80)!=(tail[:,:,1]>p[1]+80)
 k=seg[u];v=tail[u]-k
 coords=(k+v*((p[1]+80-k[:,1])/v[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
 b=coords[:,0];e=coords[:,1]-b
 dist=np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
 return min(dist,default=999)
def approach_checks(exits,arrivals):
    # Test serialized cylinders along each reverse arrival's path back out.
    # Require smooth floors and body clearance through, not just up to, the rim.
    checks=[]
    for (u,v),(p,r,h) in sorted(exits.items()):
        start={(0,9):np.array([-1120.,18.,790.]),(10,8):np.array([-3700.,-20.,-1170.])}.get((u,v),arrivals.get((v,u)))
        axis=p-start
        axis[1]=0.
        gap=np.linalg.norm(axis)-r
        axis/=np.linalg.norm(axis)
        assert gap>200
        side=np.array([-axis[2],0.,axis[0]])
        tri,ix,att=geom(u)
        valid=tri[(att[ix,2]&0x8000)==0]
        def walk(offset):
            last=start[1];margin=9999
            for s in np.linspace(0,gap+105,16):
                point=start+axis*s+side*offset
                floors=vertical(valid,point[0],point[2])
                if not len(floors):return -1
                point[1]=min(floors,key=lambda y:abs(y-last))
                if abs(point[1]-last)>55:return -2
                last=point[1]
                margin=min(margin,obstacles(u,point))
                if s>=gap and not (0<point[1]-p[1]<h*.5):return -3
            if np.linalg.norm((point-p)[::2])>=r-20:return -4
            return int(margin)
        lanes=[walk(x) for x in (-140.,-70.,0.,70.,140.)]
        checks.append((DISPLAY[u],DISPLAY[v],round(gap),*lanes))
    return checks

def validate_geo(read):
    rows=list(arc(read('loc/arc/stage/map_com/m40.arc')))
    exits={};arrivals={};triangles={};hits=0
    for n,t,d in rows:
        if t not in (sbc.T_SBC,0x65375d5):continue
        a=int(re.search(r'm05a(\d\d)',n)[1])
        if t==sbc.T_SBC:
            s=sbc.parse(d)
            assert s['gridmem']==sbc.grid_mem(s) and sbc.write_gu(s)==d
            assert sbc.build_aabbs(s)==s['aabb']
            assert s['nG']>np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,9].max()
            if n.endswith(('-w00','-g00')):
                v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
                tri=v[np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9]]
                assert np.array_equal(tri,geom(a,n.endswith('w00'))[0])
                if n.endswith('-g00'):triangles[a]=tri.astype(float)
            hits+=1
        else:
            pts,ex,arr,_=sizes(d,[28,28,20,24],24)
            if a==0:assert [r[16] for r in pts]==[0,1,2]
            for r in ex:
                assert (a,r[17]) not in exits
                exits[a,r[17]]=np.array(struct.unpack_from('<3f',r,4)),*struct.unpack_from('<ff',r,20)
            for r in arr:
                assert (r[17],a) not in arrivals
                arrivals[r[17],a]=np.array(struct.unpack_from('<3f',r,4))
    assert hits==60 and len(triangles)==12 and len(exits)==39
    assert set(arrivals)==set(exits)|{(255,0)}
    assert set(exits)=={(u,v) for u,v,*_ in routes(ELF.read_bytes())}
    for a in range(12):
        reach={a}
        for _ in range(12):reach.update(v for u,v in exits if u in reach)
        assert len(reach)==12
    for (u,v),p in arrivals.items():
        floorhits=vertical(triangles[v],p[0],p[2])
        assert min(abs(p[1]-floorhits-5))<.02,(u,v)
        assert obstacles(v,p)>80,(u,v)
        for (k,d),(q,r,h) in exits.items():
            if v!=k:continue
            assert np.linalg.norm((p-q)[::2])>r+50 or not 0<=p[1]-q[1]<=h,(u,v,d)
    for (u,v),(p,r,h) in exits.items():
        tri,ix,att=geom(u)
        vv=tri[(att[ix,2]&0x8000)==0].reshape(-1,3)
        rel=vv-p
        good=(rel[:,1]>=-50)&(rel[:,1]<h)
        assert np.min(np.linalg.norm(rel[good,::2],axis=1)-r)<-100,(u,v)
    checks=approach_checks(exits,arrivals)
    for row in checks:
        assert row[5]>=85 and sum(x>=70 for x in row[3:])>=3,row
        if row[0]==3:
            assert min(row[3:])>=250
            print('Area 3 to',row[1],'gap',row[2],'minimum wall clearance across five lines',min(row[3:]))
    print('39 floor approaches sampled from clear entry to 105 units past each trigger edge.')
    print('60 collision files, 39 distinct exits, 40 arrivals including start. All rooms have a graph path to camp.')
    # Read the actual serialized item tables and placement groups from the update.
    ipl=next(b for n,t,b in rows if t==0x25fd693f and n.endswith('_g'))
    n,l,off,m,ll=struct.unpack_from('<5I',ipl,16)
    assert n==22 and m==24 and off==l and len(ipl)==36+l+ll
    for pos,total in [(36,n),(36+off,m)]:
        for i in range(total):
            o,c=struct.unpack_from('<II',ipl,pos+8*i)
            assert sum(ipl[pos+o:pos+o+c*4:4])==100 and ipl[pos+o+c*4]==255
    ips=next(b for n,t,b in rows if t==0x52776ab1)
    def records(b,i,size):
        o,c=struct.unpack_from('<II',b,8*i)
        assert o+c*size<=len(b)
        return [b[j:j+size] for j in range(o,o+c*size,size)]
    l1,l2,l3=[struct.unpack_from('<I',ips,o)[0] for o in (24,36,48)]
    f,p,t=ips[52:52+l1],ips[52+l1:52+l1+l2],ips[52+l1+l2:]
    assert len(t)==l3
    count=Counter()
    for a in range(12):
        fixed=records(f,a,36)
        assert all(x[0]<n and 0<x[29]<=x[28] for x in fixed)
        count['fixed']+=len(fixed)
        gp,gt=records(p,a,8),records(t,a,8)
        assert len(gp)==len(gt)
        count['group']+=len(gp)
        for pos,opts in zip(gp,gt):
            o,c=struct.unpack('<II',pos)
            assert o+c*28<=len(p)
            count['candidate']+=c
            o,c=struct.unpack('<II',opts);choices=[t[k:k+6] for k in range(o,o+c*6,6)]
            assert sum(e[0] for e in choices)==100
            assert all(e[1]<m and 0<e[3]<=e[2] for e in choices)
    print('Gathering',dict(count),'All 46 item pools sum to 100%.')
    q=list(arc(read('loc/arc/quest/q0011199.arc')))
    b=next(b for k,t,b in q if k.endswith('z_m05d_11199'))
    assert b==tour.small()
    small=Counter()
    names=dict(tour.SPECIES.values())
    for a,o in enumerate(struct.unpack_from('<14I',b,8),1):
        if not o:continue
        assert b[o:o+4]==b'ESD\0'
        m=struct.unpack_from('<H',b,o+8)[0]
        for j in range(m):
            off=o+10+j*36
            ii,qty,pad,link,area,mode,state=struct.unpack_from('<H6B',b,off)
            assert area==a and 1<=qty<=99 and pad==205 and link==255 and mode==1
            p=np.array(struct.unpack_from('<fff',b,off+12))
            altitude=p[1]-floor(a,p)
            assert (65<altitude<450 if names[ii]=='Bnahabra' else abs(altitude)<.01)
            assert obstacles(a,p)>150
            for (u,v),(qpos,r,h) in exits.items():
                if u==a:assert np.linalg.norm((p-qpos)[::2])>r+100
            small[names[ii]]+=1
    assert small=={'Jaggi':5,'Jaggia':1,'Melynx':3,'Felyne':3,'Bnahabra':6,'Rhenoplos':5,'Aptonoth':2,'Delex':3,'Altaroth':3}
    print('Small monster spawn points',dict(small))
    box=next(b for k,t,b in q if k.endswith('supp_0011199'))
    assert struct.unpack_from('<8H',box,24)==(1734,1)*4
    print('4 Paw Pass Tickets in supply group one')
def check_stage(v,read):
    from climate import gu_tracks
    import catalogue
    def climate_bytes(arcdata):
        return list(next(d for n,t,d in arc(arcdata) if t==0x6ff78212)[18::20])
    tundra=climate_bytes(v.read(ROOT+NX+'loc/arc/stage/map_com/m38.arc'))
    assert tundra==[0,0,0,3,3,3,4,4,4,0]
    print('Existing Tundra temperatures unchanged:',tundra)
    new=climate_bytes(read('loc/arc/stage/map_com/m40.arc'))
    assert new==land.temperatures(ELF.read_bytes())==[0]*6+[1]*3+[0]*3
    for a in range(12):
        rows=list(arc(read(f'arc/stage/m40d/a{a:02}.arc')))
        light=next(d for n,t,d in rows if n.endswith('-f') and t==0x4c0db839)
        flags={(p,k):light[off] for p,k,typ,c,off in gu_tracks(light) if typ==11}
        assert flags['BloomFilter','Draw']==0 and not any(v for (p,k),v in flags.items() if k=='mLensFlare')
        assert not any(flags.get(('HazeFilter',key),0) for key in ('Draw','Move'))
        if a==1:
            view=next(tex.decode(d) for n,t,d in rows if n.endswith('/Lake_BM'))
            assert view.shape==(1024,4096,4) and not any('suimen' in n for n,t,d in rows)
    print('Heat in HUD 8, 9, 10. Haze disabled throughout. Bloom disabled. Lake backdrop decoded.')
    rows=list(arc(read('arc/stage/m40d/m40d.arc')))
    hidden=tracks=0
    for n,t,b in rows:
        if t==0x4c0db839:
            for _,key,_,_,pos in gu_tracks(b):
                if key=='mBasePos':tracks+=1
                if key in ('mBasePos','mPos','mCheckCapsulePos','mCameraCheckPos'):
                    assert struct.unpack_from('<f',b,pos+4)[0]==-20000.
        if t==tower.MOD:
            model=mod.parse(b)
            if 'stage/m18d/' in n:
                assert all(not row['visible'] for row in model['mesh_list'])
                assert not np.frombuffer(model['vb'],'u1').reshape(-1,24)[:,:12].any()
                hidden+=1
            else:
                assert n.endswith('m05d-item') and any(r['visible'] for r in model['mesh_list'])
    assert (hidden,tracks)==(8,7)
    assert v.read(ROOT+NX+'mhgu_de/delex.bin')[:4]==b'MH4P'
    assert len(v.read(ROOT+NX+'arc/enemy/ems049_00.arc'))>10000
    print('Seven foreign rock controllers below stage, all eight associated models have no drawable faces.')
    q=list(arc(read('loc/arc/quest/q0011199.arc')))
    box=next(b for k,t,b in q if k.endswith('supp_0011199'))
    assert struct.unpack_from('<8H',box,40)==(catalogue.itemnames().index('Cool Drink'),2)*4
    print('Eight Cool Drinks at quest start. Delex package and model present in base.')

def verify(src,dest):
    with zipfile.ZipFile(src) as v,zipfile.ZipFile(dest/UPDATE) as z,zipfile.ZipFile(dest/RESTORE) as restore:
        old=lambda p:v.read(ROOT+p)
        read=lambda p:z.read(ROOT+NX+p)
        check.tour_pass(z.read(ROOT+MODULE),old,read)
        assert len(z.infolist())==len(set(z.namelist()))==270
        assert not z.testzip() and not restore.testzip()
        assert set(v.namelist())&set(z.namelist())==set(restore.namelist())=={ROOT+TUNDRA,ROOT+MODULE}
        assert all(restore.read(p)==v.read(p) for p in restore.namelist())
        print(port.quest(lambda p:z.read(ROOT+p),11199))
        check.exercise(old(MODULE),z.read(ROOT+MODULE),mapui.images()[0])
        validate_geo(read)
        import huntcheck
        huntcheck.checks(read,z.read(ROOT+MODULE),obstacles,lambda k:old(NX+k))
        validate_models(read)
        check_stage(v,read)
        for l in LANGS:
            for i in range(12):
                ui=list(arc(read(f'{l}/arc/stage/mapUI/m40d/a{i:02}_ui_{l}.arc')))
                assert tex.decode(ui[0][2]).shape==(256,256,4)
        print('All checks passed. Console tests outstanding.')
if __name__=='__main__':verify(Path(sys.argv[1]),Path(sys.argv[2]))
