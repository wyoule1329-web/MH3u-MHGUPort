from look import *
def data(m):
 b,bb,inv,box,pos=bone.sk(m)
 n=len(bb)
 base=128 if type(m)==int else 132
 local=np.frombuffer(b,('>'if base==128 else '<')+'f4',16*n,base+n*24).reshape(n,4,4)
 return bb,pos,local
if __name__=='__main__':
 for m in [45,'em085_02','em093_00']:
  print(m)
  bb,pos,loc=data(m)
  for i,k in enumerate(bb[:,0]):
   parent=int(bb[i,1]);par=bb[parent,0] if parent!=255 else -1
   if k in [0,1,2,3,4,5,100,101,102,103,104,105,130,131,140,141,142,143,144,13,14,15,18] or pos[i,2]<-100:
    print('%2d %3d<-%3d %s %s'%(i,k,par,str(pos[i].round(1)),str(loc[i,3,:3].round(1))))
