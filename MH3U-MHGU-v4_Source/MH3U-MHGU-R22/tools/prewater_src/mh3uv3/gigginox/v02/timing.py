"""Translate the original motion phases to the host's fixed animation slots.
The host still owns AI, collision events, and attack timing.
"""
import numpy as np
from motion import up,copytrack,clips,sample
from keyeval import unpack

import phases
chains={key:[i for i,_ in parts] for key,parts in phases.plans.items()}
paths=set()
def timeline(key,ids,src,g,loop,host,world):
 if key in phases.plans:return phases.scheduled(key,g,src)
 # Sequences with an intro and repeating action join at exactly the
 # host's loop frame. Short intros use a partial lead-in to the cycle.
 targets=np.arange(g)
 frames=[src[i][3]-1 for i in ids]
 loops=[up('>I',src[i][0],clips(src[i][0],'>')[i%100]+12)[0] for i in ids]
 if len(ids)==1:
  f=frames[0];l=loops[0];at=np.linspace(0,f,g)
  if 0<=loop<g-1 and l<f:
   if l==0 and loop>0:at=(targets-loop)*f/(g-1-loop)%f;at[-1]=f
   elif loop==0:at=np.linspace(l,f,g)
   else:at=np.interp(targets,[0,loop,g-1],[0,l,f])
  if key in paths:
   # Use distance along the original motion to follow accelerations and
   # pauses while preserving the endpoints of the controller's path.
   d,p,n,c=src[ids[0]]
   slot=next(a for a in range(p,p+36*n,36) if d[a]==255 and d[a+2]==4)
   tmp=bytearray(64);tmp[:36]=copytrack(tmp,d,slot,c,c)
   def path(buf,h,sz):
    dt,x=unpack(buf,h);val=sample(dt,x,np.arange(sz),False)
    ds=np.r_[0,np.linalg.norm(np.diff(val[:,:3],axis=0),axis=1)].cumsum()
    return .58*ds/max(ds[-1],.001)+.42*np.linspace(0,1,sz)
   ref=path(tmp,0,c);actual=path(host,world,g)
   at=np.interp(actual,ref,np.arange(c))
  # Short arrivals take the contact and recovery beats of landing.
  if key in [(0,24),(0,27),(0,30)]:at=np.linspace(28,f,g)
  return [(ids[0],at,np.ones(g))]
 if loop<g-1 and loop>0:
  ends=[0]+list(np.linspace(loop,g-1,len(ids)).round().astype(int))
 else:ends=np.rint(np.r_[0,np.cumsum(frames)]*(g-1)/sum(frames)).astype(int).tolist()
 result=[]
 for j,(idx,f) in enumerate(zip(ids,frames)):
  left,right=ends[j:j+2];same=len(set(ids))==1
  if same:
   start=loops[j] if j else 0
   if j==0 and loop>0 and idx!=8 and right < .65*f:
    start=max(0,f-(right-left)*f/(ends[2]-right))
   at=np.interp(targets,[left,right],[start,f])
   w=((targets>=left)&(targets<right if j<len(ids)-1 else targets<=right)).astype(float)
  else:
   # Interpolate in joint space across short overlaps.
   width=10
   a=left if j==0 else left-width
   b=right if j==len(ids)-1 else right+width
   if loop>0 and loop<g-1 and right==loop:b=right
   if loop>0 and loop<g-1 and left==loop:a=left-width
   at=np.interp(targets,[a,b],[0,f])
   w=np.ones(g)
   if j>0:
    stop=left if left==loop else left+width
    w*=np.clip((targets-a)/max(1,stop-a),0,1)
    if left==loop:at=np.interp(targets,[left,b],[0,f])
   if j<len(ids)-1:w*=np.clip((b-targets)/max(1,b-right+width),0,1)
   if left==loop:w[loop]=1
  result.append((idx,at,w))
 return result
def interpolate(raw,bone,kind,plan,g,loop):
 # Preserve the source's short flinches and pole changes, including the
 # previously discarded keys between the four-frame samples.
 rot=kind==0
 result=np.zeros((g,4));weight=np.zeros(g)
 for idx,at,wt in plan:
  d,p,n,f=raw[idx]
  a=next(a for a in range(p,p+36*n,36) if d[a]==bone and d[a+2]==kind)
  work=bytearray(64);work[:36]=copytrack(work,d,a,f,f)
  dt,x=unpack(work,0)
  if len(dt)==1:y=np.broadcast_to(x[0],(g,4)).copy()
  else:y=sample(dt,x,at,rot)
  if rot:y[(y*result).sum(1)<0]*=-1
  result+=y*wt[:,None];weight+=wt
 assert min(weight)>0
 result/=weight[:,None]
 if bone==0 and kind==1:result=phases.carry(result,plan)
 if rot:result/=np.linalg.norm(result,axis=1)[:,None]
 if 0<=loop<g-1:
  # Close any small discontinuity at a wrapped source pose.
  span=min(9,(g-1-loop)//3)
  goal=result[loop].copy()
  if rot and goal@result[-1]<0:goal=-goal
  if span and np.linalg.norm(goal-result[-1])>.0001:
   t=np.linspace(0,1,span+1)[:,None];t=t*t*(3-2*t)
   result[-span-1:]+=t*(goal-result[-1])
  result[-1]=goal
 if rot:
  result/=np.linalg.norm(result,axis=1)[:,None]
  # Keep all endpoints and loop joins fixed. Apply local normalized
  # quaternion averaging only around sharp single-frame reversals.
  # We leave normal attack wind-ups and speed changes alone.
  for _ in range(24):
   dots=(result[1:]*result[:-1]).sum(1)
   fast=np.abs(dots)<np.cos(np.deg2rad(36/2))
   if not fast.any():break
   use=np.flatnonzero(fast[1:]|fast[:-1])+1
   use=use[use!=loop]
   if not len(use):break
   q=result[use]
   update=2*q
   for side in [-1,1]:
    neighbor=result[use+side]
    update+=np.where((q*neighbor).sum(1,keepdims=True)<0,-neighbor,neighbor)
   result[use]=update/np.linalg.norm(update,axis=1)[:,None]
  result[1:]*=np.cumprod(np.where((result[1:]*result[:-1]).sum(1)<0,-1.,1.))[:,None]
 return result
