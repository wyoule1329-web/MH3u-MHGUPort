"""Restore the MH3U climb face in Area 7 with the working GU Tundra camp setup."""
from struct import iter_unpack,pack
import numpy as np
import sbc

def wall7(data,camp):
    s=sbc.parse(data)
    assert sbc.write_gu(s)==data and len(s['parts'])==1
    assert (s['nB'],s['nG'])==(1146,11)
    groups=np.frombuffer(s['groups'],'<u4').reshape(-1,8).copy()
    donor=np.frombuffer(sbc.parse(camp)['groups'],'<u4').reshape(-1,8)
    assert tuple(donor[4,:3])==(0x2000001,30,0x408)
    assert tuple(donor[8,:3])==(0x20004f1,0,0x10001)
    assert tuple(donor[1,:3])==(0x201007f,0,8)
    assert np.all(groups==groups[0])
    groups[7]=donor[4]     # wall contact
    groups[1]=donor[1]     # lateral stops, not additional climb faces
    groups=np.vstack((groups,donor[8]))
    vertices=np.frombuffer(s['verts'],'<f4').reshape(-1,4).tolist()
    old=list(iter_unpack('<3f4HI4sI',s['tris']))
    polys=list(iter_unpack('<HH4sH',s['polys']))
    assert {i for i,r in enumerate(old) if r[6]==7}==set(range(132,138))
    assert old[134][3:5]==(785,786)
    L,R=785,786
    A,B=788,787
    assert all(np.allclose(np.array(vertices[t])[::2],np.array(vertices[b])[::2],atol=.01) for t,b in [(L,A),(R,B)])
    def at(i,y):
        x,_,z,w=vertices[i]
        vertices.append([x,float(y),z,w])
        return len(vertices)-1
    left,right=at(L,700),at(R,700)
    # Replace only the two short blocking quads across the landing with
    # shoulder pieces, joining the top edge to both old outer endpoints.
    loL,loR=at(L,447),at(R,447)
    hiL,hiR=at(L,537),at(R,537)
    triangles=[];faces=[];index={65535:65535}
    remove=set(range(132,138))|{352,353,360,361}
    for i,row in enumerate(old):
        if i in remove:continue
        index[i]=len(triangles)
        triangles.append(row)
    for a,b,order,g in polys:
        if a in remove:
            assert b==65535 or b in remove
            continue
        faces.append((index[a],index[b],order,g))
    def tri(a,b,c,g,flag):
        p,q,r=np.asarray([vertices[k][:3] for k in (a,b,c)])
        n=np.cross(q-p,r-p)
        assert np.linalg.norm(n)>10
        n/=np.linalg.norm(n)
        assert np.dot(n,old[134][:3])*(1 if g==7 else -1)>.4
        faces.append((len(triangles),65535,b'\xff'*4,g))
        triangles.append((*n,a,b,c,g,0,bytes(flag),0))
    # Two uninterrupted triangles like camp. The top strip faces the deck.
    tri(A,L,R,7,(0,0,2,0))
    tri(A,R,B,7,(2,0,0,0))
    tri(left,L,R,11,(4,0,1,0))
    tri(left,R,right,11,(1,4,0,0))
    for a,b,c,d in [(hiR,loR,2,3),(13,12,loL,hiL)]:
        tri(a,b,c,0,(4,0,2,0))
        tri(a,c,d,0,(2,2,0,0))
    s.update(nA=len(faces),nB=len(triangles),nC=len(vertices),nG=len(groups),
             verts=np.asarray(vertices,'<f4').tobytes(),groups=groups.tobytes(),
             tris=b''.join(pack('<3f4HI4sI',*r)for r in triangles),
             polys=b''.join(pack('<HH4sH',*r)for r in faces))
    s['parts'][0]['pairs']=(0,s['nA'],0,s['nB'],0,s['nC'])
    bounds=np.frombuffer(s['bbox'],'<f4').reshape(2,4)
    assert (np.asarray(vertices)>=bounds[0]).all() and (np.asarray(vertices)<=bounds[1]).all()
    s['aabb']=sbc.build_aabbs(s)
    grid=s['grids'][0]
    s['grids']=[sbc.build_grid(s,0,grid['nx'],grid['nz'])]
    out=sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(out))==out
    return out
