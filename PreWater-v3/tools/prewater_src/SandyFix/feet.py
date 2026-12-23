from now import *
import creatures as cr
def body(rows):return next(b for n,t,b in rows if t==MOD and n.startswith('enemy/') and n.endswith('/em055_00'))
def show(b):
 d,db,di,box,dp=cr.bone.sk('em055_00')
 z=equip.mod.parse(b);ps=[];tags=[]
 for x in z['mesh_list']:
  a=np.frombuffer(b,'u1',x['numVertices']*x['stride'],z['offsets']['vb']+x['streamOff']+x['vertexStart']*x['stride']).reshape(x['numVertices'],-1)
  p=a[:,:6].copy().view('<i2')/32767*di[0,0]+box[:3]
  if x["stride"] in [28,40]:ps.append(p); tags.append(db[a[:,16],0])
 ps=np.concatenate(ps);tags=np.concatenate(tags)
 for j in (7,8,40,16,17):
  p=ps[tags==j]
  if p.size:print(j,len(p),np.round(dp[list(db[:,0]).index(j)],1),'bounds',p.min(0).round(1),p.max(0).round(1),'lowest',p[np.argmin(p[:,1])].round(1))
if __name__=='__main__':
 for rows in (stock(55),list(arc(latest(actorfile(55))))):
  print([(n,len(b))for n,t,b in rows if t==MOD][:6]);show(body(rows))
