def rails(s):
    """Keep both Cafe climb faces. Replace the sloped span over the first
    shelf and short helpers with GU's paired 200-unit vertical edge strips."""
    assert len(s['parts'])==1
    vertices=list(struct.iter_unpack('<4f',s['verts']))
    tri=list(struct.iter_unpack('<3f4HI4sI',s['tris']))
    polys=list(struct.iter_unpack('<HH4sH',s['polys']))
    keep={65535:65535}
    result=[];faces=[];ridge={}
    for i,row in enumerate(tri):
        if row[6] in (6,7):continue
        keep[i]=len(result)
        result.append(row)
        if row[6]==3:
            for k in row[3:6]:
                x,y,z,p=vertices[k]
                ridge.setdefault((x,z),set()).add(y)
    assert len(ridge)==15 and all(len(v)==2 for v in ridge.values())
    for i,j,order,k in polys:
        if k not in (6,7):faces.append((keep[i],keep[j],order,k))
    extra={}
    for row in tri:
        if row[6]!=3:continue
        v=[]
        for k in row[3:6]:
            x,y,z,p=vertices[k]
            top=max(ridge[x,z])
            q=(x,top+(200. if y==top else 0.),z,p)
            if q not in extra:
                extra[q]=len(vertices);vertices.append(q)
            v.append(extra[q])
        faces.append((len(result),65535,b'\xff'*4,6))
        result.append((*row[:3],*v,6,*row[7:]))
    s['tris']=b''.join(struct.pack('<3f4HI4sI',*r) for r in result)
    s['polys']=b''.join(struct.pack('<HH4sH',*r) for r in faces)
    s['verts']=b''.join(struct.pack('<4f',*r) for r in vertices)
    s['nA'],s['nB'],s['nC']=len(faces),len(result),len(vertices)
    s['parts'][0]['pairs']=(0,s['nA'],0,s['nB'],0,s['nC'])
    bounds=np.frombuffer(s['bbox'],'<f4').reshape(2,4)
    assert np.all(np.asarray(vertices)>=bounds[0]) and np.all(np.asarray(vertices)<=bounds[1])
    grid=s['grids'][0]
    s['aabb']=sbc.build_aabbs(s)
    s['grids']=[sbc.build_grid(s,0,grid['nx'],grid['nz'])]
