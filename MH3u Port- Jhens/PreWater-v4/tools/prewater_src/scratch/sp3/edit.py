from pathlib import Path
p=Path('Sandy-Plains-v3/src/scene.py')
s=p.read_text().replace('import mod,re,sdl','import mod,re,sdl,horizon').replace('def dome():','def dome(lake=False):').replace('    w,h=48,24','    w,h=(96,48) if lake else (48,24)')
s=s.replace("    c=np.full((len(p),4),127,'u1')", """    if lake:
        uv[:,1]=np.clip(.5+b.ravel()/1.88,.008,.992)
    c=np.full((len(p),4),68 if lake else 72,'u1')""")
s=s.replace("    return True,'XfB_DesertDay','stage/m40d/sky/DesertDay_BM',False", """    key='Lake' if lake else 'DesertDay'
    return True,'XfB_'+key,'stage/m40d/sky/'+key+'_BM',False""")
s=s.replace('def cafe_meshes(a):','def cafe_meshes(a,raw=False):')
i=s.index('            # Compress bright')
j=s.index('            far=r>11500',i)
k=s.index('            blend=name.startswith',j)
old=s[k:s.index('def scene(',k)]
s=s[:i]+old.split('            yield False')[0]+'''            if raw:
                yield False,name,path,blend,p,normal,uv,colors,idx
                continue
            if horizon.distant(a,p):continue
            # Preserve the dark end of the original vertex colors. Apply a
            # soft knee to highlights and lower the distant layer as well.
            rgb=colors[:,:3].astype(float)
            near=rgb-np.maximum(rgb-52.,0.)*.59
            farweight=np.clip((r-8000.)/7500.,0.,1.)[:,None]
            farcolor=rgb-np.maximum(rgb-39.,0.)*.74
            colors[:,:3]=np.rint(near*(1-farweight)+farcolor*farweight).clip(0,85)
''' +s[j:k]+'''            yield False,name,path,blend,p,normal,uv,colors,idx
''' +s[s.index('def scene(',k):]
s=s.replace("    skyrow=dome();rows.append(skyrow)\n    extra={skyrow[2]:sky()}","""    skyrow=dome(a==1);rows.append(skyrow)
    extra={skyrow[2]:tex.encode_gu(horizon.panorama(cafe_meshes(1,True)),'bc1') if a==1 else sky()}""")
p.write_text(s)
