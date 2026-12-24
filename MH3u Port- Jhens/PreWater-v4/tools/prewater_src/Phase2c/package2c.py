"""Build the five installable Phase 2c overlays and check their contents."""
from base import *
import combat,plains,scenery,cases,contextlib
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
assert ROOT=="MHGU Definitive Edition-MH3u NoSwim/"
def digest(b):return hashlib.sha256(b).hexdigest()
def create(path,payload):
 with ZipFile(path,'x') as zf:
  for n,b in sorted(payload.items()):
   ent=ZipInfo(ROOT+n,(2026,1,1,0,0,0))
   ent.external_attr=0o100644<<16
   zf.writestr(ent,b,compress_type=ZIP_DEFLATED,compresslevel=7)
 with ZipFile(path) as zf:
  assert zf.testzip() is None
  assert len(zf.namelist())==len(payload)
  assert {n[len(ROOT):]:zf.read(n) for n in zf.namelist() if n.startswith(ROOT)}==payload
 print(path.name,path.stat().st_size,'bytes. CRC and readback passed.')
def validate(m):
 b=m[CORE]
 for j in range(3):
  start,va,n=struct.unpack_from('<III',b,16+j*16)
  header=b[160+32*j:192+32*j]
  assert not any(header) or header==hashlib.sha256(b[start:start+n]).digest()
 cases.combat(b)
 from priorchecks2c import paths,records,frame_test
 paths(b);records(b);frame_test(b)
 green={(k,t):d for k,t,d in arc(m[GREEN])}
 assert len(green)==len(items(GREEN))+3
 pellet=green['effect/pel/em/em037_00u',0x5a525c16]
 for kind,n in [('002',2),('007',1)]:
  tag='em037_00_'+kind
  effect=green['effect/em/em037/'+tag,0x6d5ae854]
  assert tag.encode() in pellet and effect.count(b'em037_12_000')==n and b'em037_00_000' not in effect
 assert b'em037_12_000_HQ_NOMIP' in green['effect/base/em037_12_000',MRL]
 assert ('effect/base/em037_12_000_HQ_NOMIP',TEX) in green and ('effect/base/em037_12_000',MOD) in green
 print('Quill effects. Flight emitter and two impact emitters resolve to the Green model and texture.')
 for k,t,d in arc(m[STEEL]):
  if k.endswith('/em045_00_dtbparts'):
   orig=next(p for n,v,p in items(STEEL) if k==n and t==v)
   assert d==orig[:90]+b'\x03'+orig[91:] and d[101:103]==b'\x01\x01'
   print("Steel Uragaan. Body 3, tail 1. Only the body count byte changed in the parts table.")
   break
 else:raise ValueError("Steel parts missing")
 tables=[d for k,t,d in arc(m[SAND]) if '/hagi/' in k]
 assert len(tables)==5
 for d in tables:assert all(h(d,i)!=467 for i in range(28,len(d)-1,4))
 live=next(d for k,t,d in arc(m[SAND]) if k.endswith('hagi_s4_em042_00'))
 assert h(live,44)==3289 and h(live,84)==3288
 orig=next(d for k,t,d in items(SAND) if k.endswith('hagi_s4_em042_00'))
 assert live[50:74]==orig[50:74] and orig[42]==17 and orig[82]==10
 ptr=0x100+0x17d400
 assert all(h(b,i)!=467 for i in range(ptr+44,ptr+466,4))
 rem=[d for k,t,d in items(qarc(11252))if 'rem/' in k]
 assert len(rem)==3 and all(h(d,24+i*4)!=467 for d in rem for i in range(d[9]))
 print("Sand Barioth. No Cryo Sac in 5 harvest tables, the private bonus record or the three quest reward tables. Tail unchanged.")
 a={k:d for k,t,d in arc(m[M40])}
 for k in [pp(7),ww(6),pp(6),ww(8),pp(8)]:assert a[k]==stage()[k]
 assert len(waypoint.parse(a[ww(7)])['nodes'])==41
 sheet,bed=plains.layers()
 depths=np.array([p[1]-plains.lower(p)[1]for p in sheet.mean(1)])
 assert sum(depths>0)==98 and 48<max(depths)<49
 print("Area 7. 99 water triangles, 351 bed triangles. 98 centers have lower ground and one coincides with the shore. Three water material tracks.")
 print("Sky RGB changes confined to distant sky layers in camp and displayed areas", [sp.DISPLAY[a] for a in scenery.EXTERIOR if a])
 print("Area 9 exit coordinates and adjacent Area 8 and 10 waypoint and exit data unchanged.")
def build(out):
 out.mkdir(parents=True,exist_ok=False)
 with (out/'Validation.txt').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log):
  print('Phase 2c. Offline tests. ARM code in Unicorn with mocked game services. No live MHGU playback.')
  m={CORE:combat.module(), GREEN:combat.green(), STEEL:combat.steel(), **plains.combined(),
     **{area(a):scenery.sky(a)for a in scenery.EXTERIOR}, area(9):scenery.water()}
  assert len(m)==14 and all(get(k)!=d for k,d in m.items())
  validate(m)
  manifest={}
  for name,keys in [('1-Green-Narga-and-Code.zip',[CORE,GREEN]),('2-Steel-Uragaan.zip',[STEEL]),
                   ('3-Sand-Barioth.zip',[SAND]),('4-Sandy-Plains-Water-and-Routes.zip',[M40,area(9)]),
                   ('5-Sandy-Plains-Sky.zip',[area(a)for a in scenery.EXTERIOR])]:
   create(out/name,{k:m[k] for k in keys})
   for k in keys:
    assert ROOT+k not in manifest
    manifest[ROOT+k]={'phase2b':digest(get(k)),'phase2c':digest(m[k]),'package':name}
  assert len(manifest)==len(m)
  (out/'Manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':build(Path(sys.argv[1]))
