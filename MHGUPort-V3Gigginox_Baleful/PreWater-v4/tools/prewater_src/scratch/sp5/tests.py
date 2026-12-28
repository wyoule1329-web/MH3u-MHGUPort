from pathlib import Path
f=Path('Sandy-Plains-v5/src/huntcheck.py');s=f.read_text()
s=s.replace('import hunts,','import roster as rs,extras as ex\nimport hunts,').replace('def checks(read,raw,wall):','''def checks(read,raw,wall,old):
    ex.hydrate(list(arc(old('loc/arc/stage/map_com/m32.arc'))))''')
s=s.replace('set(h.links(1))|set(h.links(6))','range(1,11)').replace('rec[214] in (1,122,214)','rec[214]==hunts.reference(old,source)[-1][2][214]').replace('assert struct.unpack_from(\'<H\',b,24)[0]=={1:1174,6:1427,58:3064}[m]',"assert b==hunts.first_reward(hunts.reference(old,source),source)[2]")
s=s.replace('h.SPAWN[m]','rs.SPAWN[m]').replace('        em=next(key for key,v in h.MONSTERS.items() if v==m)',"""        m=ex.actor(m)
        em=ex.KEYS[m] if m in ex.KEYS else next(key for key,v in h.MONSTERS.items() if v==m)""")
s=s.replace('1<<h.EAT[m][0],1<<10','1<<rs.MEAL[m],1<<rs.SLEEP[m]')
i=s.index('        idx=');j=s.index('        for a in adj:',i)
s=s[:i]+'''        idx={1:0,6:114,58:114,12:70,132:27,177:62,107:114,176:61,167:56}.get(m)
        group=0;moves=[]
        if idx is not None:*moves,group=act[44+44*idx:49+44*idx]
        if m in (1,6,58):assert moves==([0,1,0,1] if m==1 else [9]*4)
        assert point(rs.MEAL[m],128) and point(rs.SLEEP[m],64)
        if m in (12,8,47):
            for ob in stage5('area_patrol'):
                for e in ex.arr(ob,'mAreaDataArray'):
                    coords=struct.unpack('<3f',e['mPointPos'].to_bytes(12,'little'))
                    assert abs(floor(ob['mAreaNo'],coords)-coords[1])<.1
''' +s[j:]
s=s.replace("                for k in (1,2):assert links[k][a][f'A{z:02}']==dist","""                for k in links:
                    if k!=4:assert links[k][a][f'A{z:02}']==dist""")
s=s.replace("            assert links[4][a]['A10']==len(h.routes_from(m,a)[10])-1","""            sleep=rs.SLEEP[m]
            assert next(link for k,link in links.items() if k&4)[a][f'A{sleep:02}']==len(h.routes_from(m,a)[sleep])-1""").replace('if m==1:assert point','if m in (1,132,177,176):assert point')
s=s.replace('· MH3U choices','· move cases')
s+='''
    import mod,tower
    for a in (6,7,8):
        rows=list(arc(read(f'arc/stage/m41d/a{a:02}.arc')))
        names=[mod.parse(b) for n,t,b in rows if t==tower.MOD and n.endswith(f'/m05a{a:02}d')]
        obj=names[0];mi=obj['material_names'].index('XfB_SandBlind')
        meshes=[r for r in obj['mesh_list'] if r['material']==mi]
        assert len(meshes)==3 and all(r['numVertices']==176 for r in meshes)
    print('Nine Nibelsnarf camouflage models in the alternate rooms.')
'''
f.write_text(s)
f=f.with_name('verify.py');s=f.read_text().replace('z.read(ROOT+MODULE),obstacles)','z.read(ROOT+MODULE),obstacles,lambda k:old(NX+k))')
f.write_text(s)
