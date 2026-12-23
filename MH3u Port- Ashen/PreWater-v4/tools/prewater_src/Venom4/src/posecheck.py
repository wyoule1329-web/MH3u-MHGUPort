"""Exercise the skinned tail in LMT reference poses, not full playback."""
from ship import *
from scipy.spatial.transform import Rotation
from mod4u2gu import strip_triangles

def read_actor(path):
    with zipfile.ZipFile(path) as z:
        rows=list(arc(z.read(ROOT+NX+'arc/enemy/em085_13.arc')))
    m=mod.parse(next(b for n,t,b in rows if t==MOD and n.startswith('enemy/')))
    vb=np.frombuffer(m['vb'],'u1',m['vertices']*28).reshape(-1,28)
    pos=vb[:,:6].copy().view('<i2').astype(float)/32767*m['invbind'][0][0]+m['aabb'][:3]
    tags=np.array([k['index'] for k in m['bone_list']])[vb[:,16:20]]
    w=np.c_[vb[:,6:8].copy().view('<i2')/32767,vb[:,24:].copy().view('<f2').astype(float)]
    w=np.c_[w,1-w.sum(1)]
    return rows,m,pos,tags,w

def data():
    a,m,p,g,w=read_actor(PACK)
    old,b,q,h,v=read_actor('VenomHuntsV2.zip')
    assert np.array_equal(p,q) and np.array_equal(w,v) and m['ib']==b['ib']
    assert m['local']==b['local'] and m['invbind']==b['invbind']
    assert [(n,t,d)for n,t,d in a if t!=MOD]==[(n,t,d)for n,t,d in old if t!=MOD]
    changed=(h!=g)&(w>0.001)
    assert changed.any() and np.all((h[changed]==1)&(g[changed]==13))
    print(changed.any(1).sum(),'vertices regain MH3U hip influence, including shadow geometry.')
    raw,info,*_=bone.sk(45)
    tags=[z['index']for z in m['bone_list']]
    for tag in [13,140,141,142,143]:
        i=tags.index(tag)
        j=list(info[:,0]).index(tag)
        assert tags[m['bone_list'][i]['parent']]==info[info[j,1],0]
        assert np.allclose(m['local'][i],struct.unpack_from('>16f',raw,128+24*len(info)+64*j),atol=.001)
    tri=np.concatenate([strip_triangles(m['ib'],x['indexStart'],x['numIndices']) for x in m['mesh_list'] if x['group']==0])
    edges=np.unique(np.sort(np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0)
    # Hip-to-tail strip, excluding leg vertices and very short edges.
    ok=((np.isin(g,[1,13,140,141,142,143])|(w<.001)).all(1))&(p[:,2]<-60)&(p[:,2]>-195)
    def length(p,e):return np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    edges=edges[(ok[edges].all(1))&(length(p,edges)>2)]
    assert len(edges)>50
    base=length(p,edges)
    distort=[];frames=[]
    for n,t,d in a:
        if not d.startswith(b'LMT\0'):continue
        assert f.h(d,4)==67
        for i in range(f.h(d,6)):
            o=f.u(d,8+4*i)
            if not o:continue
            tr,c=struct.unpack_from('<II',d,o)
            ref={d[k+3]:struct.unpack_from('<4f',d,k+16)for k in range(tr,tr+36*c,36) if d[k+1]==0}
            if not all(tag in ref for tag in [1,13,140,141,142,143]):continue
            rotations=np.tile(np.eye(3),(256,1,1));shift=np.zeros((256,3))
            for j,node in enumerate(m['bone_list']):
                parent=node['parent']
                if parent==255:continue
                tag=node['index'];par=tags[parent]
                bind=np.array(m['aabb'][:3])-m['invbind'][j][12:15]
                q=ref.get(tag,[0.,0.,0.,1.])
                rotations[tag]=rotations[par]@Rotation.from_quat(q).as_matrix()
                shift[tag]=shift[par]+(rotations[par]-rotations[tag])@bind
            def pose(binds):
                res=((np.einsum('vkij,vj->vki',rotations[binds],p)+shift[binds])*w[:,:,None]).sum(1)
                assert np.isfinite(res).all()
                return res
            pair=[pose(h),pose(g)]
            distort.append([np.abs(length(z,edges)/base-1).mean()for z in pair])
            frames.append((n,i,pair))
    before,after=np.array(distort).T
    print(len(distort),'LMT reference poses,',len(edges),'hip/tail edges. Mean absolute edge strain V2 %.2f%%, V3 %.2f%%.'%(100*before.mean(),100*after.mean()))
    assert len(distort)>50 and after.mean()<before.mean() and np.isfinite(after).all()
    return a,m,p,frames
if __name__=='__main__':data()
