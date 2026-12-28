"""Retain the cool light palette, roll off the sunlit end of baked lighting."""
import numpy as np
from struct import pack_into
import sdl
SDL=0x4c0db839
# Knee, slope above knee, fraction of stage key and fraction of bloom.
LIGHT={0:(84,.69,.87,.62),1:(49,.40,.53,.29),2:(51,.46,.81,.24),
       3:(80,.67,.91,.54),7:(52,.47,.89,.30),8:(79,.68,.96,.67),9:(81,.68,.78,.64)}
def schedule(i,data):
    if i not in LIGHT:return data
    s=sdl.parse(data)
    assert sdl.build(s)==data
    _,_,key,bloom=LIGHT[i]
    changes=[]
    for _,name,_,tracks in sdl.objects(s):
        for k,e in tracks.items():
            if not e['times']:continue
            rgb=alpha=1.
            if name.lower()=='s2-infinitelight' and k=='mColor':rgb=key
            elif name=='BloomFilter' and k=='mBloomColor':rgb=bloom
            elif name=='BloomFilter' and k=='mThrethold':
                sdl.set_values(s,e,[max(x,.98 if i in (1,2,7)else .94)for x in sdl.values(s,e)])
                continue
            elif name=='MhFilter' and k.startswith(('Top ','Btm ')) and i in (1,2,7):alpha=.55
            elif name=='GodRaysFilter' and k=='mColor' and i==1:alpha=.4
            else:continue
            changes.append(name.lower())
            sdl.set_values(s,e,[(a*rgb,b*rgb,c*rgb,d*alpha)for a,b,c,d in sdl.values(s,e)])
    assert {'s2-infinitelight','bloomfilter'}<=set(changes)
    out=sdl.build(s)
    assert len(out)==len(data) and sdl.build(sdl.parse(out))==out
    return out
def lighting(i,meshes,lib):
    if i not in LIGHT:return
    knee,slope,_,_=LIGHT[i]
    affected=0
    for j,h in enumerate(meshes):
        if not h['visible'] or h['mat'][7]>>24 not in (140,143):continue
        if h['tex'].lower().startswith(('sora','sky','moya','kumo','kage','mist','yuki9','hone','takibi','eda')):continue
        if h['mat'][3] not in (0x62b2d186,0x23baf188) and h['mat'][7]>>24!=140 and not (i==7 and j in (60,61)):continue
        v=h['v']
        rgb=v[:,20:23].astype(float)
        peak=rgb.max(axis=1)
        mask=peak>knee
        ratio=(knee+slope*(peak[mask]-knee))/peak[mask]
        v[mask,20:23]=np.rint(rgb[mask]*ratio[:,None]).astype('u1')
        affected+=int(mask.sum())
    if i==7:
        # b03 is a high-luminance white reflection texture with a painted
        # alpha mask. Borrow the alpha-blend state from the b11 snow layer.
        ref=meshes[41]['mat']
        assert ref[3]==0x23baf188
        for j in [60,61]:
            h=meshes[j];w=h['mat']
            assert h['tex']=='b03' and w[3]==0xd3b1d18e and w[4]==ref[4]
            assert {k for k,a in enumerate(meshes)if a['entry']==h['entry']}<={60,61}
            pack_into('<I',lib,h['entry']+12,ref[3])
            h['v'][:,23]=np.rint(h['v'][:,23]*.24).astype('u1')
    print('  Highlight rolloff on',affected,'vertices')
