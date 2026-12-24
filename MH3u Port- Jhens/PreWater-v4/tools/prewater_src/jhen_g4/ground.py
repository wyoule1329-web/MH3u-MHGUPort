"""Joint 4 contact, fitted to the crown of the em025/085 mesh."""
from bones import *
from catalog import sections
from surface import surface,triangles
from ref import sbc
from serialize import pack
from actor import save
import struct
# SBC writer excerpt from MHGU Definitive Edition tools/walk4u2gu.py
CELL=300
BVH_HASH=0x77b17b24
def normal(a, b, c):
    x = np.cross(b.astype(float) - a, c.astype(float) - a)
    return x / np.linalg.norm(x)

def bvh_one(bbox):
    """BVHC with one node: leaf slot 0 = part 0 (mask byte 0x10 x 4, idx 0), the part box in all 4 SoA slots"""
    mn = struct.unpack_from('<3f', bbox, 0); mx = struct.unpack_from('<3f', bbox, 16)
    node = b'\x10' * 4 + struct.pack('<4HI', 0, 0, 0, 0, 0) + struct.pack('<24f', *[c for c in mn + mx for _ in range(4)])
    return dict(raw=b'BVHC' + struct.pack('<3I', BVH_HASH, 1, 0) + bbox + struct.pack('<I12x', 1) + node, nodes=1)


def edge_bytes(V, T, N, G):
    """edge flags per triangle (4 bytes), rule in the module docstring"""
    ed = {}
    for t, tri in enumerate(T):
        for k in range(3):
            ed.setdefault(frozenset((tri[k], tri[(k + 1) % 3])), []).append(t)
    out = []
    for t, tri in enumerate(T):
        f = [0, 0, 0, 0]
        for k in range(3):
            a, b = tri[k], tri[(k + 1) % 3]
            nb = [x for x in ed[frozenset((a, b))] if x != t]
            if len(nb) != 1 or G[nb[0]] != G[t] or np.dot(N[t], N[nb[0]]) < -0.999:
                continue
            far = next(x for x in T[nb[0]] if x != a and x != b)
            dz = float(np.dot(V[far].astype(float) - V[a], N[t]))
            f[k] = 4 if dz >= 5 else 1 if abs(dz) < 0.01 else 2
        out.append(bytes(f))
    return out


def build(V, T, G, groups, N=None, flags=None, polys=None):
    """one-part GU SBC bytes from float32 vertices (n, 3), triangles (local vertex triples), per-triangle group, group
    records (32 B each); normals / edge bytes / polygons computed unless given (selftest passes GU's own)"""
    V = np.asarray(V, '<f4')
    if N is None:
        N = np.array([normal(*V[list(t)]) for t in T])
    if flags is None:
        flags = edge_bytes(V, T, N, G)
    if polys is None:
        polys = b''.join(struct.pack('<HH4BH', t, 0xFFFF, 255, 255, 255, 255, G[t]) for t in range(len(T)))
    tris = b''.join(struct.pack('<3f3HHI', *np.float32(N[t]).tolist(), *T[t], G[t], 0) + flags[t] + bytes(4)
                    for t in range(len(T)))
    verts = b''.join(struct.pack('<4f', *v.tolist(), 0.0) for v in V)
    mn, mx = V.min(0), V.max(0)
    flat = mn == mx                                 # a flat axis is widened by 1 (em087 g00 / g02)
    mn, mx = np.where(flat, mn - np.float32(1), mn), np.where(flat, mx + np.float32(1), mx)
    bbox = struct.pack('<8f', *mn.tolist(), 0.0, *mx.tolist(), 0.0)
    nA = len(polys) // 10
    s = dict(ver='gu', nG=len(groups) // 32, nA=nA, nB=len(T), nC=len(V), bbox=bbox, tris=tris, verts=verts,
             groups=groups, polys=polys, bvh=bvh_one(bbox),
             parts=[dict(bbox=bbox, pairs=(0, nA, 0, len(T), 0, len(V)), id=0)])
    s['aabb'] = sbc.build_aabbs(s)
    s['grids'] = [sbc.build_grid(s, 0, *sbc.grid_dims(bbox, CELL))]
    return sbc.write_gu(s)

def crown(skin):
 m=tm.parse(skin)
 t,_=triangles(m)
 M=world(m)[m['remap'][4]]
 # Keep the traversable ridge and cheeks. End before the fork at the tusks.
 V=[];T=[]
 for row,z in enumerate([1870,1990,2100,2210,2340,2460,2600,2740,2830,2900,2980,3060,3180,3300,3420,3540,3680,3800]):
  span=550 if z<2370 else 500 if z<2890 else 230 if z<3800 else 200
  for column,x in enumerate(np.linspace(-span,span,11)):
   _,h,_=surface(t,x,z)
   k=len(V)
   V.append([x,h-3,z])
   if column and row:T.extend([(k-12,k-1,k),(k-12,k,k-11)])
 V=np.array(V)
 assert (np.cross((V[[b for a,b,c in T]]-V[[a for a,b,c in T]]),(V[[c for a,b,c in T]]-V[[a for a,b,c in T]]))[:,1]>0).all()
 local=((V-M[:3,3])@np.linalg.inv(M[:3,:3]).T).astype('<f')
 return local,T

def build_floor(skin,hallowed):
 V,T=crown(skin)
 raw=V[np.array(T)].tobytes()
 path='mhgu_de/dahren_mohran.bin'
 old=v(path);walk=dict(sections(old))['WALK']
 result=bytearray(walk[:220])
 assert up('<I',walk)==(27,)
 for i in range(27):
  ix,n,o=up('<HHI',walk,4+i*8);assert i==ix
  d=raw if i in [1,2] else walk[o:o+n*36]
  struct.pack_into('<HHI',result,4+i*8,i,len(d)//36,len(result))
  result.extend(d)
 if hallowed:
  from actor import ROOT
  old=(ROOT/path).read_bytes()
  assert list(sections(old))[:-1]==list(sections(v(path)))
 save(path,pack(old,[('WALK',bytes(result))]))
 out={}
 for i in [214,215]:
  src=sbc.parse(dah[i][2])
  out[i]=build(V,T,[0]*len(T),src['groups'])
  assert sbc.parse(out[i])['nB']==len(T)
 return out
