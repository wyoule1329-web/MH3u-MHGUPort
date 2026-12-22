from venom import *
b=ELF.read_bytes()
if __name__=='__main__':
 c=np.frombuffer(b,'>u2')
 for grp in [ITEMS[:6],ITEMS[6:]]:
  x=np.where(np.isin(c,grp))[0]
  x=x[(x>0xdf0000//2)&(c[x+1]<11)&(c[x+1]>0)]
  print(len(x),[hex(a*2)for a in x if a>=0xe00000//2][:42])
  for a in x:
   if a*2<0xf28000:continue
   print(hex(a*2),' '.join('%04x'%v for v in c[a-8:a+10]))
