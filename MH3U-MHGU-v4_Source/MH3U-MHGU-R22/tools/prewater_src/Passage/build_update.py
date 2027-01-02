"""Rebuild the two-map patch offline from four local v1 files. Writes a separate directory."""
import argparse,sys,struct,hashlib,json,zipfile,io,math
from math import atan2, degrees
from pathlib import Path
from functools import lru_cache

if not __debug__:
    raise SystemExit('Use Python without -O. The build must run its assertions.')
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('project', type=Path, help='PreWater source tree with tools/prewater.lock.json')
ap.add_argument('output', type=Path, help='New output folder')
ap.add_argument('--input', type=Path, help='v1 private archive, install ZIP or installed mod directory (default is the imported source tree)')
args=ap.parse_args()
OUT=args.output.resolve()
if OUT.exists():raise SystemExit('Please choose a new output path.')
project=args.project.resolve()
tools=project/'tools'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prewater_v1 import baseline
K=baseline(tools/'prewater.lock.json')
files={n:(key,size,h) for key,n,size,h in K['files']}
sys.path.insert(0,str(tools/'prewater_src'/'Coastal-Volcano-v7'/'src'))
from port import NX,arc
from build import pack
from runtime import asm,relative
from shorecheck import xyz
import fields as f,numpy as np,mod,tower,shore,sbc,lanes,waypoint,xfs
plans=json.loads(Path(__file__).with_name('routes.json').read_text(encoding='utf-8'))
source=args.input or project
if source.is_file():archive_source=zipfile.ZipFile(source)
@lru_cache(None)
def get(k):
    key,size,digest=files[k]
    if source.is_file():
        matches=[n for n in archive_source.namelist() if n==k or n.endswith('/'+k)]
        if len(matches)!=1:raise ValueError('Expected one file ending in '+k)
        b=archive_source.read(matches[0])
    else:
        imported='module/out/prewater' if key=='core' else 'maps/3u/'+key
        candidates=[source/k,source/imported/k,source/K['folder']/k]
        path=next((p for p in candidates if p.is_file()),None)
        if not path:raise FileNotFoundError(k)
        b=path.read_bytes()
    if len(b)!=size or hashlib.sha256(b).hexdigest()!=digest:
        raise ValueError('The input differs from locked PreWater v1 at '+k)
    return b

def u(b,a):return struct.unpack_from('<I',b,a)[0]
def pp(mp,a):return f'stage/_point_pos/map05/m05a{a:02}'
def ww(mp,a):return f'stage/_way_point/map05/m05a{a:02}'
def dist(p,q):return float(np.linalg.norm((np.asarray(p)-q)[::2]))
def com(mp):return get(MAP[mp])
def graph(mp):return sorted((int(a),int(z)) for a,rec in plans[str(mp)].items() for z in rec)
def loadplan(mp,a):
    return {int(z):(j,np.array(p),np.array(q)) for z,(j,p,q) in plans[str(mp)][str(a)].items()}
def track_template(keys):
    header=struct.pack('<11I',1,8,keys[-1][0],0x40007,28,0xf05cf980,32,0x6c801214,0x6c801214,len(keys)*256+22,0x85008d01)
    return header+b''.join(struct.pack('<I4fI',t,s,v,1,1,0x80000000)for t,s,v in keys)
