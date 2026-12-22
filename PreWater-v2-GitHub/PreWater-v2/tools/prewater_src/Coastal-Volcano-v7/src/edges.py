"""Test the boundary vertices from Cafe against the final packaged mesh."""
from fields import *
from tower import MOD
import mod,terrain,scene
def audit(path):
    total=0
    with zipfile.ZipFile(path) as archive:
        for a in range(COUNT):
            rows=list(scene.cafe_meshes(a,True))
            cooked,traces=terrain.layers(a)
            key=f'stage/m05d/m05a{a:02}d/m05a{a:02}d'
            d=archive.read(ROOT+NX+f'arc/stage/m42d/a{a:02}.arc')
            obj=mod.parse(next(b for n,t,b in port.arc(d) if n==key and t==MOD))
            v=np.frombuffer(obj['vb'],'u1').reshape(-1,24)
            pos=v[:,:12].copy().view('<f4');uv=v[:,16:20].copy().view('<f2')
            assert np.isfinite(pos).all() and np.isfinite(uv).all()
            k=[row.tobytes() for row in pos]
            solid=set();blend=set()
            for m in obj['mesh_list']:
                side=blend if m['alpha'] else solid
                ix=np.frombuffer(obj['ib'],'<u2',m['numIndices']+1,m['indexStart']*2).reshape(-1,4)[:,:3]
                for i,j,l in ix.tolist():
                    for u,w in ((i,j),(j,l),(l,i)):side.add(tuple(sorted((k[u],k[w]))))
            expected={tuple(sorted((u.tobytes(),v.tobytes()))) for _,__,u,v in traces if not np.array_equal(u,v)}
            found=solid&blend&expected
            print('Shared edges',DISPLAY[a],len(expected),len(found),'solid missing',len(expected-solid),'blend missing',len(expected-blend))
            assert found==expected
            total+=len(found)
    print(total,'shared edges verified in the converted rooms')
if __name__=='__main__':
    import sys
    audit(sys.argv[1])
