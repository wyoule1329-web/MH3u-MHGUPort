"""Terrain-specific edits to the converted static GU stage meshes and materials."""
from collections import defaultdict,Counter
import struct,zlib
import numpy as np
import mod,tex
from struct import unpack_from as u,pack_into
from scipy.ndimage import distance_transform_edt

# A blend map incident to a matching solid edge must reach full coverage
# at that edge. The artist's local vertex opacity remains the falloff.
# Mesh, reference texture, clearance at a horizontal face in scene units.
FIELDS={
 0:{50:('b05',1.0),52:('b05',1.0)},
 2:{44:('jimen1',1.18),50:('jimen4',1.65),53:('kouri',.85),64:('jimen1',1.0)},
 3:{9:('jimen4',.94),12:('yuki1',1.36),31:('jimen',1.16),44:('kouri4',1.6)},
 8:{40:('yuki4',.98),44:('kiri1',1.55),46:('yuki3',.62)}}
MOD=0x58a15856
MRL=0x2749c8a8
TEX=0x241f5deb
def faces(strip):
    f=np.lib.stride_tricks.sliding_window_view(strip,3).copy()
    f[1::2,:2]=f[1::2,1::-1]
    return f[(f.max(1)!=65535)&np.all(f!=np.roll(f,1,axis=1),axis=1)]
def unpacked(v):
    a=v[:,12:16].copy().view('<u4').astype(np.int64)
    return ((a>>[0,10,20])&1023)/511.5-1
def readmodel(data,library):
    model=mod.parse(data)
    assert model['bones']==0 and model['version']==212
    tag,ver,mm,nt,pkg,to,mo=u('<4s6I',library)
    assert tag==b'MRL\0' and ver==34
    off={u('<I',library,mo+60*j+4)[0]:mo+60*j for j in range(mm)}
    for j,h in enumerate(model['mesh_list']):
        name=model['material_names'][h['material']]
        entry=off[0xffffffff^zlib.crc32(name.encode())]
        w=u('<15I',library,entry)
        assert h['streamOff']==h['indexValueOffset']==0 and h['minV']==h['vertexStart'] and h['stride']==24
        b=h['numVertices']
        v=np.frombuffer(model['vb'],np.uint8,b*24,h['minV']*24).reshape(-1,24).copy()
        ids=np.frombuffer(model['ib'],'<u2',h['numIndices'],h['indexStart']*2).astype(int)
        ids[ids!=65535]-=h['minV']
        ti=next((u('<I',library,p+4)[0] for p in range(w[13],w[13]+12*(w[6]&4095),12)if library[p]&15==3),0)
        tx=bytes(library[to+(ti-1)*76+12:to+ti*76]).split(b'\0')[0].decode('ascii').split('-t-')[-1].split('_BM')[0] if ti else ''
        h.update(v=v,mat=w,entry=entry,tex=tx,ids=ids,tri=faces(ids),pos=v[:,:12].view('<f4'),uv=v[:,16:20].view('<f2'))
        assert np.all((ids==65535)|((ids>=0)&(ids<b)))
    return model
def align(meshes,spec):
    # Identify matching opaque edges by both endpoints in XYZ, including
    # UV/chart splits. Avoid a hard change of normals and vertex lighting
    # as the fully covered end of the blend meets its own base texture.
    solids=defaultdict(list)
    active={tx for tx,_ in spec.values()}
    def edges(h):
        xyz=list(map(tuple,h['pos']))
        for a,b,c in h['tri'].tolist():
            for x,y in ((a,b),(b,c),(c,a)):
                if xyz[x]>xyz[y]:x,y=y,x
                if xyz[x]!=xyz[y]:yield (h['tex'],xyz[x],xyz[y]),(x,y)
    for j,h in enumerate(meshes):
        if h['tex'] in active and h['mat'][7]>>24==0x8c:
            for key,pair in edges(h):solids[key].append((j,pair))
    joins={}
    for j in spec:
        h=meshes[j]
        orig=list(edges(h));cnt=Counter(key for key,_ in orig)
        best={};count=0
        for k,(a,b) in orig:
            if cnt[k]>1 or min(h['v'][[a,b],23])<250:continue
            for m,(x,y) in solids.get(k,()):
                dst=meshes[m]
                delta=dst['uv'][[x,y]].astype(float)-h['uv'][[a,b]]
                delta-=np.rint(delta)
                if abs(delta).max()>.09:continue # deliberately different charts
                count+=1
                for l,r,d in [(a,x,delta[0]),(b,y,delta[1])]:
                    if l not in best or np.linalg.norm(d)<best[l][0]:
                        best[l]=(np.linalg.norm(d),d,dst['v'][r])
        for l,(_,delta,v) in best.items():
            h['uv'][l]=h['uv'][l].astype(float)+delta
            h['v'][l,12:16]=v[12:16]
            h['v'][l,20:23]=v[20:23]
        joins[j]=count
    return joins
