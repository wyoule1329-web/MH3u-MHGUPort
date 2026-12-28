"""Read world-space positions for the skinned Gigginox venom bulb."""
from review import tm,world
from motion import clips
from paths4 import *
import numpy as np

def anchors(m,motion,slot):
    h=clips(motion,'<')[slot]
    f,loop=up('<2I',motion,h+8)
    assert (f,loop)==(275,192)
    assert list(m['remap'][154:158])==[46,47,48,49]
    pose=world(m,motion,slot,np.arange(f))
    assert np.allclose(pose[:,0,:3,:3],np.eye(3))
    assert np.allclose(pose[:,46:50,:3,:3],np.eye(3))
    return pose[:,46:50,:3,3], pose[:,0,:3,3], pose

def vertices(m,pose):
    x=m['mesh_list'][6]
    assert x['stride']==28
    v=np.frombuffer(m['vb'],'u1',x['numVertices']*28,x['vertexStart']*28+x['streamOff']).reshape(-1,28)
    v=v[v[:,16]==46]
    assert len(v)>20 and np.all(v[:,16:20]==np.arange(46,50))
    w=np.column_stack([v[:,6:8].copy().view('<i2')/32767,v[:,24:28].copy().view('<f2')])
    w=np.column_stack([w,1-w.sum(1)])
    vb=np.column_stack([v[:,:6].copy().view('<i2')/32767,np.ones(len(v))])
    bind=np.array(m['invbind'][46:50]).reshape(4,4,4).transpose(0,2,1)
    skin=pose[:,46:50]@bind
    return np.einsum('tmij,nj,nm->tni',skin,vb,w,optimize=True)[:,:,:3]
