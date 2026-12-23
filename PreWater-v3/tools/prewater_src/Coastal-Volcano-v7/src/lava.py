"""Coastal Volcano. Animated Switch magma, matching fog, lighting and bank colors."""
from pathlib import Path
from functools import lru_cache
import struct
import numpy as np
from scipy.spatial import cKDTree
from port import arc
from tower import TEX,MRL
import gusdl as gs

GU=Path('scratch/gu/nativeNX/arc/stage/m08d')
# The map labels these rooms 5,6,4,7,8,10,9 respectively. Each lamp
# has an XYZ center in the ported room, an inner and outer radius and gain.
LIGHTS={
 4: [((1200,305,-1050),1150,4200,1.),((-1550,270,5520),1250,4140,.88)],
 5: [((-3860,930,-2130),700,4520,.58),((2100,420,2010),500,3800,.40)],
 6: [((-4830,475,-780),780,3350,.9),((1210,810,-4440),1350,4660,.90)],
 7: [((1470,190,-6010),710,2770,.52),((1590,170,-490),660,2590,.485)],
 8: [((1520,290,3190),1210,4620,1.06),((130,415,-2850),2470,6790,1.1)],
 9: [((3160,585,-1520),1500,4900,1.15),((-3050,645,1880),1850,5400,1.04)],
 10:[((-1710,540,-2400),1020,3830,.62),((1760,270,1860),1240,4550,.61)]
}
@lru_cache(None)
def gu(d):
    return list(arc((GU/f'a{d:02}.arc').read_bytes()))

def light(a):
    b=next(b for n,t,b in gu(6) if n.endswith('-f') and t==gs.T_SDL)
    assert b'stage' not in b
    s=gs.parse(b)
    hot=a in (4,8,9)
    lamps=iter(LIGHTS[a])
    for _,name,_,tr in gs.objects(s):
        def setv(k,v):
            if k in tr:gs.set_values(s,tr[k],[v]*len(tr[k]['times']))
        if name=='s2-PointLight':
            pos,r,outer,gain=next(lamps)
            setv('mPos',(*pos,0.))
            setv('mStart',r);setv('mEnd',outer)
            setv('mColor',(gain,.47*gain,.17*gain,0.) if a==7 else (gain,.355*gain,.072*gain,0.))
        elif a==7 and name=='AmbientLight':
            setv('mColor',(.544,.438,.36,0.))
        elif a==7 and name=='ColorFog':
            setv('mStart',2100.);setv('mEnd',9650.)
            setv('mColor',(.355,.218,.133,0.));setv('mDensity',.105)
        elif name=='AmbientLight':
            setv('mColor',(.61,.41,.315,0.) if hot else (.49,.38,.33,0.))
        elif name in ('PL02-InfiniteLight','EM02-InfiniteLight'):
            setv('mColor',(.90,.54,.36,0.) if hot else (.775,.61,.51,0.))
        elif name in ('PL03-HemiSphereLight','EM03-HemiSphereLight'):
            setv('mColor',(.38,.275,.224,0.) if hot else (.31,.28,.26,0.))
        elif name=='ColorFog':
            setv('mStart',1800.);setv('mEnd',9900. if a in (8,9,10) else 8300.)
            setv('mColor',(.455,.19,.095,0.) if hot else (.375,.24,.19,0.))
            setv('mDensity',.22 if a==8 else .155 if hot else .11)
        elif name in ('GodRaysFilter','BloomFilter') or name.startswith('HazeFilter'):
            setv('Draw',0);setv('Move',0)
            for k in ['mColor','mBloomColor','mHazeSpeed','mHazeScale']:setv(k,(0.,)*4)
        setv('mLensFlare',0)
    assert next(lamps,None) is None
    return gs.build(s)

# MRL slots in the stock GU Volcano. All use the same 24-byte vertex
# declaration as the room meshes. Their parameter programs use one TEX.
SLOTS={'pool':(6,0),'body':(9,33),'fall':(9,12),'vein':(9,13)}
@lru_cache(None)
def donor(role):
    d,i=SLOTS[role]
    rows=gu(d)
    lib=next(b for n,t,b in rows if t==MRL and n.endswith(f'm08a{d:02}d'))
    _,_,nm,nt,_,to,mo=struct.unpack_from('<4s6I',lib)
    w=struct.unpack_from('<15I',lib,mo+60*i)
    block=lib[w[13]:w[13]+w[2]]
    anim=lib[w[14]:w[14]+w[12]]
    assert len(block)==608 and len(anim)==92 and block[84]&15==3
    tid=struct.unpack_from('<I',block,88)[0]-1
    assert 0<=tid<nt
    tx=lib[to+76*tid+12:to+76*tid+76].split(b'\0')[0].decode().replace(chr(92),'/')
    return w,block,anim,next(b for n,t,b in rows if n==tx and t==TEX)

