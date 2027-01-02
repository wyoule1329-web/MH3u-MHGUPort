"""Motion plans in host-frame coordinates. Each source clip retains local joint transforms.
The host still owns world displacement, attack windows and projectile creation."""
import numpy as np
from scan import up,clips,ku
# (source, host time, original MH3U frame). Overlap means a joint-space crossfade.
# Mouth launches follow the charge-off frames in the host PSL. MH3U's breath
# and spit sound requests fall on frames 88 and 90 of action 49.
plans={
 (0,36):[(5,[(0,0),(10,4),(44,71),(58,106),(65,110),(240,262),(342,374)])],
 (5,36):[(5,[(0,0),(10,4),(44,52),(80,106),(86,110),(268,262),(352,374)])],
 (0,18):[(116,[(0,0),(72,88),(151,144),(234,202)])],
 (0,20):[(107,[(0,0),(15,10),(92,100)])],
 (0,46):[(34,[(0,0),(46,34),(65,45),(78,56)]),(35,[(74,0),(96,48),(105,68)]),(37,[(96,0),(106,14),(174,64)]),(1,[(158,0),(200,42)])],
 (1,4):[(29,[(0,0),(10,6),(112,68)])],
 (2,1):[(47,[(0,0),(20,22),(49,42),(89,84),(170,192)])],
 (2,2):[(79,[(0,0),(30,38),(70,86),(120,192)])],
 (2,4):[(30,[(0,0),(42,31),(70,50),(76,56)])],
 (2,5):[(32,[(0,0),(15,6),(93,68)]),(1,[(80,0),(204,110)])],
 (2,6):[(30,[(0,22),(26,51),(28,56)])],
 (2,7):[(30,[(0,19),(10,29)])],
 (2,10):[(79,[(0,0),(55,49),(126,192)])],
 (2,11):[(47,[(0,0),(29,37),(70,85),(150,192)])],
 (2,14):[(31,[(0,0),(72,58),(160,120)])],
 (2,38):[(50,[(0,298),(126,416)]),(1,[(112,0),(260,130)])],
 (2,39):[(31,[(0,0),(42,58),(102,120)])],
 (2,40):[(31,[(0,0),(26,58),(96,120)])],
 (2,42):[(8,[(0,70),(127,130)]),(8,[(127,70),(254,130)])],
 (2,53):[(27,[(0,19),(21,46),(28,56)])],
 (2,57):[(30,[(0,18),(20,45),(28,56)])],
 (2,58):[(31,[(0,0),(32,58),(102,120)])],
 (2,62):[(30,[(0,18),(20,45),(28,56)])],
 (2,63):[(31,[(0,0),(32,58),(102,120)])],
 # Backward spit, airborne turn and landing. The old animation consisted
 # only of the last part, so the entire wind-up played as a landing.
 (2,64):[(51,[(0,0),(23,13),(79,50),(88,66)]),(53,[(84,0),(106,48),(115,68)]),(37,[(106,0),(116,14),(210,64)])],
 # Forward body press. Leave the recovery in the final third of the slot.
 (2,74):[(55,[(0,0),(24,43),(41,76),(59,110),(64,114),(102,198)]),(52,[(96,0),(182,64)])],
}
release={36:122,41:85,43:96,51:136,59:96,60:96,61:115,66:115,67:115}
for i,t in release.items():
 h=ku[10][2];end=up('<I',h,clips(h,'<')[i]+8)[0]-1
 plans[2,i]=[(49,[(0,0),(t-32,60),(t-2,88),(t,90),(t+24,130),(end,220)])]
# The sustained contact attack uses the gas-sack expansion, pulse and
# collapse rather than an unrelated feeding or ceiling pose.
for i,fire,loop,end in [(3,170,254,336),(12,114,192,274),(28,132,192,274),(37,94,192,274)]:
 plans[2,i]=[(50,[(0,0),(fire-14,142),(fire,174),(loop,232),(end,300)])]
for i in (13,29):plans[2,i]=[(50,[(0,232),(32,320),(100,416)])]
for i in (33,34,35):
 plans[2,i]=[(47 if i==33 else 79,[(0,0),(34,38),(66,86),(170,192)])]
def prepare(maps):
 maps[0].update({6:8,26:14,30:2,32:2,37:16,38:2,50:14,51:81,52:80,53:81,54:80,55:81,56:80,57:81})
 maps[1].update({1:28,2:28,3:27,6:28})
 maps[3].update({26:100,29:108})
 for (b,k),steps in plans.items():maps[b][k]=steps[0][0]
 import wings
 wings.apply(plans,maps)
def scheduled(key,g,src):
 steps=plans[key];out=[]
 for j,(s,nodes) in enumerate(steps):
  host,source=map(np.array,zip(*nodes));a,b=host[0],host[-1]
  assert max(source)<src[s][3] and min(source)>=0 and min(np.diff(host))>0,(key,s,g,nodes)
  assert 0<=a<b<g and (j or a==0) and (j<len(steps)-1 or b==g-1),(key,s,g,nodes)
  t=np.arange(g)
  wt=((t>=a)&(t<=b)).astype(float)
  if j:
   last=steps[j-1][1][-1][0]
   assert last>=a
   if last==a:out[-1][2][a]=0
   if last>a:
    v=np.clip((t-a)/(last-a),0,1)
    wt*=v*v*(3-2*v)
    out[-1][2][:]*=1-v*v*(3-2*v)
  out.append((s,np.interp(t,host,source),wt))
 return out

def carry(track,plan):
 # The source air loop has a zero translation that is relative to a
 # moving airborne controller. Restore that lift in the two NX ground
 # combos whose world channels supply horizontal movement only.
 from scipy.interpolate import PchipInterpolator
 ids=[i for i,_,_ in plan]
 if ids[:2] in ([34,35],[51,53]):
  dt=10 if ids[0]==34 else 0
  x=np.arange(len(track))+dt
  a,b=79,116
  t=np.array([a,82,85,88,92,96,100,104,107,111,114,b])
  y=[track[a-dt,1],180,413,653,795,796,710,592,490,309,160,track[b-dt,1]]
  mask=(x>=a)&(x<=b)
  track[mask,1]=PchipInterpolator(t,y)(x[mask])
 if ids[:2]==[55,52]:
  # Reconcile the longer GU lunge with the MH3U press. Move the
  # pelvis above the ground between wind-up and impact only.
  x=np.clip((np.arange(len(track))-32)/27,0,1)
  track[:,1]+=220*np.sin(np.pi*x)**2
 return track
