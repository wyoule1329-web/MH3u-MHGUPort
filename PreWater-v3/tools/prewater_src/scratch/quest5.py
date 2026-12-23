from pathlib import Path
import struct,sys,zipfile,collections
sys.path.insert(0,'Lucent-v4/src')
import port
from port import NX,ROOT,arc
z=zipfile.ZipFile('Lucent-v4/build/MH3U-Port-Lucent-v4.zip')
read=lambda n:z.read(ROOT+NX+n)
def q(n):
 return {name:b for name,t,b in arc(read(f'loc/arc/quest/q{n:07}.arc'))}
def ex(n):return read(f'loc/quest/questData/questData_{n:07}.ext')
def title(n):return read(f'eng/quest/questData/questData_{n:07}_eng.gmd').split(b'\0')[-8].decode()
ids=sorted([int(k[-11:-4]) for k in z.namelist() if '/loc/quest/questData/questData_' in k and k.endswith('.ext')])
if __name__=='__main__':
 print('count',len(ids))
 a=ex(11369)
 print('ext',a[:100].hex(),a[192:223].hex(),a[-6:].hex())
 for i in [18,19,21,22,23,*range(24,31),*range(46,49),*range(85,88),211,212,213,219,220,221,222,367,368]:
  print(hex(i),a[i],[sorted(collections.Counter(ex(n)[i] for n in ids if n>=10000 and ex(n)[18]==st).items())[:6] for st in (7,11,12,13,14)])
 for name,b in q(11369).items():
  if 'rem_' in name:print(name,b[8],b[9],[struct.unpack_from('<HBB',b,24+4*j) for j in range(b[9])])
  if 'Link' in name:print([(o,b[o+4:o+20].split(b'\0')[0]) for o in range(168,308,20)])
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
b=z.read(ROOT+'exefs/subsdk1')[256:]
def dis(a,n=14):
 for i in Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(b[a:a+n*4],a):print(hex(i.address),i.mnemonic,i.op_str)
