"""Rebuild the eleven daytime rooms with the original game geometry."""
from fields import *
from tower import *
from port import arc
import terrain,scene,climate,mod,gusdl,sdl,sys
import lava

def fog(a,b):
    f=next(b for n,t,b in stage(a) if n.endswith('-f') and t==gusdl.T_SDL)
    rows=list(sdl.tracks(f))
    i=next(i for i,t,p,n,c,j,k in rows if n=='AppColorFog')
    assert rows[i+1][3]=='mLand'
    offsets={n:j for i,t,p,n,c,j,k in rows[i+2:i+7]}
    rgb=struct.unpack_from('>3f',f,offsets['mColor'])
    den=struct.unpack_from('>f',f,offsets['mDensity'])[0]
    s=gusdl.parse(b)
    fog=next(tr for _,name,_,tr in gusdl.objects(s) if name=='ColorFog')
    outdoors=a in (0,1,2,3,7,8,9,10)
    start,end=(3500,14700) if outdoors else (1850,8500)
    opts={'mColor':(*rgb,0.),'mStart':start,'mEnd':end,'mDensity':min(.20,max(.055,den*.46)),'Draw':1}
    for k,v in opts.items():gusdl.set_values(s,fog[k],[v])
    for _,n,_,tr in gusdl.objects(s):
        # Keep the neutral daylight at the coast. Add a soft warm fill
        # at the tent and on the volcanic slope across the bay.
        if a in (0,3) and n=='AmbientLight':
            gusdl.set_values(s,tr['mColor'],[(.372,.321,.26,0.)])
        if n=='HazeFilter':
            for k in ('Draw','Move'):gusdl.set_values(s,tr[k],[0])
            for k in ('mHazeSpeed','mHazeScale'):
                if k in tr:gusdl.set_values(s,tr[k],[(0.,0.,0.,0.)]*len(tr[k]['times']))
    return gusdl.build(s)

def room(a,read,cache):
    dst=list(arc(read(f'arc/stage/m32d/a{a:02}.arc')))
    rows,traces=terrain.layers(a)
    keys={n:b for n,t,b in stage(a) if t==TEX}
    names=sorted(set(r[2] for r in rows))
    files=[];remap={}
    for i,name in enumerate(names):
        new=remap[name]=f'stage/m42d/tex/a{a:02}_{i:03}_BM'
        f=cache/f'tex{a:02}_{i:03}.tex'
        if name not in keys:
            assert name.endswith('AshSky_BM')
            b=scene.sky()
        elif f.exists():b=f.read_bytes()
        else:
            original=keys[name];pixels=cafe_tex(original)
            b=tex.encode_gu(pixels,'bc1' if original[13]==11 else 'bc3')
            f.write_bytes(b)
        files.append((new,TEX,b))
    if a==4:
        # Keep texture ordinals stable. Move just the two three-piece
        # formations from the permanent geometry to the break schedules.
        import outcrops
        assert sum(bool(outcrops.group(r[1])) for r in rows)==6
        rows=[r for r in rows if not outcrops.group(r[1])]
    rows,bindings=lava.style(a,rows,remap,files)
    mat=source(arc(read('arc/stage/m34d/a01.arc')),MRL)
    template=source(dst,MOD)
    mdl,mats=model(rows,template)
    assert len(set(x[0] for x in mats))==len(mats)
    main={MOD:mdl,MRL:lava.rebind(library(mat,mats,{}),mats,bindings)}
    p=np.array([[0.,-14000.,0.],[2.,-14000.,0.],[0.,-14000.,2.]])
    hidden=[(False,'XfB_Extra',remap[names[0]],False,p,np.ones((3,3)),np.zeros((3,2)),np.full((3,4),127,'u1'),np.arange(3))]
    aux,styles=model(hidden,template)
    extra={MOD:aux,MRL:library(mat,styles,{})}
    for n,t,b in dst:
        if t==TEX:continue
        if t in main:b=(main if n.endswith(f'/m05a{a:02}d') else extra)[t]
        files.append((n,t,b))
    # Discard the replaced Cafe maps after checking both geometry sets.
    live={p for _,p,_ in mats+styles}
    files=[(n,t,b) for n,t,b in files if t!=TEX or n in live]
    raw=climate.daylight(a,pack(files))
    out=pack([(n,t,(lava.light(a) if a in lava.LIGHTS else fog(a,b)) if n.endswith('-f') and t==gusdl.T_SDL else b) for n,t,b in arc(raw)])
    print('Area',DISPLAY[a],len(rows),'meshes',len(live),'textures',len(out),'bytes',flush=True)
    return out
def build(z,cache,areas):
    cache.mkdir(exist_ok=True,parents=True)
    read=lambda n:z.read(ROOT+NX+n)
    for a in areas:
        (cache/f'a{a:02}.arc').write_bytes(room(a,read,cache))
if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as z:
        build(z,Path(sys.argv[2]),list(map(int,sys.argv[3:])) or range(COUNT))
