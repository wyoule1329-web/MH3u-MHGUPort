from fields import *
e=ELF.read_bytes()
o=0xde4360
arr=np.frombuffer(e,'>u4',(len(e)-o)//4,o).astype('i8')-0x10000000+o
for step in (64,):
 i=np.where((np.diff(arr)==step)&(arr[:-1]>0xf00000)&(arr[:-1]<len(e)))[0]
 for g in np.split(i,np.flatnonzero(np.diff(i)!=1)+1):
  if len(g)>=9:
   start=arr[g[0]];last=arr[g[-1]+1]
   print(hex(o+g[0]*4),len(g)+1,hex(start),hex(last),e[start:start+16].hex(),list(e[start+52:last+53:64]))
for f in sorted((CAFE/'arc/ID/map').glob('*')):
 print(f.name,[n.split('/')[-1] for n,t,b in cafe_arc(f) if t==0x241f5deb][:4])
