"""Repair walkable ground joins without modifying a collision sheet or texture."""
from collections import defaultdict
from struct import pack_into,unpack_from as u
import numpy as np
from build13 import floor
from surface14 import readmodel,unpacked,faces,FIELDS,MOD,MRL
from light15 import schedule,lighting,SDL
# Only terrain materials. Exclude scatter meshes, sky, decals on props and bones.
ROOTS={0:('b05','b14','b08'),1:('yuki','kusa','kouri'),2:('kouri','jimen','kabe'),
 3:('kouri','jimen','yuki','iwa','kabe'),4:('jimen','kabe'),5:('jimen','kabe','bD','bH'),
 6:('b01','b13','b18','b27','b32','b36'),7:('b01','b02','b05','b08','b11','b18','b21'),
 8:('yuki','jimen','iwa'),9:('yuki','iwa','jimen')}
# Additional coplanar ground blends. Pinned to adjacent solid charts at full coverage.
BLENDS={0:[53,54],1:[69,78,80,81,82],2:[18,59,62],3:[29,38],
        4:[24,25,26,27,28,29,30,32,34,35,36,37,38],5:[35,44,47,48,49,63,65,66,67,77],
        6:[24,26,30,31,32],7:[40,41,42,44,45,47,48,62,63,64,65,66,78,82,85,97],
        8:[45],9:[17,31]}
def ice_patch(meshes):
    # The little inlay between jimen4 and kouri has a blank material and
    # constant (0,1) UVs. Continue the ice projection across its entire extent.
    h=meshes[68];src=meshes[27]
    assert h['tex']=='' and src['tex']=='kouri' and len(h['tri'])==19
    a,b=np.where(np.linalg.norm(src['pos'][:,None,:]-h['pos'],axis=2)<.02)
    xy=lambda m:np.column_stack([m['pos'][:,::2],np.ones(len(m['v']))])
    coeff=np.linalg.lstsq(xy(src)[a],src['uv'][a].astype(float),rcond=None)[0]
    fit=xy(h)@coeff
    assert len(a)==17 and abs(fit[b]-src['uv'][a]).max()<.004
    h['uv'][:]=fit
    h['uv'][b]=src['uv'][a]
    h['v'][:,20:23]=np.rint(src['v'][a,20:23].mean(0))
    h['v'][b,20:23]=src['v'][a,20:23]
    h['tex']=src['tex'];h['material']=src['material']
def edge(p,q):return (p,q) if p<q else (q,p)
def chart(meshes,area):
    es=defaultdict(list);points=defaultdict(list)
    for j,h in enumerate(meshes):
        if h['mat'][7]>>24!=0x8c or not h['visible'] or not h['tex'].startswith(ROOTS[area]):continue
        xyz=list(map(tuple,h['pos']))
        for k,v in enumerate(xyz):points[v].append((j,k))
        for a,b,c in h['tri'].tolist():
            if len({xyz[a],xyz[b],xyz[c]})<3:continue
            for x,y,z in ((a,b,c),(b,c,a),(c,a,b)):
                es[edge(xyz[x],xyz[y])].append((j,x,y,z))
    return es,points
def join(meshes,points):
    # Match duplicated vertices on continuous ground, including UV seams,
    # without rounding the authored X/Z positions or blending cliff normals.
    count=0
    for p,els in points.items():
        if len(els)<2 or abs(p[1])>1000 or p[0]**2+p[2]**2>7300**2:continue
        els=[(j,x)for j,x in els if meshes[j]['norm'][x,1]>.64]
        if len(els)<2:continue
        ns=np.array([meshes[j]['norm'][x]for j,x in els])
        if np.min(ns@ns.T)<.87:continue
        rgb=np.array([meshes[j]['v'][x,20:23]for j,x in els])
        if np.ptp(rgb,axis=0).max()==0 and (ns==ns[0]).all():continue
        n=ns.mean(0);n/=np.linalg.norm(n)
        a,b,c=np.rint((n+1)*511.5).clip(0,1023).astype(int).tolist()
        col=np.rint(rgb.mean(0)).astype('u1')
        for j,x in els:
            v=meshes[j]['v'][x]
            v[20:23]=col
            fmt=(int(v[15])>>6)<<30
            v[12:16]=np.frombuffer((a|(b<<10)|(c<<20)|fmt).to_bytes(4,'little'),'u1')
        count+=1
    return count
