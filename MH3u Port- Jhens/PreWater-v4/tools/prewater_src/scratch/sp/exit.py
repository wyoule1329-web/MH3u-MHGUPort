from fields import *
for u,v,p,r,h,to,yaw in paths(ELF.read_bytes()):
 tri,ix,att=geom(u)
 vv=tri[(att[ix,2]&0x8000)==0].reshape(-1,3)
 rel=vv-p
 close=np.linalg.norm(rel[:,::2],axis=1)-r
 good=(rel[:,1]>=-50)&(rel[:,1]<h)
 if not np.any(good) or np.min(close[good])>-100:print(u,'->',v,'diff',np.min(close[good]) if np.any(good) else '--',np.min(close),vv[close.argmin()])
