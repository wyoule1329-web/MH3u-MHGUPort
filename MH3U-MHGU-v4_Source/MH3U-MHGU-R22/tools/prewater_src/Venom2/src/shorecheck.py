"""Check physical layers and animation keys directly from the packaged V6 resources."""
from shore import *

def xyz(b):
    s=sbc.parse(b)
    attr=np.frombuffer(s['groups'],'<u4').reshape(-1,8)
    i=np.frombuffer(s['tris'],'<u2').reshape(-1,16)[:,6:10]
    vs=np.frombuffer(s['verts'],'<f4').reshape(-1,4)[:,:3]
    return vs[i[:,:3]].astype(float),i[:,3],attr

def distance(points,p,height):
    seg=points[:,[0,1,2]];tail=points[:,[1,2,0]]
    u=(seg[:,:,1]>height)!=(tail[:,:,1]>height)
    k=seg[u];v=tail[u]-k
    coords=(k+v*((height-k[:,1])/v[:,1])[:,None])[:,::2].reshape(-1,2,2)-p[::2]
    b=coords[:,0];e=coords[:,1]-b
    dist=np.linalg.norm(b+e*np.clip(-(b*e).sum(1)/np.maximum(.00001,(e*e).sum(1)),0,1)[:,None],axis=1)
    return min(dist,default=9999)

def ledges(rows,start,p,r,h):
    # The original exit lies at the second climb. Check both steps all
    # the way to the upper platform, including the floor above the lip.
    get=lambda tag:next(b for n,t,b in rows if n.endswith(tag))
    g,gi,gg=xyz(get('03d-a-g00'))
    w,wi,wg=xyz(get('03d-a-w00'))
    t=g[(gg[gi,0]&255)!=0x7b]
    climb=w[wg[wi,2]==0x400]
    rail=w[wg[wi,2]==0x10001]
    wall=w[(wg[wi,2]==1)&(wg[wi,0]&255!=0x3f)]
    assert len(climb)==26 and len(rail)==26 and len(wall)>0
    assert (wg[3]==groups(8,3,'w')[7]).all()
    assert (wg[6]==groups(8,3,'w')[6]).all()
    assert np.array_equal(climb[:,:,[0,2]],rail[:,:,[0,2]])
    lower={tuple(x[::2]):x[1] for x in sorted(rail.reshape(-1,3),key=lambda q:-q[1])}
    upper={tuple(x[::2]):x[1] for x in sorted(climb.reshape(-1,3),key=lambda q:q[1])}
    assert lower==upper and np.allclose(np.ptp(rail[:,:,1],axis=1),200,atol=50)
    for x,y,z in rail.reshape(-1,3):
        assert min(abs(y-upper[x,z]),abs(y-upper[x,z]-200))<.001
    assert set(gg[[6,7],0])=={0x2000004}
    native,=[(v,rad,ht) for a,b,_,_,v,rad,ht,*_ in routes(ELF.read_bytes()) if (a,b)==(3,4)]
    assert tuple(p)==native[0] and (r,h)==native[1:]
    axis=p-start;axis[1]=0.
    gap=np.linalg.norm(axis)-r
    axis/=np.linalg.norm(axis)
    side=np.array([-axis[2],0.,axis[0]])
    results=[]
    for off in (-30,10,50,90,130):
        closest=9999;last=start[1];steps=[];entered=None
        for dist in np.arange(0,gap+130,5):
            point=start+axis*dist+side*off
            heights=vertical(t,point[0],point[2])
            assert len(heights)
            point[1]=max(heights)
            delta=point[1]-last
            if abs(delta)>55:
                assert 130<delta<425 and distance(climb,point,last+delta*.5)<8
                assert distance(rail,point,point[1]+75)<12
                steps.append(round(dist))
            closest=min(closest,distance(wall,point,point[1]+80))
            last=point[1]
            if np.linalg.norm((point-p)[::2])<r and 0<point[1]-p[1]<h:
                if entered is None:entered=dist
                assert len(steps)>0
        assert len(steps)==2 and entered is not None and abs(entered-steps[1])<45,(off,steps,entered)
        assert 0<point[1]-p[1]<h and np.linalg.norm((point-p)[::2])<r-95
        results.append(int(closest))
    print('Area 3 to 5 uses the MH3U position, radius and height. Two climb faces and upper landing sampled per lane. Clearances',results)
    return (3,5,round(gap),*results)