def rebind(lib,mats,bindings):
    if not bindings:return lib
    _,_,nm,nt,_,to,mo=struct.unpack_from('<4s6I',lib)
    records=[];blocks=bytearray();tail=bytearray()
    for i,(name,path,_) in enumerate(mats):
        w=list(struct.unpack_from('<15I',lib,mo+60*i))
        data=lib[w[13]:w[13]+w[2]]
        anim=b''
        if name in bindings:
            tpl,params,anim,_=donor(bindings[name])
            tid=struct.unpack_from('<I',data,124)[0]
            data=bytearray(params)
            struct.pack_into('<I',data,88,tid)
            oldhash=w[1];w=list(tpl);w[1]=oldhash
        assert len(anim)==w[12] and len(data)==w[2]
        w[13]=mo+60*nm+len(blocks);w[14]=0
        blocks.extend(data);records.append((w,anim))
    end=mo+60*nm+len(blocks)
    table=bytearray()
    for w,an in records:
        if an:
            tail.extend(bytes(-(end+len(tail))%16))
            w[14]=end+len(tail);tail.extend(an)
        table.extend(struct.pack('<15I',*w))
    return lib[:mo]+table+blocks+tail

def projection(p,ix):
    # Vertical drops need a height coordinate. Choose the projection per
    # triangle and split shared UV vertices only at orientation changes.
    t=p[ix.reshape(-1,3)].astype(float)
    v=np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
    axis=np.argmax(v,axis=1)
    keys,rev=np.unique(ix.ravel()+len(p)*axis.repeat(3),return_inverse=True)
    return keys%len(p),keys//len(p),rev.ravel()

def flow_uv(p,axis,detail):
    x,y,z=p.astype(float).T
    # encode_mesh flips V before writing half floats. GU's fall has
    # positive V scroll. Move the visible feature down the face.
    u,w=(.80,.60) if detail else (.96,-.28)
    pitch=2210 if detail else 1470
    h=np.where(axis==0,-z,x)
    projected=np.stack([np.where(axis==1,u*x+w*z,h),np.where(axis==1,-w*x+u*z,y*.68)],1)
    return projected/[pitch,-pitch]+[.127 if detail else 0,1.]

def material(a,k,name,bl,c):
    # The Wii U additive cards span most of the skyline. They cannot
    # be rendered as transparent GU falls. Keep the actual crater art.
    if a==0 and k=='yougan':return 'omit'
    if a==3 and k in ('naguma','yougan3'):return 'fall'
    if a==4:
        if k=='b00' and not bl:return 'body'
        if k in ('b36','b00') and bl:return 'omit'
    if a==5 and k=='magumaA':return 'fall'
    if a==6:
        if k=='b19' and not bl:return 'body'
        if k in ('b19','b12') and bl:return 'vein'
    if a==7:
        if k=='02':return 'pool' if c[:,3].min()>=160 else 'fall'
        if k in ('02_2','02_2_s') and not bl:return 'body'
        if k=='02_2' and len(c)==737:return 'omit'
        if k in ('02_2','02_2_s','02_2_m','02_3_s'):return 'vein' if c[:,3].max()<100 else 'fall'
    if a==8:
        if k=='b06' and '_m00_26' in name and bl:return 'body'
        if k=='b17':return 'omit' if bl else 'body'
        if k=='maguma1' or k.startswith('maguma_anim_'):return 'omit'
    if a==9:
        if k in ('11','kakou','08') and not bl:return 'body'
        if k=='11' and bl and c[:,3].max()>100:return 'fall'
        if k in ('11','kakou') and bl:return 'omit'
    if a==10:
        if k in ('b17','naguma') and not bl:return 'body'
        if k in ('b17','naguma','b17_1','b17_2','naguma_B'):return 'omit'
    return None

