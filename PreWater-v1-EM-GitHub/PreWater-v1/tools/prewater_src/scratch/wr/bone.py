from refs import *
def sk(m):
 b=next(b for n,t,b in mon(m) if t==MOD and n.startswith('enemy'))
 c=isinstance(m,int)
 if c:
  nb=struct.unpack_from('>H',b,6)[0];off=128
 else:nb=mod.parse(b)['bones'];off=132
 bb=np.frombuffer(b,'u1',24*nb,off).reshape(nb,24)
 inv=np.frombuffer(b,'>f4'if c else '<f4',16*nb,off+88*nb).reshape(nb,16)
 bounds=struct.unpack_from(('>'if c else '<')+'8f',b,80)
 pos=bounds[:3]-inv[:,12:15]
 if __name__=='__main__':
  print(m,np.round(bounds),inv[0][:3].round(1))
  print(' '.join('%d:%d,%d,%d'%(int(i),*p)for i,p in zip(bb[:,0],pos)))
 return b,bb,inv,bounds,pos
if __name__=='__main__':
 for m in [45,'em016_00',48,'ems011_00','em047_00']:sk(m)
