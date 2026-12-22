"""Join coincident surface patches and close narrow seams against the terrain."""
from fields import *
import scene,hills,sdl
import gusdl as gs
import numpy as np
from scipy.spatial import cKDTree
from collections import defaultdict
from tower import MOD,TEX,MRL,model,source,library
from port import arc

def weather(a):
    f=next(b for n,t,b in stage(a) if n.endswith('-f') and t==gs.T_SDL)
    rows=list(sdl.tracks(f))
    i=next(i for i,t,p,n,c,j,k in rows if n=='AppColorFog')
    assert rows[i+1][3]=='mLand'
    offsets={n:j for i,t,p,n,c,j,k in rows[i+2:i+7]}
    color=struct.unpack_from('>3f',f,offsets['mColor'])
    density=struct.unpack_from('>f',f,offsets['mDensity'])[0]
    has_warp=any(n=='HazeFilter' for i,t,p,n,c,j,k in rows)
    assert has_warp==(a in (6,7,8))
    return color,density,has_warp

def atmosphere(b,a):
    # Wii U and Switch use different depth ranges. Apply the source land
    # tint at distance on GU's scale. Avoid the animated screen distortion.
    color,density,warp=weather(a)
    s=gs.parse(b)
    fog=next(tr for _,name,_,tr in gs.objects(s) if name=='ColorFog')
    start,end=(3100,11100) if warp else (2950,10400) if a not in (5,9,10,11) else (1750,6900)
    mix=min(.217,max(.072,density*(.55 if warp else .435)))
    values={'mColor':(*color,0.),'mStart':start,'mEnd':end,'mDensity':mix,'Draw':1}
    for field,value in values.items():gs.set_values(s,fog[field],[value])
    for _,name,_,tr in gs.objects(s):
        if name=='HazeFilter':
            for f in ('Draw','Move'):gs.set_values(s,tr[f],[0])
            for f in ('mHazeSpeed','mHazeScale'):
                if f in tr:gs.set_values(s,tr[f],[(0.,0.,0.,0.)]*len(tr[f]['times']))
    d=gs.build(s)
    assert gs.build(gs.parse(d))==d
    return d

def weld(rows):
    # Preserve normals, colours and UV seams. Only positions shared to
    # within 0.4 world units (less than half a centimetre) are unified.
    p=np.vstack([row[4] for row in rows])
    v,ind=np.unique(p,axis=0,return_inverse=True)
    pairs=sorted(cKDTree(v).query_pairs(.4))
    for i,j in pairs:v[j]=v[i]
    p[:]=v[ind.ravel()]
    pos=0
    for row in rows:
        n=len(row[4]);row[4][:]=p[pos:pos+n];pos+=n
    return len(pairs)

def split_edges(rows,edges):
    # Where one long edge meets several smaller ones, make the T vertex
    # explicit on both sides. Interpolate attributes within each material.
    exposed=[e for e in edges.values() if e is not None]
    v=np.unique(np.array([rows[m][4][u] for m,i,j,k in exposed for u in (i,j)]),axis=0)
    tree=cKDTree(v)
    todo=defaultdict(dict)
    for m,i,j,k in exposed:
        x,y,z=rows[m][4][[i,j,k]]
        if np.linalg.norm((x+y)[::2])>19100:continue
        n=np.cross(y-x,z-x)
        if abs(n[1])<np.linalg.norm(n)*.58:continue
        length=np.linalg.norm(y-x)
        if not 15<length<3000:continue
        rr=v[tree.query_ball_point((x+y)*.5,length*.5+.1)]
        f=(rr-x)@(y-x)/length**2
        close=(f*length>1.)&((1-f)*length>1.)&(np.linalg.norm(rr-x-f[:,None]*(y-x),axis=1)<.12)
        if close.any():todo[m][i,j]=sorted(zip(f[close].tolist(),rr[close]),key=lambda a:a[0])
    count=0
    for m,ed in todo.items():
        sky,nm,path,bl,p,n,uv,c,idx=rows[m]
        arrays=[p.tolist(),n.tolist(),uv.tolist(),c.tolist()]
        faces=[]
        for i,j,k in idx.reshape(-1,3).tolist():
            subs=[(i,j,k)]
            for u,w in ((i,j),(j,k),(k,i)):
                if (u,w) not in ed:continue
                ix=next(ix for ix,t in enumerate(subs) if u in t and w in t)
                t=subs.pop(ix);other=next(val for val in t if val!=u and val!=w)
                last=u
                for fac,r in ed[u,w]:
                    a=len(arrays[0]);arrays[0].append(r)
                    for out,old in zip(arrays[1:],(n,uv,c)):
                        out.append(old[u]*(1-fac)+old[w]*fac)
                    subs.append((last,a,other));last=a;count+=1
                subs.append((last,w,other))
            faces+=subs
        rows[m]=(sky,nm,path,bl,np.array(arrays[0],'<f4'),np.array(arrays[1],float),
                 np.array(arrays[2],'<f4'),np.array(arrays[3],'u1'),np.array(faces).ravel())
    return count

