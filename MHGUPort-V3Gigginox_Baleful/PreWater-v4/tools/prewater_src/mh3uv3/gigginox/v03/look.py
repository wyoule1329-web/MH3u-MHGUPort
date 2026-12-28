from qc import *
from actor import ROOT,ARC
from keyeval import unpack,pack_into,sample
def pose(bank,slot,frame):
 h=clips(bank,'<')[slot];r,n,f,l=up('<4I',bank,h);z=bytearray(bank)
 for i in range(r,r+36*n,36):
  if bank[i+3]==255 or bank[i] in (1,2):continue
  dt,x=unpack(bank,i)
  vec=sample(dt,x,[min(f-1,int(frame*f))],bank[i+1]==0)[0]
  pack_into('<4f',z,i+16,*vec)
 return z
rr=read((ROOT/ARC).read_bytes())[1];m=tm.parse(rr[6][2])
def img(b=0,j=1,f=0,angle=32,br=False,sz=380):
 return render(m,rr[3][2],pose(rr[8+b][2],j,f),j,angle=angle,sz=sz,broken=br)
if __name__=='__main__':
 output('model.ppm',np.hstack([img(),img(2,35,.35,60),img(3,18,1,68,True)]))
