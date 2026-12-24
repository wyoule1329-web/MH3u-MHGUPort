from pathlib import Path
import struct,sys
from collections import defaultdict
def U(b,o=0): return struct.unpack_from('<I',b,o)[0]
def S(b,o):return b[o:b.index(0,o)].decode()
def sections(d):
 for j in range(struct.unpack_from('<H',d,6)[0]):
  tag,o,l=struct.unpack_from('<4sII',d,32+j*12)
  yield tag.decode(),d[o:o+l]
def tables(d):
 for tag,s in sections(d):
  if tag not in ['TBLA','TXTA']:continue
  for j in range(U(s)):
   if tag=='TBLA':
    row=s[4+40*j:44+40*j];name=S(s,U(row));base,n,of=struct.unpack_from('<3I',row,28)
    size=struct.unpack_from('<H',row,26)[0]
    yield name,base,n,row,s[of:of+n*size]
   else:
    row=s[4+16*j:20+16*j];name=S(s,U(row));base,n,of=struct.unpack_from('<3I',row,4)
    yield 'GMD/'+name,base,n,row,[S(s,U(s,of+4*t)) for t in range(n*7)]
def collect():
 gather=defaultdict(list)
 for f in sorted(Path('raw/bin').glob('*.bin')):
  for name,base,n,row,d in tables(f.read_bytes()):gather[name].append((base,n,f.stem,row,d))
 for a in gather.values():a.sort()
 return gather
