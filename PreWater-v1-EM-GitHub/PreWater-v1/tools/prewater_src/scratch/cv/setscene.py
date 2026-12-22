from edit import old,save,s
sdl=old('climate').replace('Sandy Plains','Coastal Volcano')
sdl=sdl[:sdl.index('    day=')]+"""    day=1 if a in (0,1,2,3) else 6
"""+sdl[sdl.index("    source=Path"):]
sdl=sdl.replace('    assert haze==(DISPLAY[a] in (8,9,10))','')
save('climate',sdl)
v=old('terrain')
v=v[:v.index('def layers')].replace('m02','m05').replace('import scene, hills, surface','import scene, surface')
v+="""
def layers(a):
    raw=list(scene.cafe_meshes(a,True))
    rows=list(scene.cafe_meshes(a))
    assert len(raw)==len(rows) and all(x[1:4]==y[1:4] for x,y in zip(raw,rows))
    info=states(a);seen=set()
    # Preserve solid faces even where a material name starts with XfBA.
    for i,r in enumerate(rows):
        if '_SP' in r[1] or not r[3]:continue
        st,bias=info.get(namehash(r[1]),(None,0))
        if st!=0x62b2d095 or r[7][:,3].min()!=255:continue
        if r[2] not in seen:
            tex=next(b for n,t,b in stage(a) if n==r[2] and t==TEX)
            if tex[13]==11:seen.add(r[2])
        if r[2] in seen:
            rows[i]=(*r[:3],False,raw[i][4].copy(),*r[5:])
    surface.weld([r for r in rows if not r[3] and '_SP' not in r[1]])
    _,traces=pins(a,rows,raw)
    rows.append(scene.dome(False))
    def order(r):
        bias=info.get(namehash(r[1]),(0,0))[1]
        return (r[3],0 if r[3] else -bias,-np.linalg.norm(r[4],axis=1).mean())
    rows.sort(key=order)
    return surface.repair(a,rows),traces
"""
save('terrain',v)
p=s/'scene.py'
p.write_text(p.read_text().replace("if x>>28!=3 or not 0<y<=nt:print('skip',n,i);continue","if x>>28!=3 or not 0<y<=nt:continue"))