# Begin overlay
def movement():
 b=bytearray(core)
 def put(at,src,orig=None):
  code=asm(at,src)
  assert code
  offset=at+256
  prev=asm(at,orig) if orig else bytes(len(code))
  assert len(prev)==len(code) and b[offset:offset+len(code)]==prev,hex(at)
  b[offset:offset+len(code)]=code
  return at+len(code)
 # The original guard validates stage, hunt, target, move and direction first.
 # Modify the saved type before the normal DE handler reads it.
 put(0x17b318,'blne 0x183000','strne r5,[r0]')
 end=put(0x183000,"""
  str r5,[r0]
  movw r2,#0x7628
  ldr r2,[r4,r2]
  cmp r2,#0
  bxeq lr
  ldr r1,[r6]
  cmp r1,#0
  beq wings
  cmp r1,#6
  beq leap
  cmp r1,#4
  beq dive
  cmp r1,#2
  bxne lr
  movw r0,#0xb5f0
  ldrh r0,[r4,r0]
  cmp r0,#55
  bne others
  add r3,r4,#0x1000
  ldrb ip,[r3,#0x54]
  add r3,r4,#0x7000
  ldrb r3,[r3,#0x3f8]
  orr r3,ip,r3,lsl #8
  movw ip,#0xa08
  cmp r3,ip
  movw ip,#0x80a
  cmpne r3,ip
  bxne lr
  b dive
 others:
  cmp r0,#56
  cmpne r0,#49
  cmpne r0,#67
  cmpne r0,#7
  cmpne r0,#76
  beq dive
  movw ip,#0x143
  cmp r0,ip
  movw ip,#0x14c
  cmpne r0,ip
  and ip,r0,#0xff
  cmpne ip,#7
  beq dive
  cmp ip,#32
  cmpne ip,#77
  cmpne ip,#42
  cmpne ip,#1
  cmpne ip,#2
  bxne lr
 wings:
  ldrb r0,[r2,#0x1b]
  cmp r0,#0
  ldrbne r0,[r2,#0x1c]
  cmpne r0,#0
  ldrbne r0,[r2,#0x1d]
  cmpne r0,#0
  bxeq lr
  cmp r1,#0
  moveq r3,#1
  beq commit
  mov r3,#1
  b supported
 leap:
  ldrb r0,[r2,#0x23]
  cmp r0,#0
  ldrbne r0,[r2,#0x24]
  cmpne r0,#0
  ldrbne r0,[r2,#0x25]
  cmpne r0,#0
  bxeq lr
  mov r3,#5
  b supported
 dive:
  ldrb r0,[r2,#0x18]
  cmp r0,#0
  ldrbne r0,[r2,#0x19]
  cmpne r0,#0
  bxeq lr
  mov r3,#3
 supported:
  ldrb r0,[r2,#8]
  cmp r0,r3
  ldrbne r0,[r2,#9]
  cmpne r0,r3
  ldrbne r0,[r2,#10]
  cmpne r0,r3
  ldrbne r0,[r2,#11]
  cmpne r0,r3
  bxne lr
 commit:
  str r3,[r6]
  bx lr
 """)
 assert end<=0x183200
 # Use GU's second leg to/from the actual mouth. Keep native dive and
 # underground movement active where the monster uses it.
 for start in (0x17b400,0x17b500,0x17b600,0x17b700):
  put(start+44,'mov r0,#0','mov r0,#1')
 put(0x17b900,'movw r1,#205','movw r1,#480')
 # On a stalled approach, do not 'arrive' on the other side of a wall.
 # Re-request the path using GU's own planner. Restore the previous count
 # on a graph miss. Keep the game responsible for any straight-line leg.
 put(0x17b97c,'b 0x183200','blt 0x17b9a8')
 end=put(0x183200,"""
  blt 0x17b9a8
  str r5,[r7]
  ldrh r1,[r8,#8]
  push {r1,r2}
  movw r0,#0xffff
  strh r0,[r8,#8]
  mov r0,r4
  mov r1,#1
 """)
 end=put(end,relative('r2',end,0x1b1000)+"""
  ldr r2,[r2]
  movw ip,#0x4b10
  movt ip,#0xb
  add ip,r2,ip
  blx ip
  pop {r1,r2}
  ldrh r0,[r8,#8]
  movw r2,#0xffff
  cmp r0,r2
  strheq r1,[r8,#8]
  strbne r5,[r8,#13]
  b 0x17b9a8
 """)
 assert end<=0x183400
 for i in range(3):
  off,va,n=struct.unpack_from('<III',b,16+i*16)
  H=0xa0+32*i
  if any(b[H:H+32]):b[H:H+32]=hashlib.sha256(b[off:off+n]).digest()
 return bytes(b)
ROOT=K['folder']+'/'
WATER=NX+'arc/stage/m40d/a03.arc'
MAP={m:NX+f'loc/arc/stage/map_com/m{m}.arc' for m in (40,42)}
CORE='exefs/subsdk1'
core=get(CORE)
v,m,gr=xyz(next(b for n,t,b in arc(com(40)) if n.endswith('m05a03d-a-g00')))
def collision(b):
 s=sbc.parse(b)
 g=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
 assert [sum(m==j) for j in [6,12,13]]==[84,148,56]
 assert (g[[6,12,13],2]==1).all()
 # GU Dunes shallow mud. Use matching bed and water contact, retaining the original terrain.
 for j,kind in [(6,2),(12,2),(13,4)]:g[j]=[0x2000000,0x1000106,kind,0,0,0,44862256,0]
 assert g[[6,12,13],2].tolist()==[2,2,4]
 s['groups']=g.astype('<u4').tobytes()
 result=sbc.write_gu(s)
 assert sbc.parse(result)['tris']==s['tris'] and sbc.parse(result)['verts']==s['verts']
 return result
wet=v[np.isin(m,[6,12])]
sheet=v[m==13]
def settle(p):
 x,y,z=p
 if not len(f.vertical(sheet,x,z)):return tuple(p)
 h=f.vertical(wet,x,z)
 if not len(h):return tuple(p)
 y2=min(h,key=lambda t:abs(t-y))
 if abs(y2-y)<.02:return tuple(p)
 assert -24<=y2<=1 and abs(y)<.05,(p,y2)
 return x,float(y2),z
def patrol(b):
 root=xfs.parse(b);k=0
 for o in xfs.walk(root):
  if o.get('mMapNo')!=5 or o.get('mAreaNo')!=3:continue
  for pt in shore.vh.arr(o,'mAreaDataArray'):
   p=struct.unpack('<3f',pt['mPointPos'].to_bytes(12,'little'))
   k+=p!=settle(p)
   pt['mPointPos']=int.from_bytes(struct.pack('<3f',*settle(p)),'little')
 assert k==2,k
 return xfs.build(b,root)
