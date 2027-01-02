"""Validate both released archives and model cart clearance from the supplied resources."""
from return5 import *
def motion():
    archive=list(arc((gu/'loc/arc/npc/qnpc_camp.arc').read_bytes()))
    actor=mod.parse(next(data for n,t,data in archive if t==MOD and n=='qnpc/qnpc002/qnpc002'))
    radius=actor['sphere'][3]
    d=next(data for n,t,data in archive if n=='qnpc/mot/qnpc002')
    assert d[:4]==b'LMT\0' and f.h(d,4)==67
    start=f.u(d,16)
    tr,count,frame,loop=struct.unpack_from('<4I',d,start)
    assert frame==75 and loop==0
    root,=[j for j in range(tr,tr+36*count,36)if d[j+3]==255 and d[j+1]==4]
    assert d[root]==4
    length,buf=struct.unpack_from('<II',d,root+8)
    keys=np.frombuffer(d,'<u2',length//2,buf).reshape(-1,4)
    bounds=np.frombuffer(d,'<f4',8,f.u(d,root+32))
    xyz=keys[:,:3].astype(float)/65535*bounds[:3]+bounds[4:7]
    assert abs(xyz[:,:2]).max()<.001 and np.all(np.diff(xyz[:,2])>=0)
    dz=struct.unpack_from('<f',d,start+24)[0]
    assert abs(xyz[-1,2]-dz)<.1
    drop=f.u(d,20)
    assert f.u(d,drop+8)==89 and struct.unpack_from('<3f',d,drop+16)==(0,0,0)
    moving=np.interp(np.arange(frame),np.r_[0,keys[:-1,3].cumsum()],xyz[:,2])
    assert keys[:,3].sum()==frame-1
    # Bracket the arrival with one cycle behind, two forward. Sample the keyed
    # displacement and insert intermediate checks every 4 units or less.
    ds=np.unique(np.r_[moving-dz,moving,moving+dz,np.linspace(-dz,2*dz,311),0])
    return ds,float(radius),float(dz)

def sites():
    ds,radius,dz=motion()
    print('MHGU qnpc002 run cycle %.3f units, 75 frames. Model radius %.2f. Drop clip 89 frames, no net root displacement.'%(dz,radius))
    print('Conservative offline sweep %.1f to %.1f units. Sampling bound %d placements per camp.'%(ds.min(),ds.max(),len(ds)))
    with zipfile.ZipFile(OUT) as new,zipfile.ZipFile(BACK) as old:
        names=[ROOT+path(i)for i in MAPS]
        assert new.namelist()==old.namelist()==names
        assert new.testzip() is old.testzip() is None
        for i,name in zip(MAPS,names):
            s=Site(i)
            v=old.read(name)
            assert v==v4(path(i))
            base=list(arc(v));after=list(arc(new.read(name)))
            delta=[]
            for (n,t,b),(n2,t2,d)in zip(base,after,strict=True):
                assert n==n2 and t==t2
                if b!=d:delta.append((n,t,b,d))
            (n,t,b,d),=delta
            assert t==0x65375d5 and n.endswith('a00d-info')
            assert b==s.sis and len(d)==len(b)
            anchor=ffpos(d)
            assert anchor==ffpos(b)
            allowed={*range(8,20),22,23,*range(anchor+4,anchor+16),anchor+18,anchor+19}
            assert all(k in allowed for k,(a,h)in enumerate(zip(b,d)) if a!=h)
            if i==42:assert sum((n==PRIVATE and t==CAT)for n,t,b in after)==1
            # Parse directly from the ZIP instead of assuming the chosen placement.
            points,exits,arrivals,end=sections(d)
            assert points==s.pts and exits==s.ex
            assert [a for a in arrivals if a[5]!=255]==[a for a in s.arr if a[5]!=255]
            x,y,z,yaw=struct.unpack_from('<3f2xH',d,8)
            h,=[a for a in arrivals if a[5]==255]
            assert h[1]==x==s.ref[0] and h[3]==z==s.ref[2]
            assert yaw==h[-1] and abs(h[2]-y-5)<.001
            assert abs(s.floor([x,z])-y)<.001
            da=(yaw-s.ref[3]+32768)%65536-32768
            assert abs(da*360/65536)<=10+360/65536 and (i==38 or da==0)
            m=corridor(s,x,z,yaw,ds)
            assert np.all(np.isfinite(m))
            wall,objects,gate,boxes=m[:,1:].min(0)
            assert wall>radius+40 and objects>330 and gate>radius+150 and boxes>500
            axis0=axis(yaw);lateral=np.array([axis0[1],-axis0[0]])
            track=[x,z]+ds[:,None]*axis0
            # Wheel lines and floor under the complete model width
            for span in [-radius,-60,0,60,radius]:
                yline=np.array([s.floor(p)for p in track+lateral*span])
                assert np.isfinite(yline).all() and abs(yline-y).max()<145
                assert abs(np.diff(yline)).max()<8
            # Check all ground under the hunter recovery zone.
            for a in np.linspace(0,np.pi*2,72,endpoint=False):
                for r in [65,130,185]:
                    p=[x,z]+r*np.array([np.sin(a),np.cos(a)])
                    assert abs(s.floor(p)-y)<65
            print('%s  X %.0f Z %.0f  floor %.2f  heading %.1f deg  |  minimum wall %.1f  nearest box %.1f  object %.1f  gate edge %.1f'%(s.name,x,z,y,yaw*360/65536,wall,boxes,objects,gate))
            yield s,track,(x,y,z,yaw),m
    print('PASS. One camp SIS change per map. Quest starts and return placement share the revised transform. Exits, room arrivals, interactables, other resources and V4 courier data preserved. Restore ZIP matches V4 byte for byte.')
if __name__=='__main__':list(sites())
