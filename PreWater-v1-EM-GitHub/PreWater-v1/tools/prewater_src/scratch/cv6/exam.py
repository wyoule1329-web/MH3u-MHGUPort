from ledge import *
def edges(data,which):
 (gs,gix,gatt),(ws,wix,watt)=data
 for j in np.unique(gix):
  use=gs[gix==j]
  print(j,len(use),[hex(n) for n in gatt[j,:4]],ranges(use.reshape(-1,3)))
 wt=ws[wix==which]
 for i,p in enumerate(wt):
  if i>5:break
  print('wall',i,p.round(1).tolist())
  for pt in p:
   cl=vertical(gs,*pt[::2])
   matches={}
   for j in np.unique(gix):
    k=np.linalg.norm(gs[gix==j]-pt,axis=2)
    if k.min()<200:matches[j.item()]=round(k.min().item())
   print(matches, np.round(np.unique(cl.round(2)),2).tolist())
if __name__=='__main__':
 edges(get('m05',1),0)
 print('Cafe')
 edges([geom(3),geom(3,True)],3)
