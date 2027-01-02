from pathlib import Path
import struct,re,capstone
d=Path('scratch/inspected-files/exefs/subsdk1').read_bytes()[256:]
def u(a):return struct.unpack_from('<I',d,a)[0]
def hits(v):
 if isinstance(v,int):v=struct.pack('<I',v)
 return [m.start() for m in re.finditer(re.escape(v),d)]
def dis(a,n=24):
 for i in capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM).disasm(d[a:a+4*n],a): print(f'{i.address:x}',i.mnemonic,i.op_str)
if __name__=='__main__':
 for k in [11299,11298,11156,11158,11198,b'ivory_lagiacrus\0',b'molten_tigrex\0']:
  print(k,[hex(a) for a in hits(k)])
 for a in hits(11299):
  if a>0x1b1000:print(hex(a),[hex(u(b)) for b in range(a-88,a+96,4)])
 print('zeros',[(hex(x.start()),len(x.group())) for x in re.finditer(b'\0{320,}',d[:0x184000])][-10:])
def branch(a):
 assert u(a)>>24 in (0xea,0xeb),hex(u(a))
 return a+8+((u(a)&0xffffff)^0x800000)*4-0x2000000
def hook(site):
 b=next(Path('scratch/inspected-files/exefs/').glob('*.ips')).read_bytes()
 i=5
 while i<len(b)-4:
  addr,n=struct.unpack_from('>IH',b,i); i+=6
  if addr-256==site:
   v=struct.unpack_from('<I',b,i)[0]
   w=site+8+(v&255)*0x40000-(0x2e19000-0x704000)
   t=branch(w)
   return w,t,branch(t+12)
  i+=n
