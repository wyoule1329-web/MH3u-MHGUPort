"""Rebuild the v10 MHGU overlay from an installed v9 mod or layered ZIPs.
No game data is included in this script. Python 3.9+ standard library.
"""
import argparse
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import struct
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

ARC = struct.Struct("<64s4I")
XFS, TEX = 0x66C89ED2, 0x241F5DEB
ROOT = "romfs/nativeNX/arc/"
CLOSED = ROOT + "player/com/m/557/helm.arc"
BOW = ROOT + "weapon/w10/036.arc"
SOURCE = {
    ROOT+"player/com/m/557/helm.arc": "43dc4264dff5030a361c0473bcfd5267e6b363b945f3450a46f4150d0ffcd06a",
    ROOT+"player/com/f/557/helm.arc": "b9ed77fd4a953472cf44e92e685a067324b98acd30da424400efb75f36fc3b62",
    ROOT+"player/com/m/558/helm.arc": "5e3564b53785fa5d03362326260f7845e02425c3e69356011cc491b9ec817327",
    ROOT+"player/com/f/558/helm.arc": "b108a8d99f49622206094b8138c497807d7929ac6933d6c5089a20bb01301838",
    BOW: "b3a43ec34be235ff032dd942cc5ec9fcf2e97b461cf0e806c13d7b449c9a4ceb",
}
PATCH = "Sand-Barioth-and-Worldseer-v9-to-v10.zip"
ROLLBACK = "Restore-Sand-Barioth-and-Worldseer-v9.zip"

def load(paths):
    files = {}
    for p in map(Path, paths):
        if p.is_dir():
            for key in SOURCE:
                if (p/key).is_file():
                    files[key] = (p/key).read_bytes()
        else:
            with ZipFile(p) as z:
                for key in SOURCE:
                    matches = [n for n in z.namelist() if n==key or n.endswith("/"+key)]
                    if len(matches)>1:
                        raise ValueError(f"Multiple copies of {key} in {p}")
                    if matches:
                        files[key] = z.read(matches[0])
    for key, digest in SOURCE.items():
        if key not in files:
            raise ValueError(f"Missing v9 asset {key}")
        if sha256(files[key]).hexdigest()!=digest:
            raise ValueError(f"Unexpected source for {key}. Use a clean merged v9 mod.")
    return files

def unpack(buf):
    magic, version, count = struct.unpack_from("<4sHH",buf)
    assert (magic,version) == (b"ARC\0",17)
    pos = 0x8000
    for i in range(count):
        row = 12 + 80*i
        name, kind, size, flags, offset = ARC.unpack_from(buf,row)
        assert offset==pos and flags>>29==2
        blob = buf[pos:pos+size]
        raw = zlib.decompress(blob)
        assert len(raw)==flags & 0x1fffffff
        yield row,name.rstrip(b"\0"),kind,raw,blob
        pos += size
    assert pos==len(buf)

def hide_hair(raw,closed):
    # The low ten bits select the player's hair groups. The helmet's own
    # hair belongs to the model, independent of this per-style table.
    assert len(raw)==1097 and b"mDispFlag0\0mDispFlag1\0" in raw
    assert struct.unpack_from("<I",raw,453)==(32,)
    x = bytearray(raw)
    for i in range(32):
        off = 469 + i*20
        count,hair,faces,face = struct.unpack_from("<IHIH",raw,off-4)
        assert count==faces==1 and hair & 0xfc00 == 0xfc00
        assert face in (0xefff,0xffff)
        struct.pack_into("<H",x,off,hair & ~0x3ff)
        # Only the closed male helm also covers the whole face and scalp.
        # Match male 342/343. The other three meshes have open faces.
        if closed:
            struct.pack_into("<H",x,off+6,0x01ff)
    return bytes(x)

