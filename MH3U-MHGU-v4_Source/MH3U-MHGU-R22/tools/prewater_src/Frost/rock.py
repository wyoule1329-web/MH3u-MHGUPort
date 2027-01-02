from beam import parts
from common import *
def refs(b):
 return [s.decode().replace('\\','/')for s in re.findall(rb'(?:shell|effect|enemy)\\[\w\\]+',b)]
def stench_hit(d):
 return d[12:18]==bytes((1,0,0,0,0,4)) and d[24]==60 and d[28]==8

def steel():
 rows=actor(STEEL)
 cafe=one(ref(55),'em055_072')
 assert cafe[:4]==b'\0LFE'
 ptr=48+int.from_bytes(cafe[53:56],'big')
 palette=cafe[ptr+72:ptr+76][::-1][:3]
 assert palette==bytes([133,145,30])
 # Local versions of the exploding-rock and impact effects. Keep the normal
 # monster and gas palette intact and use the Steel source's green rock cue.
 variants=[];out=[]
 for n,t,b in rows:
  if n.endswith(('/em045_00_003','/em045_00_016')) and b[:3]==b'EFL':
   z=bytearray(b)
   for j,kind,p in parts(b):
    if kind not in (0,5,19,20,2):continue
    offsets={p+72,p+76}
    if h(b,p+66):
     cur=p+h(b,p+66)
     for i in range(b[cur]):offsets.update((cur+8+i*12,cur+12+i*12))
    for a in offsets:
     peak=max(b[a:a+3])
     z[a:a+3]=bytes(round(peak*c/max(palette)) for c in palette)
   variants.append((n.replace('_00_','_12_'),t,bytes(z)))
  if n=='effect/pel/em/em045_00u':
   assert len(variants)==2
   alt=b.replace(b'em045_00_003',b'em045_12_003').replace(b'em045_00_016',b'em045_12_016')
   variants.append((n.replace('00u','12u'),t,alt))
  if n.startswith('shell/em/em045_12')and t==DEF:
   b=b.replace(b'pel\\em\\em045_00u',b'pel\\em\\em045_12u')
  if n.startswith('shell/em/em045_12')and variants:
   out.extend(variants);variants=[]
  out.append((n,t,b))
 assert len(out)==len(rows)+3 and len(set((hashpath(n),t)for n,t,b in out))==len(out)
 eff={n:b for n,t,b in out if b[:3]==b'EFL'}
 pl=one(out,'/pel/em/em045_12u')
 for id,p,a in pel(pl)[2]:
  if id in (30,31,40,50):
   assert 'em045_12_' in p
   mask=u(pl,a+74)
   assert any(mask & u(eff[p],48+(u(eff[p],48+16*i)>>8)) for i,k,q in parts(eff[p]))
 count=0;hits=0;neutral=0
 allnames={n for n,t,b in out}
 for n,t,b in out:
  if not n.startswith('shell/em/em045_12')or t!=DEF:continue
  names=refs(b)
  assert set(names)<=allnames and 'effect/pel/em/em045_12u' in names
  hit=one(out,n+'_hitdata')
  size=one(out,n+'_hitsize')
  assert hit[:3]==b'HDS'and size[:3]==b'HTS'
  slots=[s for s in names if re.search(r'_hit\d{3}$',s)]
  assert len(slots)=={1:14,13:1,32:84}[int(n[-2:])]
  for slot in slots:
   for component in ('sh','hit','snd','ef'):
    assert slot[:-6]+component+slot[-3:]in names
   which=u(one(out,slot),20)
   assert which<u(hit,8)
   d=hit[16+56*which:16+56*(which+1)]
   assert d[25]<u(size,8)
   if h(d,4)>0:
    assert stench_hit(d);hits+=1
   else:neutral+=1
   count+=1
 assert count==99
 print('Steel: 99 projectile slots verified;',hits,'damaging slots with Stench,',neutral,'non-damaging. All private paths resolved.')
 raw=pack(out);assert list(arc(raw))==out
 return raw
if __name__=='__main__':print(len(steel()))
