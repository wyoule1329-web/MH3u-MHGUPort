from an import *
import capstone,sim as s
raw=zipfile.ZipFile('VenomHunts.zip').read(ROOT+f.SUB)
def ds(a,c=32):
 d=capstone.Cs(0,0)
 for i in d.disasm(raw[a+256:a+256+c*4],a):
  print('%06x'%i.address,i.mnemonic,i.op_str)
patch=ips(get(f.IPS))
def hook(k,verbose=True):
 a=k+8+((f.u(patch[k])&255)<<18)-0x2715000
 if verbose:print(hex(k),hex(a),patch[k].hex())
 return a
if __name__=='__main__':
 for a in [0x5b0bd4,0x5b0a44,0x524770,0x526f48,0x67310,0x3a3178]:hook(a)
 for k,b in patch.items():
  if 0x5b0bc0<=k<=0x5b0d00 or 0x554d00<=k<=0x555200 or 0x560c00<=k<=0x560dd0:print(hex(k),b[:16].hex())
 print('notes strings', [raw[i-20:i+32] for i in [raw.find(b'hunter\'s notes'),raw.find(b'notes entry')]])
 print('Notes counts',[(hex(i),raw.find(struct.pack('<I',i))-256)for i in (0x162d9f0,0x183ec4c,0x241274,0x162d1f8,0x1631ef4)])
