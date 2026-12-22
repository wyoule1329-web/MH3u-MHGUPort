from mapgear import *
import eq,re
kinds=[(1,50),(2,47),(7,14),(7,18),(10,29),(10,30)]
def path(sex,num,part):return f'arc/player/mod/{sex}/pl{num}/{sex}_{part}{num}.arc'
def wpaths():return [eq.weapon(i,j)for i,j in kinds]
def paths():return [path(sex,num,part) for num in [171,172,165,166]for sex in 'mf'for part in ['helm','body','arm','leg','wst']]+wpaths()
if __name__=='__main__':
 cnt=Counter()
 for p in paths():
  for n,t,d in cafe_arc(eq.extract(p)):
   if t!=MOD:continue
   h=struct.unpack_from('>4s4H13I',d)
   mats=[d[i:i+128].split(b'\x00')[0].decode() for i in range(h[-4],h[-3],128)]
   for i in range(h[3]):cnt[hex(struct.unpack_from('>I',d,h[-3]+48*i+20)[0])]+=1
   if p in paths()[:5]+wpaths():print(n.split('/')[-1],list(d[128:128+24*h[2]:24]),mats)
 print(cnt)
 for p in ['arc/player/com/m/533/'+n+'.arc' for n in ['helm','body','leg','arm','wst']]+['arc/weapon/w01/029.arc','arc/weapon/w07/101.arc','arc/weapon/w10/141.arc','arc/weapon/w02/007.arc']:
  for n,t,d in arc((gu/p).read_bytes() if (gu/p).exists() else read(p)):
   if t==MOD:
    m=mod.parse(d);print(n.split('/')[-1],list(d[132:132+24*m['bones']:24]),m['material_names'])