def layers(i,meshes,library):
    spec=FIELDS[i]
    touched=set();counts={}
    pairs=align(meshes,spec)
    for j,(tx,amount) in spec.items():
        h=meshes[j];w=h['mat']
        assert h['tex']==tx and w[2]==800 and w[3]==0x23baf188 and w[7]>>24==0x8f
        cb=w[13]+352
        if cb not in touched:
            tint=np.frombuffer(library,'<f4',4,cb)
            if np.isclose(tint[3],.52):
                tint[:]=[.8,.8,.8,1.]
            else:assert tint[3]==1
            touched.add(cb)
        # Leave vertical scenery, remote hillsides and all solid meshes alone.
        # Coplanar decals can disappear in alternate triangles in the depth
        # buffer. Raise the surface vertically, retaining all X/Z coordinates.
        p=h['pos'];n=unpacked(h['v'])
        distance=np.linalg.norm(p[:,::2],axis=1)
        f=np.clip((n[:,1]-.30)/.45,0,1)*np.clip((10500-distance)/2100,0,1)*np.clip((1200-abs(p[:,1]))/480,0,1)
        p[:,1]+=f*amount
        counts[j]=int((f>0).sum())
    print('Terrain',i,'lifted vertices',counts,'matching edges',pairs)
def mask_polygon(alpha):
    import shapely as sh
    import contourpy
    # Clip in texture space. No dependence on a particular driver's alpha
    # test for the large unused corners of the rectangular bone sheet.
    a=np.pad(alpha,1)
    x=(np.arange(a.shape[1])-.5)/alpha.shape[1]
    y=(np.arange(a.shape[0])-.5)/alpha.shape[0]
    gen=contourpy.contour_generator(x=x,y=y,z=a,fill_type='OuterOffset')
    shapes,offsets=gen.filled(127.5,256.)
    geom=[]
    for pts,offset in zip(shapes,offsets):
        rings=[pts[b:e]for b,e in zip(offset,offset[1:])]
        geom.append(sh.Polygon(rings[0],rings[1:]))
    mask=sh.union_all(geom).intersection(sh.box(0,0,1,1))
    # Leave the smallest holes to the texture alpha. Bound the contour
    # complexity so even the entire room stays under 65535 index entries.
    reduced=mask.simplify(2./alpha.shape[1],preserve_topology=True)
    return sh.union_all([sh.Polygon(q.exterior,[r for r in q.interiors
           if sh.Polygon(r).area>50/65536])for q in sh.get_parts(reduced)
           if q.area>33/65536])
