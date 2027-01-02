"""Build the three-file Baleful Gigginox visual update from v1."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation
from ref import model, tools_mod as tm, tools_tex as tex
from fx import efl_units, rgb_fields
import arcpack
import manifest
import portrait2

BOSS = 'romfs/nativeNX/arc/enemy/em003_13.arc'
HD = 'romfs/nativeNX/mhgu_de/micon_hd.tex'
SD = 'romfs/nativeNX/mhgu_de/micon_sd.tex'
BEFORE = {
    BOSS: '1311c40c844575d18ed7de0daa6a70b71dd558731a638848aa5eb36e3fe12628',
    HD: '9abddc851c26522ca041a1736aa3e0a326d929c1b36944ed750199863a2da890',
    SD: '0c5c42d2e6e30583b13499d2a2ea99829e417f7dac9114b2837db90c6879079a',
}
ZIP = 'Baleful-Gigginox-v1-to-v2.zip'
ELECTRIC = (361,362,363,364,369,375,376,378,379,380,381,386,388,399)
INTACT = {'head': 20, 'belly': 3, 'tail': 12}


def coverage(m, indices):
    """Rasterize the indexed UV triangles of one or more live draw groups."""
    out = Image.new('L', (1024, 1024))
    draw = ImageDraw.Draw(out)
    for i in indices:
        x = m['mesh_list'][i]
        assert x['stride'] == 28
        start = x['streamOff'] + 28*x['vertexStart']
        a = np.frombuffer(m['vb'], 'u1', 28*x['numVertices'], start).reshape(-1,28)
        q = np.rint(a[:,20:24].copy().view('<f2').astype(float)*1024).astype(int)
        for tri in model.strip_triangles(m['ib'],x['indexStart'],x['numIndices']):
            draw.polygon(list(map(tuple,q[np.array(tri)-x['vertexStart']])),fill=255)
    return np.asarray(out) > 0


def masks(m):
    parts = {}
    for (name, i), group in zip(INTACT.items(), (1,6,11)):
        for offset in (0,1):
            mesh = m['mesh_list'][i+offset]
            assert (mesh['group'],mesh['material']) == (group+2*offset,1+2*offset)
        parts[name] = coverage(m, [i])
    glands = binary_dilation(np.logical_or.reduce(list(parts.values())), iterations=4)
    body = coverage(m,(5,6,14,15,22,23,28))
    body[816:1008,640:832] = False  # separately mapped sac island
    sac = np.zeros_like(body)
    sac[816:912,736:832] = True
    assert body.sum() == 715715 and not (glands & sac).any()
    return parts, glands, body, sac


def ramp(rgb, stops, colors):
    return np.stack([np.interp(rgb, stops, channel) for channel in zip(*colors)], axis=-1).round().astype('u1')


def paint_skin(raw, mask_set, state):
    parts, glands, body, sac = mask_set
    meta = tex.parse(raw)
    assert (meta['width'],meta['height'],meta['mips'],tex.FMT_GU[meta['fmt']]) == (1024,1024,11,'bc3')
    orig = tex.decode(raw)
    a = orig.copy()
    # Use the intact surfaces on both skin maps. The engine swaps each
    # independently to the pre-existing wound material when its part breaks.
    intensity = a[glands,:3].astype(float) @ [.32,.55,.13]
    a[glands,:3] = ramp(intensity, [28,100,176,244], [
        (2,81,53), (12,196,95), (39,249,139), (130,255,195)])
    # Keep the relief of the v1 capacitor. Its blue channel was clipped.
    a[sac,:3] = ramp(a[sac,1], [40,116,204,255], [
        (64,38,1), (177,132,4), (255,221,18), (255,250,128)])
    data = bytearray()
    mips = tex.mip_chain(a,11)
    for level,(w,h,b,bh,off,size) in enumerate(tex.gu_layout(1024,1024,11,'bc3')):
        block = tex.deswizzle(meta['data'][off:off+size],w,h,b,bh)
        if level < 5:
            k = 4 << level
            def blocks(mask):
                return mask.reshape(h,k,w,k).any((1,3))
            # Preserve v1 blocks at shared UV boundaries and all coarser mips.
            edit = blocks(glands) & ~blocks(body)
            if level < 3:
                edit |= blocks(sac)
            assert not (edit & blocks(body)).any()
            pixels = tex.to_blocks(mips[level]).reshape(h,w,4,4,4)[edit]
            # Never rewrite alpha or change the existing opaque material.
            if len(pixels):
                block[edit,8:] = tex.bc1_encode(pixels)
        data += tex.swizzle(block,16,bh)
    result = raw[:64] + data
    assert len(result) == len(raw)
    after = tex.decode(result)
    assert np.array_equal(orig[body],after[body]) and np.all(after[:,:,3] == 255)
    for name,mask in parts.items():
        rgb = after[mask,:3].astype(int)
        green = (rgb[:,1]>rgb[:,0]) & (rgb[:,1]>rgb[:,2])
        print(state,name,'mean RGB',rgb.mean(0).round(1),'green coverage %.2f%%'%(100*green.mean()))
        assert green.mean()>.97
    assert np.all(after[sac,0] >= after[sac,2])
    return result


def lightning(d):
    result = bytearray(d)
    count = 0
    for _,start,end in efl_units(d):
        for off in rgb_fields(d[start:end]):
            at = start+off
            rgb = d[at:at+3]
            r,g,b = rgb
            if r == g == b:
                continue  # preserve light cores, dust, and neutral fades
            assert b>max(r,g) or rgb == b'\xff\x7c\x7c', rgb.hex()
            peak, floor = max(rgb), min(rgb)
            result[at:at+3] = bytes((peak,round(peak*.86+floor*.10),round(floor*.48)))
            count += 1
    assert count
    return bytes(result),count


def enemy(blob):
    version, rows = arcpack.read(blob)
    assert version==17 and len(rows)==672
    out = rows.copy()
    mask_set = masks(tm.parse(rows[6][2]))
    for i,state in [(3,'Calm'),(0,'Enraged')]:
        out[i] = (*rows[i][:2],paint_skin(rows[i][2],mask_set,state))
    plist = rows[400][2]
    edits = 0
    refs = 0
    for i in ELECTRIC:
        key,kind,data = rows[i]
        assert kind == manifest.EFL
        # Private keys keep Khezu and regular Gigginox effects independent.
        new = key.replace('em003_00_', 'bg003_02_').replace('bgn01_burst','bgn02_burst')
        assert new!=key and len(new)==len(key) and key.encode() in plist
        refs += plist.count(key.encode())
        plist = plist.replace(key.encode(),new.encode())
        changed, count = lightning(data)
        edits += count
        out[i] = (new,kind,changed)
    assert out[364][2] == out[399][2]
    out[400] = (*rows[400][:2],plist)
    index = {manifest.key(k,t): i for i,(k,t,d) in enumerate(rows)}
    arc = rows[649][2]
    original = manifest.manifest(arc)
    new_ids = [manifest.key(*out[index[key]][:2]) for key in original]
    assert len(original)==428 and len(set(original)-set(new_ids))==len(ELECTRIC)
    new_arc = arc[:12]+b''.join(pack('<II',*key) for key in new_ids)
    out[649] = (*rows[649][:2],new_arc)
    assert {i for i, pair in enumerate(zip(rows,out)) if pair[0]!=pair[1]} == {0,3,400,649,*ELECTRIC}
    print('Electricity',len(ELECTRIC),'effects,',edits,'RGB fields,',refs,'particle references')
    packed = arcpack.build(out,9)
    assert arcpack.read(packed) == (17,out)
    resources = manifest.resources(packed)
    members = manifest.manifest(new_arc)
    assert set(members)<=resources.keys()
    assert not manifest.dependencies(resources,members)[1]
    assert not manifest.dependencies(resources,resources)[1]
    print('PASS 672 resources, 428 shell members, intact dependencies and original wound map')
    return packed


def icon(raw,n):
    new = portrait2.sheet(raw,n)
    before = tex.decode(raw)
    after = tex.decode(new)
    roi = np.s_[5*n:6*n,n:2*n]
    tile = after[roi].copy()
    target = portrait2.resize(portrait2.art(),n)
    assert np.array_equal(tile[:,:,3],target[:,:,3])
    after[roi] = before[roi]
    assert np.array_equal(after,before)
    print('PASS',n,'px portrait, only cell 36 changed, exact grid alpha')
    return new


def build(source,output):
    if source.is_file():
        with zipfile.ZipFile(source) as z:
            assets={k:z.read(k) for k in BEFORE}
    else:
        assets={k:(source/k).read_bytes() for k in BEFORE}
    for k,b in assets.items():
        if sha256(b).hexdigest()!=BEFORE[k]:
            raise ValueError('Expected unmodified Baleful v1 file at '+k)
    files={BOSS:enemy(assets[BOSS]), HD:icon(assets[HD],144), SD:icon(assets[SD],72)}
    output.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output/ZIP,'w') as z:
        for k,data in files.items():
            entry = zipfile.ZipInfo(k,(2026,1,1,0,0,0))
            entry.external_attr = 0o100644 << 16
            entry.create_system = 3
            z.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(output/ZIP) as z:
        assert z.testzip() is None and z.namelist()==list(BEFORE)
        assert all(z.read(k)==d for k,d in files.items())
    print('PASS installer',sha256((output/ZIP).read_bytes()).hexdigest())


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v1', type=Path, required=True, help='Baleful v1 ZIP or mod root')
    p.add_argument('--out', type=Path, default=Path('dist'))
    args = p.parse_args()
    build(args.v1,args.out)