def style(a,rows,remap,files):
    result=[];bindings={};textures={};bank=[];samples=[]
    for sky,nm,path,bl,p,n,uv,c,ix in rows:
        k=path.split('/')[-1].replace(f'm05a{a:02}d-t-','').removesuffix('_BM')
        # Co-located ash shells intersected under the far-plane fit.
        # Bring the b02 storm sky inside the clipped outermost cards.
        if a==8 and k in ('b05','b05_2'):continue
        if a==8 and k=='b02':
            p=p*.845
            w=np.clip(1.-np.abs((p[:,1:2]+350.)/5400.),0,1)
            c[:,:3]=np.rint(c[:,:3]+w*[54,17,4])
        if a==0 and k in ('sora','sora01','hinoko'):continue
        if a==0 and sky:
            path=next(t for t in remap if t.endswith('-sora_BM'))
            uv=uv*[5.,3.5]
            level=np.clip(p[:,1:2]/8900,0,1)
            c[:,:3]=np.rint([95,100,107]-level*[22,22,27])
        if a==7 and k=='b35':continue
        role=material(a,k,nm,bl,c)
        if role=='omit':continue
        if not role:
            if a in (1,2,3) and k in ('magma','magma2','kazan','m05a00d-b06'):
                c[:,:3]=np.rint(c[:,:3]*[1.24,1.08,1.]).clip(0,127)
            if a in LIGHTS and not sky and '_SP' not in nm and not any(w in k.lower() for w in
                   ('sky','enkei','sora','kumo','hinoko','sibuki','kiri','kakou','hikari')):
                bank.append((p,c,k))
            result.append((sky,nm,remap[path],bl,p,n,uv,c,ix))
            continue
        if a==8 and k=='b17':
            # Push only the inflated, distant lava sheet down to the
            # caldera. Leave the bank, playable floor and drop untouched.
            p=p.copy()
            far=np.clip((np.linalg.norm(p[:,[0,2]],axis=1)-8500)/5800,0,1)
            p[:,1]-=far*far*(3-2*far)*np.maximum(0,p[:,1]+820)
        if role!='vein':
            t=p[ix.reshape(-1,3)]
            samples.extend([p,t.mean(1),((t+t[:,[1,2,0]])*.5).reshape(-1,3)])
        ids,axis,idx=projection(p,ix)
        q=p[ids]
        far=np.clip((np.linalg.norm(q,axis=1)-6000)/10400,0,1)[:,None]
        def add(kind,detail=False):
            texkey='body' if kind=='fall' else kind
            if texkey not in textures:
                textures[texkey]=f'stage/m42d/tex/molten{a:02}_{texkey}_BM'
                files.append((textures[texkey],TEX,donor(kind)[3]))
            # One independent material per animation in each room.
            name='XfB_Coastal_'+kind
            bindings[name]=kind
            cols=c[ids].copy()
            if kind=='vein':
                cols[:,:3]=np.rint((1.-.35*far)*[102,91,52])
                cols[:,3]=np.rint(cols[:,3]*(.40 if detail else .95))
            else:
                cols[:,:3]=np.rint((1.-.33*far)*[109,123,87])
                if kind=='fall':
                    cols[:,3]=np.rint(255*(cols[:,3]/255.)**.72)
                else:cols[:,3]=255
            result.append((False,name,textures[texkey],kind in ('vein','fall'),q,n[ids].copy(),
                           flow_uv(q,axis,kind=='vein'),cols,idx))
        add(role)
        if role in ('body','pool') and a in (4,7,8,9):add('vein',True)
    if samples and bank:
        tree=cKDTree(np.vstack(samples))
        for p,c,k in bank:
            dist=tree.query(p)[0][:,None]
            strength=np.exp(-(dist/1530.)**2)
            rgb=c[:,:3].astype(float)
            # Grade the terrain on both sides of material boundaries using
            # the same 3D position. No animated full-frame color changes.
            gain=[1.24,1.105,1.02] if a in (4,7,8,9) else [1.09,1.035,1.]
            rgb=rgb*gain+strength*(np.minimum(rgb/32.,1.)*[18,5,0]+[8,2,0])
            if a==7:
                # Keep crack highlights, with a narrow warm spill at the edge.
                base=c[:,:3].astype(float)
                lum=base@[.299,.587,.114]
                neutral=base*.54+lum[:,None]*.46
                rgb=neutral*[1.065,1.015,1.]+np.exp(-(dist/1120.)**2)*[15.,5.,1.]
            c[:,:3]=np.rint(rgb).clip(0,127)
    result.sort(key=lambda r:r[3])
    return result,bindings