def sand_backing(rows):
    # Use the actual continuous MH3U Area 10 floor as a second visual
    # surface under its independently tiled sand. No new collision.
    t,g,attrs=geom(8)
    t=t[(attrs[g,2]&0x8000)==0].copy()
    p,idx=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    p[:,1]-=105.
    normals=np.zeros_like(p);normals[:,1]=1.
    color=np.full((len(p),4),74,'u1');color[:,3]=255
    sand=next(row[2] for row in rows if row[2].endswith('-t-jimen8_BM'))
    return False,'XfB_W_SandUnderlay',sand,False,p,normals,p[:,::2]/1000,color,idx.ravel()

def repair(a,rows):
    # Process the actual opaque draw order. Opposite windings are intentional
    # double-sided sheets. Remove only identical front-facing geometry.
    opaque=[r for r in rows if not r[0] and not r[3] and '_SP' not in r[1]]
    joined=weld(opaque)
    seen=set();edges={};filtered=[];dropped=0
    for sky,nm,path,bl,p,n,uv,c,idx in rows:
        if sky or bl or '_SP' in nm:
            filtered.append((sky,nm,path,bl,p,n,uv,c,idx))
            continue
        keys=[v.tobytes() for v in p]
        face=[]
        for i,j,k in idx.reshape(-1,3).tolist():
            x,y,z=keys[i],keys[j],keys[k]
            label=min((x,y,z),(y,z,x),(z,x,y))
            if x==y or x==z or y==z or label in seen:
                dropped+=1
                continue
            seen.add(label);face.append((i,j,k))
            for u,v,w in ((i,j,k),(j,k,i),(k,i,j)):
                pair=tuple(sorted((keys[u],keys[v])))
                edges[pair]=None if pair in edges else (len(filtered),u,v,w)
        if face:filtered.append((sky,nm,path,bl,p,n,uv,c,np.asarray(face).ravel()))
    joins=split_edges(filtered,edges)
    # Continue a short strip down and underneath a neighbouring patch on
    # exposed floor edges. No change to walk collision or position of the top.
    skirts=defaultdict(list)
    for record in edges.values():
        if record is None:continue
        m,u,v,w=record
        p=filtered[m][4]
        p0,p1,p2=p[[u,v,w]]
        mid=(p0+p1)*.5
        if np.linalg.norm(mid[::2])>9200:continue
        t=p1-p0;normal=np.cross(t,p2-p0)
        if abs(normal[1])<.60*np.linalg.norm(normal) or abs(normal[1])<.1:continue
        try:y=floor(a,mid)
        except ValueError:continue
        if abs(y-mid[1])>62:continue
        length=np.linalg.norm(t[::2])
        if length<3 or length>2900:continue
        # Keep the new faces below the visible slope in either orientation.
        side=np.array([-t[2],0.,t[0]])/length
        if side@(p2-mid)>0:side*=-1
        out=side*min(19.,length*.33)
        out[1]=-abs(out@normal/normal[1])-10.
        skirts[m].append((u,v,out))
    for m,legs in skirts.items():
        sky,nm,path,bl,p,n,uv,c,idx=filtered[m]
        extra=[];faces=[];copy=[]
        for u,v,delta in legs:
            m0=len(p)+len(extra)
            extra.extend([p[u]+delta,p[v]+delta])
            copy.extend((u,v))
            faces.extend([v,u,m0,v,m0,m0+1])
        filtered[m]=(sky,nm,path,bl,np.vstack((p,np.asarray(extra,'<f4'))),
            np.vstack((n,n[copy])),np.vstack((uv,uv[copy])),np.vstack((c,c[copy])),np.r_[idx,faces])
    print('Map',DISPLAY[a],'welds',joined,'subdivisions',joins,'duplicate or collapsed faces',dropped,'edge strips',sum(map(len,skirts.values())),flush=True)
    return filtered

def room(a,d,old):
    rows=list(scene.cafe_meshes(a))
    if a==6:rows=[row for row in rows if not hills.group(row[1])]
    rows.append(scene.dome(a==1))
    rows.sort(key=lambda r:(r[3],-np.linalg.norm(r[4],axis=1).mean()))
    rows=repair(a,rows)
    if a==8:rows.insert(0,sand_backing(rows))
    before=list(arc(d))
    key=f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
    donor=next(b for n,t,b in before if n==key and t==MOD)
    mdl,mats=model(rows,donor)
    assert len(set(n for n,t,b in before if t==TEX)&set(m[1] for m in mats))==len(set(m[1] for m in mats))
    lib=library(source(arc(old('arc/stage/m34d/a01.arc')),MRL),mats,{})
    entries=[]
    for n,t,b in before:
        if n==key and t==MOD:b=mdl
        elif n==key and t==MRL:b=lib
        elif n.endswith('-f') and t==gs.T_SDL:b=atmosphere(b,a)
        entries.append((n,t,b))
    return pack(entries)