def validate(file):
    z=zipfile.ZipFile(file)
    get=lambda k:z.read(ROOT+k)
    d={n:b for n,t,b in arc(get(COM))}
    g,gi,gg=xyz(next(v for n,v in d.items() if n.endswith('06d-a-g00')))
    assert (gg[0]==groups(8,0,'g')[1]).all()
    assert (gg[7]==groups(5,3,'g')[8]).all() and (gg[8]==groups(8,0,'g')[6]).all()
    wet=g[gg[gi,2]==2];sheet=g[gg[gi,2]==4]
    solid=g[(gg[gi,2]==1)&(gg[gi,0]&255==0)]
    assert len(wet)==118 and len(sheet)==94 and np.all(sheet[:,:,1]==0)
    deep=0;overlap=0;points=0
    for tri in wet:
        for p in [tri.mean(0),*((tri*3+tri.mean(0))/4)]:
            if p[1]>-1:continue
            points+=1
            y=vertical(sheet,p[0],p[2])
            if len(y) and y[0]==0:deep+=1
            f=vertical(solid,p[0],p[2])
            if any(f>p[1]+2):overlap+=1
    print('Wet floor samples',points,'under water',deep,'solid obstructions',overlap)
    assert deep>=points*.98 and overlap==0
    def floor_test(p):
        x,y,z=p
        if not len(vertical(sheet,x,z)):return 0
        v=vertical(wet,x,z)
        if not len(v):return 0
        assert min(abs(v-y))<.03,(p,v)
        return 1
    pts=sum(floor_test(p[:3]) for p in lanes.records(d['stage/_point_pos/map05/m05a06']))
    nodes=waypoint.parse(d['stage/_way_point/map05/m05a06'])['nodes']
    wp=sum(floor_test(n['pos']) for n in nodes)
    pat=0
    for name,b in d.items():
        if not name.startswith('enemy/area_patrol/cv42_'):continue
        for o in vh.stage5(b):
            if o['mAreaNo']==6:
                for entry in vh.arr(o,'mAreaDataArray'):
                    pat+=floor_test(struct.unpack('<3f',entry['mPointPos'].to_bytes(12,'little')))
    assert floor_test(struct.unpack_from('<3f',next(arc(get(HUNT)))[2],20))==1
    print('Grounded wet positions. Anchors',pts,'waypoints',wp,'patrol entries',pat,'Pink Rathian spawn 1')
    rows=list(arc(get(ROOM)))
    getmat=lambda t:next(b for n,k,b in rows if n.endswith('m05a06d') and k==t)
    obj=mod.parse(getmat(MOD));lib=getmat(MRL)
    mo=struct.unpack_from('<I',lib,24)[0];intervals=[]
    for name,(frames,end,glint,alpha) in water_rows().items():
        i=obj['material_names'].index(name)
        e=struct.unpack_from('<15I',lib,mo+60*i)
        assert e[12]==92 and e[14]%16==0 and e[14]>=mo+60*len(obj['material_names'])
        an=lib[e[14]:e[14]+92]
        assert len(an)==92 and struct.unpack_from('<3I',an)==(1,8,frames)
        assert struct.unpack_from('<I4f',an,68)==(end,0.,1.,1.,1.)
        assert e[3]==(0xd3b1d18e if glint else 0x23baf188)
        mesh,=[m for m in obj['mesh_list'] if m['material']==i]
        v=np.frombuffer(obj['vb'],'u1',mesh['numVertices']*24,mesh['streamOff']+mesh['vertexStart']*24).reshape(-1,24)
        assert np.array_equal(v[:,-1],alpha)
        intervals.append(e[14])
    assert min(np.diff(sorted(intervals)))>=92
    print('Five water animation tracks, opacity and scroll directions passed.')
if __name__=='__main__':validate(sys.argv[1])
