"""Register GU's full-map area highlights with the 480-pixel Cafe atlas."""
import struct,guigame as gui
from mapui import WINDOWS
from fields import DISPLAY, LANGS
from port import arc
from fields import pack

def target(a):
    x,y,X,Y=WINDOWS[a]
    cx,cy=(x+X)/2,(y+Y)/2
    # Correct the centres of asymmetrical zones to sit over the land.
    cx,cy={1:(412,106),2:(417,285),3:(301,305),4:(338,191),5:(286,89),
           6:(177,121),7:(60,83),8:(95,272),9:(229,407),10:(47,375),11:(222,227)}[a]
    return ((cx-240)*256/480,(cy-240)*256/480,max(36,(X-x)*.62),max(34,(Y-y)*.62))

def align(b):
    H,nodes=gui.gui_items(b)
    edits={f'area{a:02}':target(a) for a in range(1,12)}
    b=gui.gui_set_pos(b,{n:v[:2] for n,v in edits.items()})
    H,nodes=gui.gui_items(b)
    # Several original size vectors are shared. Assign a private vector
    # per ring so the other GUI elements and their animations stay intact.
    end=H[70]
    assert end==H[65] and end>H[69]
    more=b''.join(struct.pack('<4f',w,h,0.,0.) for x,y,w,h in edits.values())
    b=bytearray(b[:end]+more+b[end:])
    for j,n in enumerate(edits):
        i,t,v=nodes[n]['Size']
        assert t==4
        struct.pack_into('<I',b,H[45]+20*i+16,end-H[69]+16*j)
    for j in [2]+list(range(38,71)):
        if H[j]>=end:struct.pack_into('<I',b,4*j,H[j]+len(more))
    return bytes(b)

def update(d):
    rows=list(arc(d))
    assert len([n for n,t,b in rows if n.endswith('/map05dn')])==1
    return pack([(n,t,align(b) if n.endswith('/map05dn') else b) for n,t,b in rows])
def verify(src,d):
    def values(raw):
        H,objects=gui.gui_items(raw)
        assert H[2]==len(raw)
        return {(n,k):struct.unpack_from('<f',raw,H[68]+v) if t==2 else struct.unpack_from('<4f',raw,H[69]+v) if t==4 else (t,v)
                for n,fields in objects.items() for k,(i,t,v) in fields.items()}
    for (n,t,b),(nn,tt,bb) in zip(arc(src),arc(d),strict=True):
        assert (n,t)==(nn,tt)
        if not n.endswith('/map05dn'):assert b==bb;continue
        orig=values(b);new=values(bb)
        for a in range(1,12):
            k=f'area{a:02}'
            x,y,w,h=target(a)
            for name,vs in [('PosX',(x,)),('PosY',(y,)),('Size',(w,h,0.,0.))]:
                assert all(abs(f-g)<.001 for f,g in zip(new[k,name],vs,strict=True))
                del orig[k,name],new[k,name]
        assert orig==new
