import struct,capstone,numpy as np,re,collections
d=open('scratch/3u.elf','rb').read()
words=np.frombuffer(d,'>u4',0xde126c//4,0x1c0)
pc=lambda i: 0x2000020+int(i)*4
off=lambda p:p-0x2000000+0x1a0 if p<0x10000000 else p-0x10000000+0xde4360
def dis(a,n):
 for i in capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN).disasm(d[off(a):off(a)+4*n],a):print('%x'%i.address,i.mnemonic,i.op_str)
def cmp(v):return list(map(pc,np.flatnonzero((((words>>26)==11)|((words>>26)==10))&((words&65535)==v))))
if __name__=='__main__':
 for k in [59,60,61]:
  x=cmp(k)
  print(k,len(x),[(hex(a),n) for a,n in collections.Counter(p&~0xffff for p in x).most_common(6)])
def calls(t):
 i=np.arange(len(words),dtype=np.int64)
 return list(map(pc,np.flatnonzero(((words&0xfc000003)==0x48000001)&((i*4+0x2000020+((words&0x03fffffc).astype(np.int64)^0x2000000)-0x2000000)==t))))
def branch(a):
 v=struct.unpack_from('>I',d,off(a))[0]
 return a+((v&0x03fffffc)^0x2000000)-0x2000000 if v>>26==18 else 0
def triggered(start,n):
 return [(i,hex(branch(start+i*4))) for i in range(n) if any(branch(branch(start+i*4)+k) in (0x24e53d8,0x24e6448,0x24ea0c8) for k in range(0,16,4))]
