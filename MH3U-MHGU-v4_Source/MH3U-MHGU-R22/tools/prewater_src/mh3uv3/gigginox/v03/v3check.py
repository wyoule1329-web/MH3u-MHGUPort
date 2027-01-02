"""Read back the packaged attack, voice and timing records from the v3 output."""
from actor import *
import phases, csv
r=read((ROOT/ARC).read_bytes())[1]
assert r[653][2][21:25]==pe[11][2][20:24][::-1]
assert r[653][2][:21]+r[653][2][25:]==ku[653][2][:21]+ku[653][2][25:]
assert pe[1][0].endswith('_01_BM') and pe[4][0].endswith('_02_BM') and r[5][2]==skin.sac(ku[5][2])
img=tex.decode(r[3][2]).astype(float)
assert ((img[:,:,2]>img[:,:,1]+12)&(img[:,:,2]>img[:,:,0])).sum()>10000
print('PASS Gigginox scale 0.70, normal body and rage texture animation.')
# Use the position of Gigginox on the original MH3U icon page. Check the
# neighbouring v1 crop separately to prevent a one-cell regression.
sheet=tex.decode(gx.gu(next(d for k,t,d in w.cafe('arc/ID/ID_cock_eng.arc') if t==T and k.endswith('td_icon_m_ID_eng'))))
for typ,s in [('hd',144),('sd',72)]:
 path='mhgu_de/micon_'+typ+'.tex';atlas=tex.decode((ROOT/path).read_bytes())
 sample=atlas[5*s:6*s,6*s:7*s].astype(float)
 idx=np.floor((np.arange(s)+.5)*112/s).astype(int)
 errors=[np.abs(sample-sheet[224+idx[:,None],x+idx]).mean()for x in (784,896)]
 assert errors[0]<10<errors[1]
 print('PASS',typ,'icon. Mean channel error vs Gigginox and Barioth',*[round(x,2) for x in errors])
raw={k.split(chr(92))[-1][6:]:d for k,t,d in w.cafe('arc/sound/se/em/em004/snd_em004.arc')if t==0x617b0c47}
calls=list(csv.reader(open('sounds.csv')))[1:];assert len(calls)==43
for (host,name,count),(k,_,d) in zip(calls,r[16:59],strict=True):
 src=raw[name];size=up('<I',d,8)[0]
 assert k.endswith(host) and up('<2I',d,96)==(int(count),48000)
 assert d[120:120+size]==src[128:128+size] and not any(d[120+size:])
 assert up('<16h',d,24)==up('>16h',src,60)
 if host=='vo_bind':assert name=='vc_bind' and int(count)==209748
m=tm.parse(r[6][2])
cues=list(voice.cuepoints(r[15][2]))
assert all(b>=255 or m['remap'][b]<42 for i,f,q,b,*_ in cues)
assert [(i,f,q)for i,f,q,*_ in cues if i in (36,5036) and q in (151,152,153,199)]==[(36,58,151),(5036,80,151)]
for i,f,q in [(2074,52,109),(2064,74,103),(2064,116,22),(2074,64,22)]:
 assert (i,f,q) in [c[:3] for c in cues]
print('PASS 43 source DSP payloads and coefficient tables, cue joints and one MH3U roar request per roar slot.')
clips_used=list(csv.reader(open('motions.csv')))[1:]
paths={(int(x[0]),int(x[1])):list(map(int,x[-1].split('+')))for x in clips_used}
assert len(paths)==132 and len({n for v in paths.values()for n in v})==61
for key,steps in phases.plans.items():
 assert paths[key]==[s for s,_ in steps]
for b,i,f,s,g in [(0,36,58,5,106),(5,36,80,5,106),(2,74,59,55,110),(2,64,79,51,50),(2,64,116,37,14),(2,12,73,250,104),(2,12,114,250,168),(2,3,170,33,40),(2,37,94,33,40)]+[(2,j,t,49,90)for j,t in phases.release.items()]:
 assert any(k==s and (f,g)in nodes for k,nodes in phases.plans[b,i])
print('PASS motion plan for roar, landing, retreat, body press, sacs and all nine aimed spit slots. 61 distinct source clips.')
d=r[650][2];offset=272
for i in range(32):
 n,p=up('<II',d,16+8*i)
 assert offset==p and n<=4
 offset+=48*n
 if i in combat.shape_map:
  j,take=combat.shape_map[i];src=pe[19][2];base=up('>I',src,20+8*j)[0]
  assert n==len(take)
  for a,k in enumerate(take):
   b,c,s,radius=up('<3H6xf',d,p+a*48)
   if i not in (20,25):assert (b,c,s)==up('>3H',src,base+40*k)
   assert 0<radius<=up('>f',src,base+40*k+12)[0]
assert offset==len(d)
for i in range(65):assert r[649][2][16+32*i+25]<31
print('PASS',len(combat.shape_map),'attack groups within MH3U radius bounds. All contact group indices in bounds.')
a=ku[656][2];b=r[656][2]
assert len(a)==len(b)
rows=list(csv.reader(open('choices.csv')))[1:]
changed={int(x[-1]) for x in rows if x[4]!=x[5]}
assert {i for i in range(len(a))if a[i]!=b[i]}==changed
for j,off in set((int(x[0]),int(x[1]))for x in rows):
 row=next(x for k,rng,x in combat.decisions(b,'<',j)if k==off)
 assert sum(w for p,w,s in row)==100 and min(w for p,w,s in row)>0
print('PASS 10 ground choice tables total 100 each. Only',len(changed),'weight bytes changed. All branch destinations unchanged.')
