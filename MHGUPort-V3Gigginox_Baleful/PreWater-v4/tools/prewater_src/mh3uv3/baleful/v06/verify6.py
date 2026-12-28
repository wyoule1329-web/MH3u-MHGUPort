"""Independent readback of X and Z armor, with optional comparison to the user-supplied Wii U files."""
import sys,zipfile,zlib,json
from pathlib import Path
from struct import unpack_from as u
from gear6 import ARCHIVE, MRL, MOD, TEX, path, original, sha, one
from arcpack import read
from ref.tools_mod import parse
from ref.tools_tex import decode
import numpy as np

def records(d):
    return [u('<15I',d,u('<I',d,24)[0]+60*j) for j in range(u('<I',d,8)[0])]

def mhgu(rows):
    mrl=one(rows,MRL)
    mats=records(mrl)
    mod=parse(one(rows,MOD))
    used={z['material'] for z in mod['mesh_list'] if z['stride']==28}
    names=mod['material_names']
    assert used==set(range(len(names)))
    keys=[w[1] for w in mats]
    indices=[keys.index(zlib.crc32(n.encode())^0xffffffff) for n in names]
    for i in range(u('<I',mrl,12)[0]):
        name=u('<64s',mrl,u('<I',mrl,20)[0]+76*i+12)[0].split(b'\0')[0].decode()
        assert any(k==name and t==TEX for k,t,d in rows),name
    return mrl,mats,indices,mod

def source(g,n,p):
    import gx
    i=(94,95,159,160)[n-563]
    rows=gx.cafe(f'arc/player/mod/{g}/pl{i:03}/{g}_{p}{i:03}.arc')
    model=one(rows,MOD)
    mrl=one(rows,MRL)
    assert model[:4]==b'\0DOM' and mrl[:4]==b'\0LRM'
    o=u('>I',model,48)[0]
    names=[model[o+128*j:o+128*(j+1)].split(b'\0')[0] for j in range(u('>H',model,10)[0])]
    o=u('>I',mrl,24)[0]
    mats=[u('>15I',mrl,o+60*j) for j in range(u('>I',mrl,8)[0])]
    byname={w[1]:w for w in mats}
    state=[byname[zlib.crc32(name)^0xffffffff][7] for name in names]
    pix=next(d for k,t,d in rows if t==TEX and 'common' not in k and k.endswith('_BM'))
    return names,state,decode(gx.gu(pix,'bc3' if gx.info(pix)[2]==12 else 'bc1'))

def sample(m,slots,tex,ref):
    # Test one UV sample per triangle. This includes hidden triangles and
    # estimates mask rejection before filtering. It is not a pixel count.
    n=drop=0
    for z in m['mesh_list']:
        if z['material'] not in slots or z['stride']!=28:continue
        st=z['vertexStart']
        v=np.frombuffer(m['vb'],'u1',z['numVertices']*28,z['streamOff']+28*st).reshape(-1,28)
        uv=v[:,20:24].copy().view('<f2').astype(float)
        idx=np.frombuffer(m['ib'],'<u2',z['numIndices'],2*z['indexStart'])
        assert np.all(idx[3::4]==65535) and len(idx)%4==3
        tris=np.append(idx,65535).reshape(-1,4)[:,:3]-st
        assert np.min(tris)>=0 and np.max(tris)<len(v)
        q=uv[tris].mean(1)%1
        col=tex[(q[:,1]*tex.shape[0]).astype(int),(q[:,0]*tex.shape[1]).astype(int)]
        n+=len(tris);drop+=int((col[:,3]<=ref).sum())
    return n,drop

def check(x,z,folder=Path('dist')):
    dest=folder/ARCHIVE
    report=json.loads((folder/'manifest.json').read_text())
    with zipfile.ZipFile(dest) as f:
        paths=f.namelist()
        assert len(paths)==len(set(paths))==14 and set(paths)==set(report) and f.testzip() is None
    count=pieces=slots=0
    from os import environ
    cafe='GIGGI_WUA' in environ
    for g in 'mf':
        for n in range(563,567):
            for p in ['helm','body','arm','wst','leg']:
                k=path(g,n,p)
                old=original(x if n<565 else z,k)
                new=original(dest,k) if k in paths else old
                before=read(old)[1];after=read(new)[1]
                assert [(key,t) for key,t,d in before]==[(key,t) for key,t,d in after]
                assert [e for e in before if e[1]!=MRL]==[e for e in after if e[1]!=MRL]
                a,om,indices,m=mhgu(before)
                b,nm,ii,mm=mhgu(after)
                assert ii==indices and len(a)==len(b) and len(om)==len(nm)
                count+=1
                if cafe:
                    names,state,source_rgb=source(g,n,p)
                    assert len(names)==len(indices)
                    issues=set()
                    for l,i in enumerate(indices):
                        w=om[i]
                        if w[7]&0x1000000 and u('<I',a,w[13]+13*12+4)[0]==0x8e54a573 and not state[l]&8:
                            issues.add(i)
                    assert bool(issues)==(k in paths) and len(issues)<=1
                if old==new:continue
                assert sha(old)==report[k]['before'] and sha(new)==report[k]['after']
                j,=[idx for idx,(w,t) in enumerate(zip(om,nm)) if w!=t]
                src=om[j];dst=nm[j]
                surfaces=[l for l,i in enumerate(ii) if i==j]
                assert len(surfaces)==2 and dst[:7]==src[:7] and dst[8:]==src[8:]
                assert dst[7]&0xfff0ffff==0x8c800000 and dst[7]&0xf0000==src[7]&0xf0000
                header=u('<I',a,24)[0]+60*j
                altered={header+28,src[13]+100,src[13]+160}
                assert {i-i%4 for i in range(len(b)) if a[i]!=b[i]}==altered
                assert u('<I',b,dst[13]+100)[0]==0x9e8c857f and u('<I',b,dst[13]+160)[0]==0x171dd572
                rgba=decode(next(d for key,t,d in after if t==TEX and key.endswith(f'{n}_BM')))
                if cafe:
                    assert issues=={j}
                    assert all(b'_env' in names[l] and not state[l]&8 for l in surfaces)
                    np.testing.assert_array_equal(rgba,source_rgb)
                ntri,ndrop=sample(m,surfaces,rgba,(src[7]>>8)&255)
                assert ntri>0
                print(f'PASS {g}/{n}/{p}   {ntri} triangles on both solid panels, {ndrop} center samples at or below the old cutoff')
                slots+=len(surfaces);pieces+=1
    assert count==40 and pieces==14 and slots==28
    print('PASS 40 armor archives audited, 14 material records updated, 28 solid surfaces. All models, texture maps, mask maps and other payloads unchanged.')
    if cafe:print('PASS Confirmed the source flags for all 28 surfaces and exact base texture pixels against the original MH3U archives.')
    print('PASS All material names and texture references resolve. No quest, monster, weapon, save, equipment table or executable included.')
if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[-1]))
