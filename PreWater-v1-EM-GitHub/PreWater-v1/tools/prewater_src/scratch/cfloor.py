from arena import *
v,t=col3(0,'g')
def y(x,z):
 tri=v[t[:,:3]].astype(float)
 r=[]
 for i,(a,b,c) in enumerate(tri):
  try:u,w=np.linalg.solve(np.stack([b-a,c-a]).T[[0,2]], [x-a[0],z-a[2]])
  except:continue
  if min(u,w,1-u-w)>=-.000001:r.append((round((a+u*(b-a)+w*(c-a))[1],1),int(t[i,3])))
 return sorted(set(r))
for x,z in [(9748,11564),(6270,10960),(13651,12370),(10000,12280),(10200,12200),(7500,11400),(11300,11400),(12000,11400),(10000,11400),(11000,11600),(10500,11400),(8500,11400),(6950,10900),(9000,11400)]:
 print(x,z,y(x,z))