def overlays(i,meshes,points,es):
    # Map a v14 lifted vertex back to its original shared edge. Do not
    # quantize XYZ, or move an edge onto a different layer of terrain.
    byxz=defaultdict(list)
    for p in points:byxz[p[0],p[2]].append(p)
    matched=lifted=0
    for j in list(FIELDS.get(i,{}))+BLENDS[i]:
        h=meshes[j];n=h['norm'];p=h['pos']
        assert h['mat'][3]==0x23baf188 and h['mat'][7]>>24==143
        old=FIELDS.get(i,{}).get(j,('',0))[1]
        linked={}
        for x,(a,b,c) in enumerate(p):
            if n[x,1]<.49 or abs(b)>920 or a*a+c*c>7600**2:continue
            if old:
                expected=b-old*np.clip((n[x,1]-.30)/.45,0,1)*np.clip((1200-abs(b))/480,0,1)
            else:expected=b
            for q in byxz.get((a,c),()):
                if abs(q[1]-expected)<.009:
                    linked[x]=q;break
        fixed=set()
        for a,b,c in h['tri'].tolist():
            for x,y in ((a,b),(b,c),(c,a)):
                if x not in linked or y not in linked or min(h['v'][x,23],h['v'][y,23])<249:continue
                pa,pb=linked[x],linked[y]
                for l,u1,u2,_ in es.get(edge(pa,pb),()):
                    dst=meshes[l]
                    if dst['tex']!=h['tex']:continue
                    if tuple(dst['pos'][u1])!=pa:u1,u2=u2,u1
                    du=dst['uv'][[u1,u2]].astype(float)-h['uv'][[x,y]]
                    du-=np.rint(du)
                    if np.max(abs(du))>.10:continue
                    h['uv'][[x,y]]=h['uv'][[x,y]].astype(float)+du
                    h['v'][[x,y],12:16]=dst['v'][[u1,u2],12:16]
                    h['v'][[x,y],20:23]=dst['v'][[u1,u2],20:23]
                    fixed.update([pa,pb])
                    break
        if fixed or (not old and linked):h['expand']=2.
        for x,q in linked.items():
            if q in fixed:
                # Taper the gap at the seam, with slight depth clearance
                # even when all three corners meet the same base material.
                p[x,1]=q[1]+.13
                matched+=1
            elif not old:
                p[x,1]+=min(1.,(n[x,1]-.45)/.35)*(.68+.16*(j%4))
                lifted+=1
    return matched,lifted
def seal(meshes,table,ground):
    strips=defaultdict(list)
    for vals in table.values():
        if len(vals)!=1:continue
        j,x,y,z=vals[0];h=meshes[j]
        a,b,c=h['pos'][[x,y,z]].astype(float)
        m=(a+b)/2
        if np.linalg.norm(m[::2])>7000 or abs(m[1])>1000:continue
        d=b-a
        n=np.cross(d,c-a)
        if n[1]<max(1.,.72*np.linalg.norm(n)):continue
        length=np.linalg.norm(d[::2])
        if length<8 or length>2600:continue
        try:
            if abs(floor(ground,m)-m[1])>32:continue
        except ValueError:continue
        out=np.array([-d[2],0.,d[0]])/length
        assert out@(c-a)<0
        # Underlap the neighbor and stay below the old triangle plane.
        # Duplicate its colour, normal and exact UVs along the entire seam.
        dist=min(7.,.16*length)
        delta=dist*out
        delta[1]=-5.-abs(delta@n/n[1])
        assert np.linalg.norm(delta)<16
        strips[j].append((x,y,delta))
    for j,items in strips.items():
        h=meshes[j]
        vs=[h['v']];indices=[];k=len(vs[0])
        for x,y,delta in items:
            v=vs[0][[x,y]].copy()
            v[:,:12].view('<f4')[:]+=delta
            vs.append(v)
            # A restarted four-vertex strip, both triangles facing up.
            indices.extend((65535,x,k,y,k+1));k+=2
        h['ids']=np.r_[h['ids'],indices]
        h['v']=np.vstack(vs);h['expand']=16.
    return sum(map(len,strips.values()))
def repack(original,model):
    # Preserve existing mesh order, names, groups, bounds and index strips.
    b=bytearray(original[:model['offsets']['vb']])
    vb=[];ib=[];nv=ni=0
    for j,h in enumerate(model['mesh_list']):
        v=h['v'];ids=h['ids'].copy();ids[ids!=65535]+=nv
        assert 0<len(v) and nv+len(v)<65535
        at=model['offsets']['meshes']+48*j
        pack_into('<H',b,at+2,len(v))
        pack_into('<I',b,at+12,nv)
        pack_into('<II',b,at+24,ni,len(ids))
        pack_into('<HH',b,at+40,nv,nv+len(v)-1)
        vb.append(v.tobytes());ib.append(ids.astype('<u2').tobytes()+b'\xff\xff')
        nv+=len(v);ni+=len(ids)+1
        bits=u('<I',b,at+4)[0]
        pack_into('<I',b,at+4,(bits&0xff000fff)|(h['material']<<12))
        if h.get('expand'):
            r=h['expand']
            off=model['envelopes_off']+144*j
            bounds=np.frombuffer(b,'<f4',36,off)
            bounds[7]+=r
            bounds[8:11]-=r
            bounds[12:15]+=r
            bounds[32:35]+=r
    assert ni<65535
    pack_into('<III',b,12,nv,ni,sum(len(faces(h['ids'])) for h in model['mesh_list']))
    pack_into('<I',b,24,24*nv)
    pack_into('<II',b,56,len(b)+nv*24,len(b)+nv*24+ni*2)
    return bytes(b)+b''.join(vb)+b''.join(ib)+original[model['dataEnd']:]
def surface(i,r,g):
    def item(t):
        j,=[j for j,(n,k,d) in enumerate(r)if k==t]
        return j,r[j][2]
    a,data=item(MOD);b,lib=item(MRL);c,scene=item(SDL)
    library=bytearray(lib)
    m=readmodel(data,lib);ls=m['mesh_list']
    assert repack(data,m)==data
    if i==2:ice_patch(ls)
    for h in ls:h['norm']=unpacked(h['v'])
    lighting(i,ls,library)
    edges,points=chart(ls,i)
    shared=join(ls,points)
    pinned,added=overlays(i,ls,points,edges)
    under=seal(ls,edges,g)
    print('  Area',i,'shading joins',shared,'edge matches',pinned,'blend lifts',added,'underlaps',under)
    changes={a:repack(data,m),b:bytes(library),c:schedule(i,scene)}
    return {j:v for j,v in changes.items()if r[j][2]!=v}
