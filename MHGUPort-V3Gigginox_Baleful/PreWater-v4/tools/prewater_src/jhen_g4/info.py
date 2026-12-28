from data import *
def parts(key,where='tundra'):
 for ix,n,f,r,d in db[key]:
  if f!=where:continue
  size=len(d)//n
  for i in range(n):yield ix+i,d[i*size:i*size+size] if not key.startswith('GMD/') else d[i]
def listdata(key,lim=6):
 print(key)
 for i,row in list(parts(key))[-lim:]:print(i,row.hex(' ',2) if type(row)==bytes else row)
