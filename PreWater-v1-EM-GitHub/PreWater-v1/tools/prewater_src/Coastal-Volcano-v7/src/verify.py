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
    for a in range(COUNT):
        rows=list(arc(read(f'arc/stage/m42d/a{a:02}.arc')))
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
                j=struct.unpack_from('<I',lib,w[13]+(88 if w[2]==608 else 124))[0]-1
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
from navigation import obstacles
def approach_checks(exits,arrivals,rows):
    # Test serialized cylinders along each reverse arrival's path back out.
    # Require smooth floors and body clearance through, not just up to, the rim.
    checks=[]
    for (u,v,no),(p,r,h) in sorted(exits.items()):
        start=np.array(DROPS[u,v,no][0],float) if (u,v,no) in DROPS else arrivals[v,u]
        if (u,v)==(3,4):
            from shorecheck import ledges
            checks.append(ledges(rows,start,p,r,h))
            continue
        axis=p-start
        axis[1]=0.
        gap=np.linalg.norm(axis)-r
        axis/=np.linalg.norm(axis)
        assert gap>200
        side=np.array([-axis[2],0.,axis[0]])
        tri,ix,att=geom(u)
        valid=tri[((att[ix,2]&0x8000)==0)&((att[ix,1]!=4) if u==6 else True)]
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
    rows=list(arc(read('loc/arc/stage/map_com/m42.arc')))
    exits={};arrivals={};triangles={};hits=0
    for n,t,d in rows:
        if t not in (sbc.T_SBC,0x65375d5):continue
        a=int(re.search(r'm05a(\d\d)',n)[1])
        if a>=COUNT:continue
        if t==sbc.T_SBC:
            s=sbc.parse(d)
            assert s['gridmem']==sbc.grid_mem(s) and sbc.write_gu(s)==d
            assert sbc.build_aabbs(s)==s['aabb']
            assert s['nG']>np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,9].max()
            if n.endswith(('-w00','-g00')):
                v=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
                ix=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:9]
                original=geom(a,n.endswith('w00'))[0]
                tri=v[ix]
                if a==4 and n.endswith('-w00'):
                    _,indices,groups=geom(a,True)
                    flags=groups[indices,3]>>8
                    assert [p['id'] for p in s['parts']]==[0,1,3]
                    for part in s['parts']:
                        _,_,j,k,o,nv=part['pairs']
                        ids=ix[j:j+k].astype(int)
                        assert ids.max()<nv
                        assert np.array_equal(v[o+ids],original[flags=={0:0,1:1,3:2}[part['id']]])
                elif a==3 and n.endswith('-w00'):
                    # Only the helpers above the climb are adapted. All other
                    # walls including the actual climb faces remain exact.
                    groups=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,9]
                    assert np.array_equal(tri[groups!=6],original[geom(a,True)[1]<6])
                    assert s['grids'][0]['raw']==sbc.build_grid(s,0,s['grids'][0]['nx'],s['grids'][0]['nz'])['raw']
                else:assert np.array_equal(tri,original)
                if n.endswith('-g00'):triangles[a]=tri.astype(float)
            hits+=1
        else:
            pts,ex,arr,_=sizes(d,[28,28,20,24],24)
            if a==0:assert [r[16] for r in pts]==[0,1,2]
            for r in ex:
                no=int((a,r[17],0) in exits)
                exits[a,r[17],no]=np.array(struct.unpack_from('<3f',r,4)),*struct.unpack_from('<ff',r,20)
            for r in arr:
                assert (r[17],a) not in arrivals
                arrivals[r[17],a]=np.array(struct.unpack_from('<3f',r,4))
    assert hits==55 and len(triangles)==COUNT and len(exits)==32
    assert set(arrivals)=={(u,v) for u,v,i in exits}|{(255,0)}
    native=list(routes(ELF.read_bytes()))
    assert Counter((u,v) for u,v,i in exits)==Counter((u,v) for u,v,*_ in native)
    for u,v,*_,pt,yaw in native:
        if (u,v)==(10,8) and pt[1]>1000:continue
        assert np.allclose(arrivals[u,v][::2],pt[::2])
    for a in range(COUNT):
        reach={a}
        for _ in range(COUNT):reach.update(v for u,v,i in exits if u in reach)
        assert len(reach)==COUNT
    for (u,v),p in arrivals.items():
        floorhits=vertical(triangles[v],p[0],p[2])
        assert min(abs(p[1]-floorhits-5))<.02,(u,v)
        assert obstacles(v,p)>80,(u,v)
        for (k,d,_),(q,r,h) in exits.items():
            if v!=k:continue
            assert np.linalg.norm((p-q)[::2])>r+50 or not 0<=p[1]-q[1]<=h,(u,v,d)
    checks=approach_checks(exits,arrivals,rows)
    for row in checks:
        assert min(row[3:])>=80,row
        print('Exit',*row)
    print('55 collision files, 32 departures, 31 directed links and a path to camp for every room.')
    import navigation,waypoint
    node_count=link_count=0
    for name,kind,raw in rows:
        if kind!=0x5f36b659:continue
        a=int(name[-2:])
        if a>=COUNT:continue
        data=waypoint.parse(raw)
        assert waypoint.build(data)==raw
        nodes=data['nodes']
        if not nodes:assert a not in tour.wildlife();continue
        node_count+=len(nodes)
        connected={0}
        for i,node in enumerate(nodes):
            for j,*_ in node['links']:
                if j<i:continue
                assert navigation.visible(a,np.array(node['pos']),np.array(nodes[j]['pos']))
                link_count+=1
        for _ in nodes:
            for i in tuple(connected):connected.update(j for j,*_ in nodes[i]['links'])
        assert len(connected)==len(nodes)
    print('Small monster navigation',node_count,'nodes',link_count,'links')
    # Read the actual serialized item tables and placement groups from the update.
    ipl=next(b for n,t,b in rows if t==0x25fd693f and n.endswith('_g'))
    n,l,off,m,ll=struct.unpack_from('<5I',ipl,16)
    assert n==25 and m==26 and off==l and len(ipl)==36+l+ll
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
    def spot(a,b):
        p=np.array(struct.unpack_from('<3f',b));radius,h=struct.unpack_from('<ff',b,12)
        assert abs(floor(a,p)-p[1])<66 and h>0 and radius>0
        tri,ix,att=geom(a)
        valid=tri[(att[ix,2]&0x8000)==0]
        def usable(k,ang):
            q=p+[radius*k*np.cos(ang),0,radius*k*np.sin(ang)]
            hits=vertical(valid,q[0],q[2])
            if not len(hits):return False
            q[1]=min(hits,key=lambda h:abs(h-p[1]))
            if abs(q[1]-p[1])>h*.8 or obstacles(a,q)<80:return False
            return all(u!=a or np.linalg.norm((q-pos)[::2])>r+45 or not 0<q[1]-pos[1]<height for (u,v,no),(pos,r,height) in exits.items())
        assert any(usable(k,j*np.pi/12) for k in [0.,.70,.9,.98] for j in range(24 if k else 1)),(a,p)
    for a in range(COUNT):
        fixed=records(f,a,36)
        assert all(x[0]<n and 0<x[29]<=x[28] for x in fixed)
        count['fixed']+=len(fixed)
        for z in fixed:spot(a,z[4:])
        gp,gt=records(p,a,8),records(t,a,8)
        assert len(gp)==len(gt)
        count['group']+=len(gp)
        for pos,opts in zip(gp,gt):
            o,c=struct.unpack('<II',pos)
            assert o+c*28<=len(p)
            for j in range(c):spot(a,p[o+28*j:])
            count['candidate']+=c
            o,c=struct.unpack('<II',opts);choices=[t[k:k+6] for k in range(o,o+c*6,6)]
            assert sum(e[0] for e in choices)==100
            assert all(e[1]<m and 0<e[3]<=e[2] for e in choices)
    print('Gathering',dict(count),'All 51 item pools sum to 100%.')
    q=list(arc(read('loc/arc/quest/q0011197.arc')))
    b=next(b for k,t,b in q if k.endswith('z_m05d_11197'))
    assert b==tour.small()
    small=Counter()
    names=dict(tour.SPECIES.values());names[0x100b]='Ioprey'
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
            for (u,v,no),(qpos,r,h) in exits.items():
                if u==a:assert np.linalg.norm((p-qpos)[::2])>r+100
            small[names[ii]]+=1
    assert small=={'Ioprey':2,'Slagtoth':5,'Melynx':4,'Bnahabra':3,'Rhenoplos':2,'Uroktor':5}
    print('Small monster spawn points',dict(small))
    box=next(b for k,t,b in q if k.endswith('supp_0011197'))
    assert struct.unpack_from('<8H',box,24)==(1734,1)*4
    print('4 Paw Pass Tickets in supply group one')

