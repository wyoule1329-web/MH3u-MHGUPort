"""Verify the packed installer against v1. Run from the directory containing dist."""
from upgrade import BEFORE, BOSS, ZIP, HD, SD, ELECTRIC, sha256, zipfile, Path, arcpack, tex, np
from fx import efl_units, rgb_fields
from struct import unpack_from
import portrait2


def bindings(data):
    pos = 8
    for block in range(3):
        count = unpack_from('<I',data,pos)[0]
        pos += 4
        for j in range(count):
            n = data[pos]
            key = data[pos+1:pos+n+1].decode()
            pos += 3+n
            record = data[pos:pos+160]
            yield (block, unpack_from('<H',record,48)[0], record), key
            pos += 160
        if pos == len(data):
            break


def audit(v1, patch):
    with zipfile.ZipFile(patch) as z:
        assert z.testzip() is None and sorted(z.namelist()) == sorted(BEFORE)
        updated = {k:z.read(k) for k in BEFORE}
    if v1.is_file():
        with zipfile.ZipFile(v1) as z:
            old = {k:z.read(k) for k in BEFORE}
    else:
        old = {k:(v1/k).read_bytes() for k in BEFORE}
    assert all(sha256(b).hexdigest() == BEFORE[k] for k,b in old.items())
    a,b = (arcpack.read(d[BOSS])[1] for d in [old,updated])
    assert len(a)==len(b)==672
    assert [i for i in range(len(a)) if a[i]!=b[i]] == [0,3,*ELECTRIC,400,649]
    aa,bb = (list(bindings(rows[400][2])) for rows in [a,b])
    renames = {a[i][0]:b[i][0] for i in ELECTRIC}
    assert [(k,renames.get(n,n)) for k,n in aa]==bb
    assert {n for k,n in bb if n in renames.values()}==set(renames.values())
    assert sorted(k[1] for k,n in bb if n==b[399][0])==[340,341]
    count = 0
    for i in ELECTRIC:
        before = a[i][2]
        after = b[i][2]
        check = bytearray(before)
        for kind,st,end in efl_units(before):
            for j in rgb_fields(before[st:end]):
                p = st+j
                prev = before[p:p+3]
                if len(set(prev))==1:
                    continue
                r,g,blue = after[p:p+3]
                assert r==max(prev) and r>=g>blue and g>=.8*r and blue<.35*r
                check[p:p+3] = after[p:p+3]
                count += 1
        assert check==after
    assert count==184
    print('PASS all 184 electric RGB fields, original alpha, other particle data and 340/341 burst references')
    for k,n in [(HD,144),(SD,72)]:
        def unpack(d):
            w,h,bpp,bh,off,size=tex.gu_layout(512*(n//72),512*(n//72),1,'bc3')[0]
            return tex.deswizzle(d[24:],w,h,bpp,bh)
        pre,post = unpack(old[k]),unpack(updated[k])
        index = np.s_[5*n//4:6*n//4,n//4:2*n//4]
        post[index]=pre[index]
        assert np.array_equal(post,pre)
        decoded = tex.decode(updated[k])[5*n:6*n,n:2*n]
        src = portrait2.resize(portrait2.art(),n)
        assert np.array_equal(src[:,:,3],decoded[:,:,3])
        err = np.abs(src.astype(float)-decoded)[src[:,:,3]!=0,:3].mean()
        print('PASS',n,'px portrait. Mean absolute visible channel error %.2f / 255. All other blocks identical.'%err)
        assert err<10

if __name__=='__main__':
    import sys
    audit(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else Path('dist')/ZIP)