def blocks(header, mip):
    # 128x128 BC3, 8 mip levels, Tegra block-linear layout.
    assert len(header)==24116 and header[:4]==b"TEX\0" and header[13]==0x17
    assert struct.unpack_from("<I",header,8)==(8 | 128<<6 | 128<<19,)
    n = max(1,32>>mip)
    bh = max(1,n//8)
    base = 52 + struct.unpack_from("<I",header,20+4*mip)[0]
    for y in range(n):
        for x in range(n):
            offset = (x//4*bh+y//8)*512 + (x//2%2)*256 + (y//2%4)*64 + x%2*32 + y%2*16
            yield x*4,y*4,base+offset

def original_alpha(raw):
    # The old port preserved the Wii U level-zero blocks byte for byte.
    # In BC2 the first 64 bits hold sixteen explicit 4-bit alpha samples.
    a = [0]*(128*128)
    for x,y,p in blocks(raw,0):
        bits = int.from_bytes(raw[p:p+8],"little")
        for j in range(16):
            a[(y+j//4)*128+x+j%4] = ((bits >> (4*j)) & 15)*17
    return a

def chain(raw):
    a = original_alpha(raw)
    w = 128
    for mip in range(8):
        yield mip,w,a
        if w>1:
            a = [round((a[i]+a[i+1]+a[i+w]+a[i+w+1])/4)
                 for i in (y*w+x for y in range(0,w,2) for x in range(0,w,2))]
            w //= 2

def palette(a,b):
    if a>b:
        return [a,b]+[((7-i)*a+i*b)//7 for i in range(1,7)]
    return [a,b]+[((5-i)*a+i*b)//5 for i in range(1,5)]+[0,255]

@lru_cache(None)
def encode_alpha(vals):
    # Prefer exact 17-step palettes, use BC3's explicit 0/255 where needed.
    # Keep source cutouts on their original side of the material threshold.
    lo,hi = min(vals),max(vals)
    candidates = [(255,136),(238,119),(lo,hi),(hi,lo)]
    candidates += [(k*17,(k+5)*17) for k in range(6,11)]
    inner = [v for v in vals if v not in (0,255)]
    if inner:
        candidates.append((min(inner),max(inner)))
    best = None
    for a,b in candidates:
        colors = palette(a,b)
        choice = {}
        for v in set(vals):
            valid = [i for i,c in enumerate(colors) if (c>128)==(v>128) and
                     (v!=0 or c==0) and (v!=255 or c==255)]
            if not valid:
                break
            choice[v] = min(valid,key=lambda i:abs(colors[i]-v))
        else:
            err = sum((colors[choice[v]]-v)**2 for v in vals)
            if best is None or err<best[0]:
                bits = sum(choice[v] << (3*i) for i,v in enumerate(vals))
                best = err,bytes([a,b])+bits.to_bytes(6,"little")
            if err==0:
                break
    assert best is not None
    return best[1]

def gray565(x):
    r,g = round(x*31/255),round(x*63/255)
    return (r<<11)|(g<<5)|r

def gray_value(c):
    r,g = c&31,(c>>5)&63
    return (2*((r<<3)|(r>>2))+((g<<2)|(g>>4)))/3

@lru_cache(None)
def companion(vals):
    # The material library carries a grayscale copy of the alpha map.
    a,b = gray565(max(vals)),gray565(min(vals))
    u,v = gray_value(a),gray_value(b)
    colors = [u,v,(2*u+v)/3,(u+2*v)/3]
    codes = {n:min(range(4),key=lambda j:abs(n-colors[j])) for n in set(vals)}
    bits = sum(codes[x] << (2*i) for i,x in enumerate(vals))
    return b"\xff\xff"+bytes(6)+struct.pack("<HHI",a,b,bits)

def repair(raw,aux):
    main,copy = bytearray(raw),bytearray(aux)
    assert main[:52]==copy[:52]
    for mip,w,a in chain(raw):
        for x,y,p in blocks(raw,mip):
            values = tuple(a[min(w-1,y+i//4)*w+min(w-1,x+i%4)] for i in range(16))
            main[p:p+8] = encode_alpha(values)
            copy[p:p+16] = companion(values)
    return bytes(main),bytes(copy)

def patch(key,buf):
    entries = list(unpack(buf))
    new = {}
    if key==BOW:
        assert [a[1].split(b"\\")[-1] for a in entries[:2]]==[b"bow036_BM",b"bow036_BM+A"]
        assert entries[0][2]==entries[1][2]==TEX
        new[0],new[1] = repair(entries[0][3],entries[1][3])
    else:
        assert entries[-1][2]==XFS
        new[len(entries)-1] = hide_hair(entries[-1][3],key==CLOSED)
    out = bytearray(buf[:0x8000])
    for i,(row,name,kind,raw,blob) in enumerate(entries):
        if i in new:
            assert len(new[i])==len(raw)
            blob = zlib.compress(new[i],9)
        struct.pack_into("<I",out,row+68,len(blob))
        struct.pack_into("<I",out,row+76,len(out))
        out.extend(blob)
    return bytes(out)

def verify(before,after):
    assert set(before)==set(after)==set(SOURCE)
    for key,buf in before.items():
        a,b = list(unpack(buf)),list(unpack(after[key]))
        assert len(a)==len(b)
        assert all(e[:3]==f[:3] for e,f in zip(a,b))
        changed = [i for i,(e,f) in enumerate(zip(a,b)) if e!=f]
        if key!=BOW:
            assert changed==[len(a)-1]
            raw,out = a[-1][3],b[-1][3]
            assert len(raw)==len(out)
            allowed = {469+20*i+d for i in range(32) for d in range(2)}
            if key==CLOSED:
                allowed |= {475+20*i+d for i in range(32) for d in range(2)}
            assert {i for i,p in enumerate(zip(raw,out)) if p[0]!=p[1]} <= allowed
            for i in range(32):
                assert struct.unpack_from("<H",out,469+i*20)==(0xfc00,)
                if key==CLOSED:
                    assert struct.unpack_from("<H",out,475+i*20)==(0x01ff,)
            print("PASS",key,"32 hair masks, art unchanged,", "closed" if key==CLOSED else "open")
            continue
        assert changed==[0,1]
        main,aux = b[0][3],b[1][3]
        prev = a[0][3]
        assert main[:52]==aux[:52]==prev[:52]
        for mip,w,values in chain(prev):
            for x,y,p in blocks(main,mip):
                assert main[p+8:p+16]==prev[p+8:p+16]
                assert aux[p:p+2]==b"\xff\xff"
                colors = palette(*main[p:p+2])
                bits = int.from_bytes(main[p+2:p+8],"little")
                for i in range(16):
                    target = values[min(y+i//4,w-1)*w+min(x+i%4,w-1)]
                    actual = colors[(bits>>(3*i))&7]
                    assert (target>128)==(actual>128)
                    if target==0:
                        assert actual==0
        print("PASS",key,"8 mip levels, original RGB blocks, both models and materials intact")

def emit(path,data):
    with ZipFile(path,"w") as z:
        for k in SOURCE:
            meta = ZipInfo(k,(2026,1,1,0,0,0))
            meta.external_attr = 0o100644 << 16
            z.writestr(meta,data[k],compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(path) as z:
        assert z.namelist()==list(SOURCE) and z.testzip() is None
        assert all(z.read(k)==data[k] for k in SOURCE)
    print(sha256(path.read_bytes()).hexdigest(), path.name)

def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",nargs="+",help="Mod folder containing romfs or ordered ZIPs, newest last")
    p.add_argument("--out",type=Path,default=Path("dist"))
    args = p.parse_args()
    before = load(args.inputs)
    after = {k:patch(k,d) for k,d in before.items()}
    verify(before,after)
    args.out.mkdir(parents=True,exist_ok=True)
    emit(args.out/PATCH,after)
    emit(args.out/ROLLBACK,before)

if __name__=="__main__":
    main()