def bones(model,library,data):
    import shapely as sh
    h=model['mesh_list'][41]
    assert h['tex']=='hone'
    pic=tex.decode_gu(tex.parse(data));alpha=pic[:,:,3]
    assert alpha.shape==(256,256)
    mask=mask_polygon(alpha)
    assert .36<mask.area<.43
    n=unpacked(h['v']);col=h['v'][:,20:24]
    verts=[];seen={};new=[];uv=h['uv'].astype(float)
    for indices in h['tri']:
        a=uv[indices]
        part=sh.intersection(mask,sh.Polygon(a))
        if part.is_empty:continue
        # Delaunay constrained by the mask and the old terrain triangle.
        polys=sh.get_parts(sh.constrained_delaunay_triangles(part))
        if len(polys)==0:continue
        t=sh.get_coordinates(polys).reshape(-1,4,2)[:,:3].copy()
        mat=np.linalg.inv(np.column_stack((a,np.ones(3))))
        weights=np.concatenate([t,np.ones((*t.shape[:2],1))],2)@mat
        det=np.linalg.det(weights)
        rev=det<0
        weights[rev]=weights[rev,::-1]
        for tri in weights[np.abs(det)>1e-8]:
            pts=tri@h['pos'][indices]
            pts[:,1]+=1.15
            idx=[]
            for v,q in zip(tri,pts):
                key=(*np.round(q,4),*np.round(v@a,5))
                if key not in seen:
                    normal=v@n[indices];normal/=np.linalg.norm(normal)
                    x,y,z=np.rint((normal+1)*511.5).clip(0,1023).astype(int).tolist()
                    rgba=np.rint(v@col[indices]).clip(0,255).astype('u1')
                    seen[key]=len(verts)
                    verts.append(struct.pack('<3fI2e4B',*q,x|(y<<10)|(z<<20)|(3<<30),*(v@a),*rgba))
                idx.append(seen[key])
            if len(set(idx))==3:new.extend([*idx,65535])
    h['v']=np.frombuffer(b''.join(verts),np.uint8).reshape(-1,24)
    h['ids']=np.array(new[:-1],int)
    h['pos']=h['v'][:,:12].view('<f4')
    assert len(h['v'])<35000
    # Standard source-over blending with texture alpha, no depth write.
    w=h['mat'];blend=model['mesh_list'][44]['mat']
    assert w[7]==0x8d886800 and blend[3]==0x23baf188
    pack_into('<2I',library,h['entry']+12,*blend[3:5])
    pack_into('<I',library,h['entry']+28,0x8f980000)
    # Keep the original cutout but extend valid edge colours into transparent
    # texels so lower mips do not pick up the grey UV padding.
    yy,xx=distance_transform_edt(alpha<128,return_distances=False,return_indices=True)
    pic[:,:,:3]=pic[yy,xx,:3]
    print('Bone mask',round(mask.area*100,2),'percent,',len(verts),'vertices',len(new)//4,'faces')
    return tex.encode_gu(pic,'bc3',tex.parse(data)['mips'])
def repack(original,model):
    # Preserve existing mesh order, names, groups, bounds and index strips.
    b=bytearray(original[:model['offsets']['vb']])
    vb=[];ib=[];nv=ni=0
    for j,h in enumerate(model['mesh_list']):
        v=h['v'];ids=h['ids'].copy();ids[ids!=65535]+=nv
        assert 0<len(v) and nv+len(v)<65535
        at=model['offsets']['meshes']+48*j
        pack_into('<H',b,at+2,len(v))
        pack_into('<I',b,at+12,nv)
        pack_into('<II',b,at+24,ni,len(ids))
        pack_into('<HH',b,at+40,nv,nv+len(v)-1)
        vb.append(v.tobytes());ib.append(ids.astype('<u2').tobytes()+b'\xff\xff')
        nv+=len(v);ni+=len(ids)+1
        # The small lift can exceed the previous tight bounds. Enlarge
        # only meshes actually moved. Keep the oriented box axes intact.
        if h['v'].tobytes()!=model['vb'][h['minV']*24:(h['maxV']+1)*24]:
            off=model['envelopes_off']+144*j
            bounds=np.frombuffer(b,'<f4',36,off)
            bounds[7]+=2
            bounds[13]+=2
            bounds[32:35]+=2
    assert ni<65535
    pack_into('<III',b,12,nv,ni,sum(len(faces(h['ids'])) for h in model['mesh_list']))
    pack_into('<I',b,24,24*nv)
    pack_into('<II',b,56,len(b)+nv*24,len(b)+nv*24+ni*2)
    return bytes(b)+b''.join(vb)+b''.join(ib)+original[model['dataEnd']:]
def surface(i,rows):
    def item(kind,name=''):
        k,=[j for j,(n,t,d) in enumerate(rows) if t==kind and n.endswith(name)]
        return k,rows[k][2]
    a,model=item(MOD);b,lib=item(MRL);library=bytearray(lib)
    m=readmodel(model,library)
    assert repack(model,m)==model
    layers(i,m['mesh_list'],library)
    edits={}
    if i==8:
        q,d=item(TEX,'hone_BM')
        edits[q]=bones(m,library,d)
    edits[a]=repack(model,m)
    edits[b]=bytes(library)
    return edits
