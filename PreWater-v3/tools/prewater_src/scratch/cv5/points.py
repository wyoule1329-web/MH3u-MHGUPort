from volcanic import *
for m in SCRIPTS:
 try:print(m,transitions(m).keys())
 except Exception as e:print(e)
 for a,row in points(m)[0].items():
  n=0;valid=[]
  for i,p in enumerate(row):
    r=navigation.sample(a,*p)
    if r is not None and navigation.obstacles(a,p)>280 and not any(np.linalg.norm((p-g)[::2])<radius+200 for u,v,g,radius,*_ in paths(ELF.read_bytes()) if u==a):
     valid.append(i)
  print(' ',a,valid,'patrol',points(m)[1][a][:1])
