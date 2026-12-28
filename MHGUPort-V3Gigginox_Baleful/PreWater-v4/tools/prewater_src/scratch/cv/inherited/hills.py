"""Area 8 (Cafe and GU slot 6). Convert each breakable into a GU KowareObj."""
import re,struct,copy
import numpy as np
from fields import stage,pack,geom
from port import arc
import scene, sbc, gusdl as gs
from tower import TEX,MRL,MOD,model,library,source
SCHED=0x4c0db839
KOD=0x2dd067f
# Origins of the four local models. The two tall nests have their own stems.
BASE={1:(-1762.,90.,-3413.),2:(1590.,90.,-1380.),3:(-2007.,300.,-1749.),4:(-772.,255.,219.)}
HITS={1:((-425,0,-255),(375,0,185),345),2:((-366,0,-183),(296,0,110),300),
      3:((0,-185,0),(0,450,0),268),4:((0,-155,0),(0,395,0),240)}
def key(k):return f'stage/m40d/area08/hill{k:02}'
def group(name):
    pat=re.search(r'_SP(\d+)_',name)
    if not pat:return None
    path=stage(6)[int(pat[1])][0]
    match=re.search(r'/k(\d\d)-m0[012]$',path)
    if match:return int(match[1])+1

def controller(d,k):
    s=gs.parse(d)
    xyz=BASE[k];v0,v1,r=HITS[k]
    fields={'mBasePos':xyz,'mCameraCheckPos':xyz,'mCheckCapsulePos':xyz,
            'mAtRadius':r,'mAtType':1,'mAtPos0':v0,'mAtPos1':v1,
            'mKowareSeReqPos':xyz,'mKowareSeReqArea':6,'mId':k,
            'mCheckCylinderHeight':(430 if k<=2 else 1080)}
    for e in s['ents']:
        name=e['name']
        if name=='mpModel':
            assert e['kind']==13 and e['nk']==1
            address=gs.add_string(s,struct.pack('<I',MOD)+key(k).replace('/','\\').encode()+b'\0')
            gs.set_values(s,e,[address])
        elif name=='mOffset':
            gs.set_values(s,e,[(0,0,0),(0,-610 if k<=2 else -1250,0)])
        elif name in fields:gs.set_values(s,e,[fields[name]]*len(e['times']))
    out=gs.build(s)
    assert gs.build(gs.parse(out))==out
    return out

def shared(src,old):
    # Keep the item models, sounds and effects. Replace parked Dunes rock
    # schedules and their hidden assets with the four m05a06d slots.
    rows=[(n,t,d) for n,t,d in arc(src) if t!=SCHED and not n.startswith('stage/m18d/')]
    donors=list(arc(old('arc/stage/m32d/m32d.arc')))
    gu=source(arc(old('arc/stage/m34d/a01.arc')),MRL)
    models=list(scene.cafe_meshes(6))
    # Dedicated, independently loaded textures for breakable models.
    done=set()
    for k,pos in BASE.items():
        parts=[]
        for sky,nm,path,blend,p,n,uv,c,idx in models:
            if group(nm)!=k:continue
            private='stage/m40d/area08/'+path.split('/')[-1]
            if private not in done:
                b=next(b for key,t,b in stage(6) if key==path and t==TEX)
                b=scene.tex.encode_gu(scene.cafe_tex(b),'bc1' if b[13]==11 else 'bc3')
                rows.append((private,TEX,b));done.add(private)
            parts.append((sky,nm,private,blend,p-np.asarray(pos),n,uv,c,idx))
        assert len(parts)==3
        donor=next(b for n,t,b in donors if n.endswith(f'm18a05d-k{k:02}') and t==MOD)
        d,mats=model(parts,donor)
        rows.extend([(key(k),MRL,library(gu,mats,{})),(key(k),MOD,d)])
    for k in BASE:
        donor=next(b for n,t,b in donors if n.endswith(f'm05a05d-k{k:02}') and t==SCHED)
        rows.append((f'stage/m05d/m05a06d/sdl/m05a06d-k{k:02}',SCHED,controller(donor,k)))
    assert len({(n,t) for n,t,d in rows})==len(rows)
    return pack(rows)

