"""Load the locked mod files and the three updates without editing either."""
import argparse,sys,collections,zlib,math,re,struct,hashlib,json,zipfile
from functools import lru_cache
from pathlib import Path
if not __debug__:raise SystemExit('Use Python without -O so all validation runs.')
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('project',type=Path,help='PreWater EM project folder containing tools/prewater.lock.json')
ap.add_argument('input',type=Path,help='Original PreWater v1 private ZIP or mod folder before the Lucent patch')
ap.add_argument('passage',type=Path,help='PreWater-Passage.zip')
ap.add_argument('lucent',type=Path,help='Lucent-Update.zip')
ap.add_argument('pulse',type=Path,help='Pillars-and-Quills.zip')
ap.add_argument('steel',type=Path,help='3U Wii U em055.arc')
ap.add_argument('glacial',type=Path,help='3U Wii U em057.arc')
ap.add_argument('output',type=Path,help='New directory for ZIPs')
args=ap.parse_args()
tools=args.project.resolve()/'tools'
sys.path[:0]=[str(tools/'prewater_src'/'Coastal-Volcano-v7'/'src'),str(tools)]
import port,arcpack,xfs,sbc,emc
import numpy as np
from port import arc,NX
from build import pack
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prewater_v1 import baseline
K=baseline(tools/'prewater.lock.json')
files={n:(key,size,digest) for key,n,size,digest in K['files']}
F=args.output.resolve()
if F.exists():raise SystemExit('Please supply an unused output directory.')
ROOT=K['folder']+'/'
CORE='exefs/subsdk1'
MON=NX+'arc/enemy/em037_02.arc'
Q=11369
QUEST=NX+'loc/arc/quest/q0011369.arc'
DATA=NX+'loc/quest/questData/questData_0011369.ext'
LINK=NX+'loc/quest/questLink/questLink_0011369.qdl'
TUNDRA=NX+'mhgu_de/tundra.bin'
def choose(z,k):
 paths=[s for s in z.namelist() if s==k or s.endswith('/'+k) or (k==TUNDRA and s.endswith('/tundra/gen/tundra.bin'))]
 if len(paths)!=1:raise ValueError('Expected one entry for '+k)
 return z.read(paths[0])
source=args.input.resolve()
if source.is_file():original=zipfile.ZipFile(source)
@lru_cache(None)
def get(k):
 key,size,digest=files[k]
 if source.is_file():b=choose(original,k)
 else:
  opts=[source/k,source/K['folder']/k,source/'module/out/prewater'/k,source/'maps/3u'/key/k,source/'monsters/3u'/key/k]
  if k==TUNDRA:opts.append(source/'maps/3u/tundra/gen/tundra.bin')
  path=next((f for f in opts if f.is_file()),None)
  if not path:raise FileNotFoundError(k)
  b=path.read_bytes()
 if len(b)!=size or port.sha(b)!=digest:raise ValueError('Mismatch against PreWater v1 at '+k)
 return b

from build import cafe_arc,tex,encode
from PIL import Image
import lmt
from runtime import asm,relative
D=F
def data(k):return get(NX+k)
def one(rows,s):return next(b for n,t,b in rows if n.endswith(s))
passage=zipfile.ZipFile(args.passage)
pulse=zipfile.ZipFile(args.pulse)
lucent=zipfile.ZipFile(args.lucent)
verified=json.loads(Path(__file__).with_name('manifest.json').read_text())
def current(k):
 for z in [pulse,lucent,passage]:
  if ROOT+k in z.namelist():
   b=z.read(ROOT+k)
   break
 else:b=get(k)
 assert hashlib.sha256(b).hexdigest()==verified[ROOT+k]['before'],k
 return b
core=choose(passage,CORE)
plugin=current(CORE)
MAP=NX+'loc/arc/stage/map_com/m39.arc'
ICE=NX+'arc/enemy/em049_01.arc'
FIRE=NX+'loc/arc/stage/map_com/m42.arc'
HD=NX+'mhgu_de/micon_hd.tex'
SD=NX+'mhgu_de/micon_sd.tex'
DEF=0x4aa69872
def hashpath(n):
 return zlib.crc32(n.replace('/',chr(92)).encode())^0xffffffff
def family(k,variant=2):
 return f'shell/em/em037_{variant:02}_shell{k:02}/em037_{variant:02}_{k:02}'
CTX=0x24d380 # actor, record, ticks left, sharpen serial+1, spin acknowledgement
def imm(reg,v,cond=''):
 return f'movw{cond} {reg},#{v&65535}\nmovt{cond} {reg},#{v>>16}\n'
D.mkdir(parents=True)
P=D
STEEL=NX+'arc/enemy/em045_12.arc'
def last(k):return current(k)
def actor(k):return list(arc(last(k)))
def ref(i):
 assert i==55
 return list(cafe_arc(args.steel))
def u(b,a):return struct.unpack_from('<I',b,a)[0]
def h(b,a):return struct.unpack_from('<H',b,a)[0]
TAIL=(5,6,9,10,17,18,19,20,21,25,26,27,28,29,30)
ADDED=[5,6,9,10,11,12,17,28,29,30]
def pel(b):
 assert b[:4]==b'PEL\0'
 i=8;out=[]
 for j in range(3):
  a=[]
  num=u(b,i);i+=4
  for k in range(num):
   p=i+1+b[i]
   a.append((h(b,p+50),b[i+1:p].decode().replace('\\','/'),p))
   i=p+162
  out.append(a)
 assert i==len(b)
 return out
