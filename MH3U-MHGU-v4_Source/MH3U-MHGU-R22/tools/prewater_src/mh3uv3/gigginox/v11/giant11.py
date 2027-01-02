"""Uniformly resize only the private, fightable Tundra Giggi."""
from paths4 import *
from motion import clips
from ref import tools_mod as tm
import math

GIGGI='romfs/nativeNX/arc/enemy/ems044_12.arc'
G10='6031701546e3e066b3b53c21d85700420f9e55fd25190daa376071d4398bebbb'
SCALE=1.5

def mul(d,off,n):
    val=up(f'<{n}f',d,off)
    assert all(math.isfinite(x) for x in val)
    wr(f'<{n}f',d,off,*(x*SCALE for x in val))

def geometry(raw):
    d=bytearray(raw)
    m=tm.parse(raw)
    assert m['bones']==10 and m['version']==0xd4
    # Bounds of the normalized vertex encoding. The positions, normals,
    # bone indices, UVs and weights in the packed streams stay untouched.
    mul(d,0x40,4)
    mul(d,0x50,3)
    mul(d,0x60,3)
    ob=m['offsets']['bones']
    for i in range(m['bones']):
        mul(d,ob+i*24+4,5)
        local=ob+24*m['bones']+64*i
        mul(d,local+48,3)
        # In this MOD the inverse bind already includes position decoding.
        # Multiply its xyz output rows, preserving the homogeneous row.
        bind=local+64*m['bones']
        for col in range(4):mul(d,bind+16*col,3)
    for i in range(m['groups']):
        pos=m['offsets']['groups']+32*i+16
        mul(d,pos,3)
        if math.isfinite(up('<f',d,pos+12)[0]):mul(d,pos+12,1)
    # Sphere, AABB, oriented-box center and extents for each bone envelope.
    for i in range(m['envCount']):
        pos=m['envelopes_off']+144*i
        for start,count in [(16,4),(32,3),(48,3),(112,3),(128,3)]:
            mul(d,pos+start,count)
    return d

def motions(raw):
    d=bytearray(raw)
    visited=set()
    for h in clips(raw,'<'):
        if not h:continue
        p,n=up('<2I',raw,h)
        for j in range(p,p+36*n,36):
            if d[j+1]!=1 or d[j+3]==255:continue
            assert d[j] in (1,4)
            # Preserve all motion keys, timing, controller travel, rotations
            # and scale tracks. Scale translations through decoding bounds.
            if j+16 not in visited:
                mul(d,j+16,3);visited.add(j+16)
            bd=up('<I',d,j+32)[0]
            assert bool(bd)==(d[j]==4)
            if bd and bd not in visited:
                mul(d,bd,3);mul(d,bd+16,3);visited.add(bd)
    return d

def contact(raw):
    d=bytearray(raw)
    n=up('<I',d,8)[0]
    if d[:4]==b'BDD\0':
        for j in range(n):mul(d,16+44*j+16,7)
    else:
        assert d[:4]==b'HTS\0'
        for j in range(n):
            count,at=up('<2I',d,16+j*8)
            for p in range(at,at+48*count,48):
                mul(d,p+12,4);mul(d,p+32,3)
    return d

def grow(rows):
    result=rows.copy()
    change(result,2,geometry(rows[2][2]))
    for i in range(4,8):change(result,i,motions(rows[i][2]))
    for i in (319,320,321):change(result,i,contact(rows[i][2]))
    return result
