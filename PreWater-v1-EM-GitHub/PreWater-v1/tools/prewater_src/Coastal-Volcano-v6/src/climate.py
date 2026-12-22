"""Changes applied inside the Coastal Volcano alias only."""
from fields import *
from port import arc
from tower import MOD,TEX
import mod

def gu_tracks(b):
    assert b[:4]==b'SDL\0'
    names={}
    st=struct.unpack_from('<I',b,20)[0]
    for j in range(struct.unpack_from('<H',b,6)[0]):
        row=struct.unpack_from('<8I',b,24+j*32)
        key=names[j]=b[st+row[2]:].split(b'\0')[0].decode()
        if row[0]>>16:
            yield names.get(row[1]),key,row[0]&255,row[0]>>16,row[7]

def shared_scene(raw):
    # Dunes Night supplies hardwired KObj slots. Keep the keys and hierarchy
    # intact. Park their interaction volumes below the stage and disable the
    # mesh streams to prevent the GU scheduler making the rocks visible.
    out=[];hidden=tracks=0
    for n,t,b in arc(raw):
        if t==0x6fcc7ad4:
            # Use the native volcanic particle palette in the two rooms
            # with Uroktor, retaining the stage key and every other slot.
            f=Path('scratch/gu/nativeNX/arc/stage/m08d/m08d.arc')
            pec=next(c for _,k,c in arc(f.read_bytes()) if k==t)
            assert b[:12]==pec[:12] and b[:4]==b'PEC\0' and len(b)==len(pec)==108
            b=bytearray(b)
            for a,source in [(7,7),(9,9)]:
                o=12+8*a
                b[o:o+8]=pec[12+8*source:20+8*source]
        if t==0x4c0db839:
            assert '-k' in n
            b=bytearray(b)
            for parent,key,typ,count,o in gu_tracks(b):
                if key in ('mBasePos','mPos','mCheckCapsulePos','mCameraCheckPos'):
                    assert count==1 and typ==8
                    if key=='mBasePos':tracks+=1
                    struct.pack_into('<f',b,o+4,-20000.)
        if t==MOD and 'stage/m18d/' in n:
            s=mod.parse(b);b=bytearray(b)
            assert '-k' in n and all(r['stride']==24 for r in s['mesh_list'])
            for j in range(s['meshes']):b[s['offsets']['meshes']+48*j+8]&=254
            # Coincident vertices have zero triangle area even if the
            # object resets its visibility when the quest starts.
            np.frombuffer(b,'u1',s['vbSize'],s['offsets']['vb']).reshape(-1,24)[:,:12]=0
            hidden+=1
        if t==TEX and 'item_hone' in n:
            pixels=tex.decode(b).copy()
            pixels[:,:,:3]=np.rint(pixels[:,:,:3]*.62)
            b=encode(b,pixels)
        out.append((n,t,b))
    assert (hidden,tracks)==(8,7)
    return pack(out)

def daylight(a,d):
    day=1 if a in (0,1,2,3) else 6
    source=Path(f'scratch/gu/nativeNX/arc/stage/m05d/a{day:02}.arc')
    light=bytearray(next(b for n,t,b in arc(source.read_bytes()) if n.endswith('-f') and t==0x4c0db839))
    assert b'stage' not in light
    gains={('BloomFilter','mBloomColor'):0.,('GodRaysFilter','mColor'):0.}
    if day!=6:
        gains.update({('s2-InfiniteLight','mColor'):1.,('AmbientLight','mColor'):.93,
                      ('ColorFog','mColor'):.82,('ColorFog','mDensity'):.43})
    haze=False
    for parent,key,typ,count,o in gu_tracks(light):
        if (parent,key)==('HazeFilter','Draw'):haze=bool(light[o])
        if (parent=='HazeFilter' and key in ('Draw','Move')) or (parent,key)==('BloomFilter','Draw') or key=='mLensFlare':
            assert typ==11 and count==1
            light[o]=0
        if parent and parent.startswith('MhFilter') and key.startswith(('Top ','Btm ')) and day!=6:
            assert typ==8 and count==1
            np.frombuffer(light,'<f4',4,o)[3]*=.38
        mult=gains.get((parent,key))
        if mult is not None:
            assert typ in (8,9) and count==1
            np.frombuffer(light,'<f4',3 if typ==8 else 1,o)[:]*=mult

    return pack([(n,t,bytes(light) if n.endswith('-f') and t==0x4c0db839 else b) for n,t,b in arc(d)])