def visuals():
 rows=list(arc(get(WATER)))
 drift=track_template([(0,0,-0.),(150,.05,-0.),(300,0,-0.)])
 assert len(drift)==116 and u(drift,8)==300
 obj=mod.parse(next(b for n,t,b in rows if t==tower.MOD and n.endswith('m05a03d')))
 k,=[j for j,(n,t,b) in enumerate(rows)if t==tower.MRL and n.endswith('m05a03d')]
 lib=bytearray(rows[k][2])
 for j,pattern,period,amp in [(46,b'suimen_doro1',3000,.012),(67,b'mizugomi1',3000,.03),(68,b'suimen_anim4',1200,None),(69,b'suimen_yogore1',3000,.018)]:
  addr=u(lib,24)+60*j
  e=list(struct.unpack_from('<15I',lib,addr))
  tx=u(lib,20)+76*(u(lib,e[13]+124)-1)+12
  assert e[2]==800 and not e[12] and pattern in lib[tx:tx+64] and e[1]==tower.namehash(obj['material_names'][j])
  if amp is None:
   track=bytearray(track_template([(0,0,-0.),(500,0,1)]));assert len(track)==92
   struct.pack_into('<I2f',track,68,period,0,1)
  else:
   track=bytearray(drift)
   struct.pack_into('<If',track,68,period//2,amp)
   struct.pack_into('<I',track,92,period)
  struct.pack_into('<I',track,8,period)
  lib+=bytes(-len(lib)%16)
  e[12]=len(track);e[14]=len(lib)
  lib+=track
  struct.pack_into('<15I',lib,addr,*e)
 rows[k]=(*rows[k][:2],bytes(lib))
 return pack(rows)
def points(mp,a,b,rec):
 new=[]
 for row in lanes.records(b):
  flag,_,option,_,_,target=row[3:9]
  if not flag&3:
   if (mp,a)==(40,3):row=(*settle(row[:3]),*row[3:])
   new.append(row)
   continue
  _,p,q=rec[target];out=flag&3==2
  # Exit 0 / arrival 2 share a point. Their far partners have the reverse yaw.
  pos=p if out==(option==0) else q
  yaw=round(degrees(atan2((q-p)[0],(q-p)[2])))+(0 if out else 180)
  new.append((*pos,*row[3:6],215.,(yaw+180)%360-180,*row[8:]))
 return b[:12]+b''.join(struct.pack(lanes.FMT,*row) for row in new)
def way(mp,a,b,rec):
 ns=waypoint.parse(b)['nodes']
 ps=[k['pos'] for k in ns]
 if (mp,a)==(40,3):
  assert sum(p!=settle(p)for p in ps)==2
  ps=list(map(settle,ps))
 pairs={tuple(sorted((i,j)))for i,k in enumerate(ns)for j,*_ in k['links']}
 for j,p,q in rec.values():
  prev=j
  for x in [p,q]:
   if dist(ps[prev],x)<1:continue
   nxt=len(ps);ps.append(tuple(x))
   pairs.add((prev,nxt));prev=nxt
 assert len(ps)<=63
 return waypoint.build(waypoint.make(ps,sorted(pairs)))
def stage(mp):
 changes={}
 for a in sorted(set(i for i,z in graph(mp))):
  rec=loadplan(mp,a)
  assert set(rec)=={z for i,z in graph(mp)if i==a}
  changes[pp(mp,a)]=(points,a,rec);changes[ww(mp,a)]=(way,a,rec)
 rows=[]
 for n,t,b in arc(com(mp)):
  if mp==40 and n.endswith('m05a03d-a-g00'):b=collision(b)
  elif mp==40 and n=='enemy/area_patrol/em044_00_m32':b=patrol(b)
  elif n in changes:
   fn,a,rec=changes.pop(n)
   b=fn(mp,a,b,rec)
  rows.append((n,t,b))
 assert not changes
 return pack(rows)
def archive(label,db):
 fn=OUT/(label+'.zip')
 with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
  for n,b in db.items():
   i=zipfile.ZipInfo(ROOT+n,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,b)
 with zipfile.ZipFile(fn)as z:assert z.testzip() is None and {k[len(ROOT):]:z.read(k)for k in z.namelist()}==db
 print(fn,fn.stat().st_size)
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 new={CORE:movement(),WATER:visuals(),MAP[40]:stage(40),MAP[42]:stage(42)}
 archive('PreWater-Passage',new)
 for label,keys in [('1-Movement',[CORE]),('2-Sandy-Plains',[WATER,MAP[40]]),('3-Coastal-Volcano',[MAP[42]])]:
  archive(label,{k:new[k]for k in keys})
 archive('Restore-PreWater-v1',{k:get(k)for k in new})
if __name__=='__main__':main()
