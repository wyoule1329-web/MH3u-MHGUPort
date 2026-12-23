"""Quest-local poison flight, splash and passive particle resources."""
from saliva import *
EFL=0x6d5ae854
def violet(b):
    # Replace RGB at both ends of the random range and at every colour
    # key. Leave envelope alpha, blend mode, physics and lifetime alone.
    data=bytearray(b);n=struct.unpack_from('<H',b,16)[0]
    units={struct.unpack_from('<I',b,52+i*16)[0] for i in range(n)}
    changed=set()
    for w in units:
        u=48+(w>>8)
        if w&255 not in (0,0x13,0x14,2,5):continue
        changed.update([u+72,u+76])
        co=struct.unpack_from('<H',b,u+66)[0]
        if co:
            base=u+co
            assert base+4+12*b[base]<=len(b)
            for i in range(b[base]):changed.update((base+i*12+8,base+i*12+12))
    for i in changed:
        scale=max(b[i:i+3])
        data[i:i+3]=bytes([scale*81//100,scale*24//100,scale])
    assert len(data)==len(b)
    return bytes(data)
def venomize(rows):
    src=next(b for n,t,b in mon('em016_00') if n=='effect/pel/em/em016_00u')
    mapped=dict(pel(src));assets={n:b for n,t,b in rows if t==EFL}
    # Shell00 has a second bank of effects 0..2 for ef011..019.
    slots={0:0,1:30,2:90,30:0,31:30,32:60,34:90}
    orig=next(b for n,t,b in mon('em047_00') if n=='effect/pel/em/em047_00u')
    linked={dict(pel(orig))[2,k][0]:assets[mapped[2,v][0]]for k,v in slots.items()}
    out=[]
    for n,t,b in rows:
        if n=='effect/pel/em/em047_00u':
            b=packpel(b,entries(src)[2],slots)
            assert all(dict(pel(b))[2,k][0]==mapped[2,v][0]for k,v in slots.items())
        if t==TEX and n.startswith('effect/base/em047_00_'):
            import numpy as np
            from build import tex,encode
            a=np.array(tex.decode(b))
            brightness=a[:,:,:3].max(2).astype('f')
            a[:,:,:3]=(brightness[:,:,None]*np.array([.86,.40,1.])).astype('u1')
            b=encode(b,a)
        if t==EFL and n.startswith('effect/em/em047/'):
            b=linked[n] if n in linked else violet(b)
        if n.startswith('shell/') and '_ef0' in n:
            x=xfs.parse(b)['mParamList']['mpArray']
            for q in [x] if isinstance(x,dict)else x:
                assert q['listId']==0 and q['uniqueId'] in slots,(n,q)
        out.append((n,t,b))
    return out
