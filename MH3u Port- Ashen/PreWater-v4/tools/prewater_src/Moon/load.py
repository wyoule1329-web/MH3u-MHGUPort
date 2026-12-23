"""Load the locked mod files and the working Passage module without editing either."""
import argparse,sys,collections,zlib,math,re,struct,hashlib,json,zipfile
from functools import lru_cache
from pathlib import Path
if not __debug__:raise SystemExit('Use Python without -O so all validation runs.')
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('project',type=Path,help='PreWater EM project folder containing tools/prewater.lock.json')
ap.add_argument('input',type=Path,help='Original PreWater v1 private ZIP or mod folder before the Lucent patch')
ap.add_argument('passage',type=Path,help='PreWater-Passage.zip, 1-Movement.zip, or the installed Passage subsdk1')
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
if zipfile.is_zipfile(args.passage):
 with zipfile.ZipFile(args.passage) as z:core=choose(z,CORE)
else:core=args.passage.read_bytes()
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
tup=get
def data(k):return get(NX+k)
def u(b,a):return struct.unpack_from('<I',b,a)[0]
def h(b,a):return struct.unpack_from('<H',b,a)[0]
def one(rows,s):return next(b for n,t,b in rows if n.endswith(s))
# Verified byte for byte against regular GU em037_00.arc. The Green archive
# preserves every stock shell alongside an independent private copy.
def stock():return [(n,t,b) for n,t,b in arc(data('arc/enemy/em037_12.arc')) if n.startswith('shell/em/em037_00_')]
