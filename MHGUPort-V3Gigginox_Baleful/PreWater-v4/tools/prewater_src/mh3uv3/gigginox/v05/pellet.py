from scan import up
def records(d):
 p=8
 for idx in range(3):
  n=up('<I',d,p)[0];p+=4
  if n>1000:break
  for _ in range(n):
   l=d[p];dest=d[p+1:p+1+l].decode();p+=3+l
   r=d[p:p+160]
   yield idx,dest,*up('<HH',r,48),p,r
   p+=160
  if p==len(d):break
