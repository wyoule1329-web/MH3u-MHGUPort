from state import *
import eq,materials as ludroth
sets=[(141,535),(142,536),(193,537),(194,538)]
def kit():
 for s,m in sets:
  for sex in 'mf':
   for part in equip.PART:
    a=f'arc/player/mod/{sex}/pl{s}/{sex}_{part}{s}.arc'
    tpl=f'arc/player/com/{sex}/533/{part}.arc'
    yield a,tpl,m
def outfit():
 for a,tpl,m in kit():
  eq.extract(a)
  path,b=ludroth.create(a,tpl,m)
  if Path(tpl).stem in ('leg','wst'):
   b=pack([(n,t,hips(d) if t==MOD else d)for n,t,d in arc(b)])
  yield path,b
if __name__=='__main__':
 for a,tpl,m in kit():eq.extract(a)
 for n,b in outfit():print(n,len(b))

# kind, series, native data, Cafe label, first entry, mesh, output model, template 
LINES=[
(2,0,6,'Hammer',102,30,114,7),(2,1,51,'Hammer',78,31,115,7),
(4,0,25,'Hbg',71,9,148,121),(4,1,8,'Hbg',43,24,147,121),
(6,1,39,'Lbg',57,30,151,122),(9,1,43,'Gunlance',15,13,103,147),
(7,0,3,'Lsword2',60,20,103,101),(7,1,10,'Lsword2',22,21,104,101),
(10,0,22,'Bow',71,33,100,2),(10,1,10,'Bow',77,16,101,2),
(11,1,34,'WSword',60,9,107,156),(12,0,35,'Pipe',80,17,158,134)]
from equip import transplant
import re
def buildasset(source,tpl,old,model):
    if model in (543,544):
        from ludroth import create
        return create(source,tpl,model)
    cf=list(cafe_arc(CAFE/source))
    name=f'{old:03}';target=f'{model:03}'
    orig=(gu/tpl).read_bytes() if (gu/tpl).exists() else read(tpl)
    mods={n.split('/')[-1][:-3]:d for n,t,d in cf if t==MOD}
    img=cafe_tex(next(d for n,t,d in cf if t==TEX and n.endswith('_BM') and 'common/' not in n))
    result=[];opaque={}
    for n,t,d in arc(orig):
        if t==MOD:
            label=n.split('/')[-1][:-3]
            d=transplant(mods.pop(label),d,opaque.setdefault(n.replace(name,target),set()))
        elif t==TEX and 'common/' not in n:
            a=tex.parse(d)
            # Alpha is a separate shader mask, not coverage.
            from PIL import Image
            pic=np.stack([np.asarray(Image.fromarray(ch).resize((a['width'],a['height']),Image.Resampling.LANCZOS))for ch in img.transpose(2,0,1)],axis=2)
            if n.endswith('_BM+A'):
                pic=np.repeat(pic[:,:,3:],4,axis=2);pic[:,:,3]=255
            else:assert n.endswith('_BM'),n
            d=encode(d,pic)
        elif t==MRL:
            # Keep the donor material keys, only relocate resource paths.
            d=re.sub(rb'(?:player|weapon)\\[^\0]+',lambda m:m[0].replace(name.encode(),target.encode()),d)
        elif t not in (TEX,0x66c89ed2):continue
        result.append((n.replace(name,target),t,d))
    assert not mods,mods.keys()
    path=tpl.replace(name,target)
    fixed=[]
    for n,t,d in result:
        if t==MRL:
            data=bytearray(d)
            keys={f.u(d,f.u(d,24)+60*j+4):j for j in range(f.u(d,8))}
            for key in opaque[n]:
                q=f.u(d,24)+60*keys[key]
                if f.u(d,q)==0x23823d1b:
                    assert tpl.endswith('w09/147.arc') and not data[q+31]&1
                    continue
                assert f.u(d,q)==0x5fb0ebe4
                # GU templates using BM alpha as coverage must not
                # discard the source's opaque material by its specular map.
                data[q+31]&=254
            d=bytes(data)
        fixed.append((n,t,d))
    return NX+path,pack(fixed)

def weapons():
 for k,j,src,key,idx,cid,new,tpl in LINES:
  path=eq.weapon(k,cid);eq.extract(path)
  yield buildasset(path,f'arc/weapon/w{k:02}/{tpl:03}.arc',tpl,new)