def test(src,prev,folder):
    import check
    from climate import gu_tracks
    with zipfile.ZipFile(src) as base,zipfile.ZipFile(prev) as old,zipfile.ZipFile(folder/UPDATE) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==247
        read=lambda n:z.read(ROOT+NX+n)
        prior=lambda n:(old if ROOT+n in old.namelist() else base).read(ROOT+n)
        print(port.quest(lambda name:z.read(ROOT+name),tour.Q))
        print('Testing the V8 module and new handlers in Unicorn')
        module=z.read(ROOT+MODULE)
        check.exercise(old.read(ROOT+MODULE),module,mapui.images()[0])
        check.tour_pass(module,prior,read)
        validate_geo(read)
        validate_models(read)
        rows=list(arc(read('loc/arc/stage/map_com/m42.arc')))
        climate=list(next(d for n,t,d in rows if t==0x6ff78212)[18::20])
        assert climate[:COUNT]==land.temperatures(ELF.read_bytes())
        print('Heat by area',dict(sorted(zip(DISPLAY,climate))))
        for a in range(COUNT):
            light=next(b for n,t,b in arc(read(f'arc/stage/m42d/a{a:02}.arc')) if n.endswith('-f') and t==0x4c0db839)
            for parent,key,typ,num,o in gu_tracks(light):
                if (parent=='HazeFilter' and key in ('Draw','Move')) or (parent=='BloomFilter' and key=='Draw') or key=='mLensFlare':assert light[o]==0
        print('No active moving heat haze, lens flare or bloom. All checks passed.')
if __name__=='__main__':test(*map(Path,sys.argv[1:]))
