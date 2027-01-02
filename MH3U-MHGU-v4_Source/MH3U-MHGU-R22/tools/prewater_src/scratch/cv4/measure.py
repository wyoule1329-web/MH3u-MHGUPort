from fields import *
import mod
from tower import MOD
from port import arc
for v in (2,3,4):
    z=zipfile.ZipFile(('Coastal-Volcano-v4/build/' if v==4 else '')+f'CoastalVolcanoV{v}.zip')
    m=mod.parse(next(b for n,t,b in arc(z.read(ROOT+NX+'arc/stage/m42d/a07.arc')) if n.endswith('m05a07d') and t==MOD))
    vs=np.frombuffer(m['vb'],'u1').reshape(-1,24)
    pos=vs[:,:12].copy().view('<f4')
    pick=[]
    for me in m['mesh_list']:
        if m['material_names'][me['material']].startswith('XfB_Coastal_') or me['alpha']:continue
        pick.extend(np.frombuffer(m['ib'],'<u2',me['numIndices']+1,me['indexStart']*2).reshape(-1,4)[:,:3].ravel())
    print(v,len(vs),len(pick))
    if v==3:old=vs;oldm=m
    if v==4:print([k for k in m if m[k]!=oldm[k] and k!='vb'] if False else (np.array_equal(vs[:,:20],old[:,:20]),np.array_equal(vs[:,23],old[:,23]),(vs[:,20:23]!=old[:,20:23]).any(1).sum(),oldm['ib']==m['ib']))
    for ix in [np.unique(pick)]:
        sel=(abs(pos[ix,1])<500)&(abs(pos[ix,0])<3750)&(pos[ix,2]<1600)&(pos[ix,2]>-6700)
        c=vs[ix[sel],20:23].astype(float)
        print(len(c),c.mean(0),np.mean(c[:,0]/np.maximum(c[:,1],1)),(c[:,0]>=127).mean())
