import numpy as np
def smooth(x,loop):
 # Soften the sharpest angular reversals created by fitting faster slots,
 # preserving endpoint and repeat keys. x contains normalized quaternions.
 for _ in range(25):
  abrupt=(np.abs((x[1:]*x[:-1]).sum(1))<.916)
  if not abrupt.any():break
  idx=np.where(abrupt[1:]|abrupt[:-1])[0]+1
  idx=idx[idx!=loop]
  if not len(idx):break
  y=.25*x[idx-1]+.50*x[idx]+.25*x[idx+1]
  x[idx]=y/np.linalg.norm(y,axis=1)[:,None]
