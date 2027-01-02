"""Local visual corrections to the supplied Tundra v15 archives."""
from formats import *
import sdl
SDL=0x4c0db839
# Restore part of the v14-to-v15 reduction on snow. Keep v15's bright
# tree canopy, sky, bloom limits, weather, player and monster lights intact.
# Numbers are the maximum increase in baked vertex RGB, with a soft cap.
SNOW={
    0:(.080,('b05','b05_s','b14','b14_s')),
    1:(.245,('yuki','yuki1','yuki2','yuki3','yuki4','yuki5','yuki8','kusa','kouri','kouri1')),
    2:(.180,('jimen1','jimen2','jimen3','jimen4','jimen6','kouri','kouri1','kabe1')),
    3:(.100,('jimen','jimen2','jimen4','jimen5','yuki','yuki1','iwa','kouri1','kouri4')),
    7:(.180,('b01','b02','b05','b08','b11','b18','b21','b26')),
    8:(.090,('yuki','yuki1','yuki2','yuki3','yuki4','jimen','kouri','kouri1')),
    9:(.090,('yuki1','yuki3','jimen','iwa'))}
KEY={1:1.08,2:1.04,7:1.045}
AIR={4:(68,69),5:(80,81),6:(41,42),7:(103,)}
AIRMATS=('m00_msdDrift','m00_msdMist')
def scene(i,data):
    s=sdl.parse(data)
    assert sdl.build(s)==data
    nkey=nbloom=0
    for _,name,_,t in sdl.objects(s):
        if name.lower()=='s2-infinitelight' and i in KEY:
            e=t['mColor'];f=KEY[i]
            sdl.set_values(s,e,[(r*f,g*f,b*f,a)for r,g,b,a in sdl.values(s,e)])
            nkey+=1
        if name=='BloomFilter' and i==5:
            # The cave ice already has a bright translucent frost overlay.
            e=t['mBloomColor']
            sdl.set_values(s,e,[(r*.48,g*.48,b*.48,a)for r,g,b,a in sdl.values(s,e)])
            e=t['mThrethold']
            sdl.set_values(s,e,[max(x,.975)for x in sdl.values(s,e)])
            nbloom+=1
    assert (nkey,nbloom)==(int(i in KEY),int(i==5))
    out=sdl.build(s)
    assert len(out)==len(data) and sdl.build(sdl.parse(out))==out
    return out
def snow(i,ms):
    gain,names=SNOW[i]
    count=0
    for h in ms:
        if h['tex']not in names or not h['visible'] or h['mat'][7]>>24 not in (140,143):continue
        c=h['v'][:,20:23];v=c.astype(float)
        peak=v.max(1)
        # Ease into midtones. Cap the recovery as highlights approach
        # full white. Apply a common multiplier to all three channels.
        win=np.clip((peak-24)/34,0,1)*np.clip((127-peak)/30,0,1)
        inc=np.minimum(gain*win,np.maximum(0,117/np.maximum(peak,1)-1))
        c[:]=np.rint(v*(1+inc[:,None])).astype('u1')
        count+=int((v!=c).any(1).sum())
    assert count>0
    return count
