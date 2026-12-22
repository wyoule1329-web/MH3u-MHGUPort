from scanner import *
from qmap import *
def locate(needle):
 tgt=v9.find(needle)-256;assert tgt>0
 literals=[]
 for i in range(0,0x177000,4):
  val=f.u(v9,i+256);d=tgt-val-8
  if 0<i-d<4200:
   for j in range(d-4,d+5,4):
    if 0<j<0x177000 and (f.u(v9,j+256)&0xff0f0000)==0xe00f0000:literals.append((hex(i),hex(j)))
 print(needle,hex(tgt),literals[:5])
if __name__=='__main__':
 for needle in [b'delex: ems049 %x net',b'delex: pack record',b'delex: %x %s: floor',b'delex: ems049 %x action',b'delex: %x AI condition',b'0x68886c zone id',b'delex: ground word',b'delex: uEms049_00 new_instance']:locate(needle)
