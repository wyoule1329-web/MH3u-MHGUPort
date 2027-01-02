import sys, json,struct,hashlib,zipfile,re,os,math,zlib
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
import argparse
if not __debug__:
 raise SystemExit("Run without -O to keep all safety checks enabled.")
ap=argparse.ArgumentParser(description="Build Phase 2 and its separate V2 restore package from private local inputs.")
ap.add_argument("project",type=Path,help="PreWater-v2 source directory")
ap.add_argument("archive",type=Path,help="Complete V2 mod ZIP with the original NoSwim layout")
ap.add_argument("output",type=Path,help="New directory for the ZIP files")
args=ap.parse_args()
project=args.project.resolve(strict=True)
OUT=args.output.resolve()
if OUT.exists(): raise SystemExit("Choose an unused output directory.")
sys.path[:0]=[str(project/'tools/prewater_src/Coastal-Volcano-v7/src'),str(project/'tools')]
import prewater,port,xfs,tex,arcpack
from port import NX,arc
from build import pack
from prewater_src.prewater_v1 import phase_tables
K,files=phase_tables(prewater,'Phase2')
ROOT=K['folder']+'/'
archive=zipfile.ZipFile(args.archive)
@lru_cache(None)
def get(n):
 owner,loc,size,digest=files[n]
 b=archive.read(ROOT+n)
 if len(b)!=size or hashlib.sha256(b).hexdigest()!=digest:
  raise ValueError("V2 data required for "+n)
 return b
def mp(m):return NX+'loc/arc/stage/map_com/m%02d.arc'%m
def qarc(q):return NX+'loc/arc/quest/q%07d.arc'%q
def qdata(q):return NX+'loc/quest/questData/questData_%07d.ext'%q
def qlink(q):return NX+'loc/quest/questLink/questLink_%07d.qdl'%q
def u(b,i):return struct.unpack_from('<I',b,i)[0]
def h(b,i):return struct.unpack_from('<H',b,i)[0]
def sf(i):return struct.unpack('<f',struct.pack('<I',i))[0]
CORE='exefs/subsdk1'
core=get(CORE)