def backing(ms):
    # The east wall in 5 has a strip of 52% source-over jimenA with
    # background more than 280 units lower and no opaque floor. Use
    # precisely its footprint, stopping at the foot of the wall.
    h=ms[65];base=ms[69]
    assert h['tex']==base['tex']=='jimenA' and h['fmt']==base['fmt']
    assert h['mat'][3]==0x23baf188 and base['mat'][7]>>24==140
    q=h['pos'];t=h['tri'];a,b,c=q[t].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    select=((q[t,0].min(1)>1074)&(q[t,2].min(1)>-551)&(q[t,1].max(1)<10)
            &(n[:,1]>.58*np.linalg.norm(n,axis=1))&(h['v'][t,23].min(1)==255))
    ts=t[select]
    valid=np.unique(ts)
    assert len(ts)==len(valid)==38
    # Fit the neighboring floor chart. Reuse actual vertices on its boundary,
    # including the hand-adjusted UVs, normals and local light samples.
    p=base['pos']
    x,y,z=p.T
    band=(x>800)&(x<1076)&(z>-550)&(z<1500)&(abs(y-8)<.1)
    coords=np.column_stack([p[band,::2],np.ones(band.sum())])
    uv=base['uv'][band].astype(float)
    fit=np.linalg.lstsq(coords,uv,rcond=None)[0]
    assert band.sum()==43 and abs(coords@fit-uv).max()<.034
    copy=[];remap={};old=len(p)
    for idx in valid:
        v=q[idx].copy();v[1]=8.
        k=np.where(np.linalg.norm(p-v,axis=1)<.015)[0]
        if len(k):
            assert len(k)==1
            remap[idx]=int(k[0])
        else:
            remap[idx]=old+len(copy)
            r=h['v'][idx].copy()
            r[:12].view('<f4')[:]=v
            r[16:20].view('<f2')[:]=np.array([v[0],v[2],1.])@fit
            r[23]=255
            copy.append(r)
    assert len(copy)==22
    # Draw the opaque support first. Keep the weathered top coat and its
    # existing transition into the wall. Give its three flush points clearance.
    q[valid,1]=np.maximum(q[valid,1],8.19)
    base['v']=np.vstack((base['v'],np.asarray(copy)))
    extra=np.array([[65535,remap[a],remap[b],remap[c]]for a,b,c in ts],int)
    assert np.all(extra[:,1:].max(1)<len(base['v']))
    # Restart on each face. GPU winding resets at every restart.
    base['ids']=np.r_[base['ids'],extra.ravel()]
    return ts
def floor5(ms):
    backing(ms)
    # Reduce stacked white glare on the broad ice pool beside the strip.
    # Keep the ice cracks and the painted fade at the perimeter.
    for j,tx in [(2,'bA'),(45,'bH'),(47,'jimenB'),(79,'jimenB')]:
        h=ms[j];assert h['tex']==tx
        x,y,z=h['pos'].astype(float).T
        amt=np.clip((1650-abs(x-50))/670,0,1)*np.clip((2280-abs(z-875))/820,0,1)*np.clip((175-abs(y-8))/120,0,1)
        if j in (2,45):
            h['v'][:,23]=np.rint(h['v'][:,23]*(1-amt*(.44 if j==2 else .30))).astype('u1')
        else:
            rgb=h['v'][:,20:23].astype(float)
            weight=np.clip((rgb.max(1)-84)/38,0,1)
            h['v'][:,20:23]=np.rint(rgb*(1-.14*amt*weight)[:,None]).astype('u1')
def edit(i,data):
    r=rows(data)
    def get(kind):
        j,=[j for j,(name,t,d)in enumerate(r)if t==kind]
        return j,r[j][2]
    k,src=get(MOD);_,lib=get(MRL);s,old_scene=get(SDL)
    m=readmodel(src,lib);ms=m['mesh_list']
    assert model_bytes(src,m)==src
    if i in SNOW:snow(i,ms)
    if i==5:floor5(ms)
    cards=tuple(j for j,h in enumerate(ms)if m['material_names'][h['material']]in AIRMATS)
    assert cards==AIR.get(i,())
    for j in cards:
        h=ms[j]
        assert h['visible'] and h['v'][:,23].max()<=43 and len(h['v'])%147==0
        # Also suppress vertex alpha on renderers which ignore the mesh flag.
        h['v'][:,23]=0
    raw=bytearray(model_bytes(src,m))
    for j in cards:raw[m['offsets']['meshes']+48*j+8]&=254
    changes={k:bytes(raw)}
    if i in KEY or i==5:changes[s]=scene(i,old_scene)
    out=repack(data,changes)
    assert rows(out)==[(n,t,changes.get(j,d))for j,(n,t,d)in enumerate(r)]
    return out