def kod(b):
    return b[:4]+struct.pack('<I',4)+b''.join(struct.pack('<4BH',6,k,k-1,0,100) for k in BASE)

def refit(s,donor):
    # Match the native five-part hierarchy, recalculating every branch bound.
    tree=bytearray(donor['bvh']['raw']);tree[16:48]=s['bbox']
    visited=[]
    def descend(i):
        at=64+112*i
        mask=tree[at];pointers=struct.unpack_from('<4H',tree,at+4)
        nodes={}
        for j,v in enumerate(pointers):
            if mask&(16<<j):
                visited.append(v)
                nodes[j]=np.frombuffer(s['parts'][v]['bbox'],'<f4').reshape(2,4)[:,:3]
            elif mask&(1<<j):nodes[j]=descend(v)
        box=np.frombuffer(tree,'<f4',24,at+16).reshape(6,4)
        for j in range(4):box[:,j]=nodes.get(j,next(iter(nodes.values()))).ravel()
        return np.array([box[:3].min(1),box[3:].max(1)])
    box=descend(0)
    assert sorted(visited)==list(range(5))
    assert np.array_equal(box,np.frombuffer(s['bbox'],'<f4').reshape(2,4)[:,:3])
    s['bvh']=dict(raw=bytes(tree),nodes=donor['bvh']['nodes'])

def split(b,wall,shell,donor):
    # Cafe stores one static part with a break mask in group word 3. GU
    # switches part 2*k-1 off on break. The continuous floor stays in part 0.
    s=sbc.parse(b);base=sbc.parse(donor)
    tri=np.frombuffer(s['tris'],'<u2').reshape(-1,16)
    vs=np.frombuffer(s['verts'],'<f4').reshape(-1,4)
    poly=np.frombuffer(s['polys'],'<u2').reshape(-1,5)
    bits=geom(6,wall)[2][:,3]>>8
    assert set(bits)=={0,1,2,4,8}
    ids=np.array([0 if not v else 2*int(v).bit_length()-1 for v in bits])
    A=[];B=[];C=[];parts=[];na=nb=nc=0
    groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
    # Carry the GU object identity on collidable surfaces as well as the part.
    for i,part in enumerate(ids):
        if part:
            k=(part+1)//2
            groups[i,1]=(int(groups[i,1])&0xff00ffff)|(k<<16)
            if wall and not shell and i in (10,11):
                # Native tall Dunes pillar contact surface.
                groups[i,0]=0x02000001
                groups[i,1]|=0x0a
                groups[i,2]=136
    for p in base['parts']:
        pid=p['id']
        ts=np.flatnonzero(ids[tri[:,9]]==pid)
        ps=np.flatnonzero(ids[poly[:,4]]==pid)
        a=poly[ps].copy();t=tri[ts].copy()
        assert len(ts) and len(ps)
        inds=a[:,:2];keep=inds!=65535
        assert set(inds[keep])==set(ts)
        inds[keep]=np.searchsorted(ts,inds[keep])
        verts=np.unique(t[:,6:9]);v=vs[verts]
        t[:,6:9]=np.searchsorted(verts,t[:,6:9])
        bb=np.stack([v.min(0),v.max(0)]).astype('<f4').tobytes()
        parts.append(dict(id=pid,pairs=(na,len(a),nb,len(t),nc,len(v)),bbox=bb))
        na+=len(a);nb+=len(t);nc+=len(v)
        A.append(a);B.append(t);C.append(v)
    assert na==s['nA'] and nb==s['nB']
    s.update(parts=parts,polys=np.vstack(A).tobytes(),tris=np.vstack(B).tobytes(),
             groups=groups.tobytes(),verts=np.vstack(C).tobytes(),nC=nc)
    refit(s,base)
    s['aabb']=sbc.build_aabbs(s)
    s['grids']=[sbc.build_grid(s,j,*sbc.grid_dims(p['bbox'],300)) for j,p in enumerate(parts)]
    out=sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(out))==out
    return out
