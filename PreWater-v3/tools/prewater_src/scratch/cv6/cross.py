from inspect6 import *
import volcanic as v,lanes,waypoint,navigation
def analyze():
 a=6
 r={n:b for n,t,b in arc(z.read(ROOT+NX+'loc/arc/stage/map_com/m42.arc'))}
 t,ix,att=geom(a)
 for n,rows in [('fixed',[x[:3]for x in lanes.records(r['stage/_point_pos/map05/m05a06'])]),('wp',[n['pos'] for n in waypoint.parse(r['stage/_way_point/map05/m05a06'])['nodes']]),('spawn',[v.spawn(m)[1] for m in v.H if v.H[m][2]==6])]:
  k=0
  for p in np.array(rows):
   h=vertical(t[ix==8],*p[::2])
   if not len(h):continue
   hits=vertical(t[(ix!=8)&(att[ix,2]&0x8000==0)],*p[::2])
   if not len(hits) or min(abs(hits-p[1]))>4:print(n,'off',p.round(1),hits)
   k+=1
  print(n,k,len(rows))
 print('3U')
 for a in [3,6]:
  for y in lanes.records(r[f'stage/_point_pos/map05/m05a{a:02}']):
   if a==3 and y[8]!=4:continue
   print(a,y[3],y[8],np.round(y[:3]))
if __name__=='__main__':analyze()
