from pathlib import Path
s=Path('Coastal-Volcano/src')
p=s/'check.py';x=p.read_text()
x=x[:x.index("if __name__")]+x[x.index("def tour_pass"):]
x=x.replace("from runtime import patch,HUNTS,UNLOCK,BLACK,SAND","from runtime import HUNTS,UNLOCK as V8_IDS,BLACK,SAND\nfrom coast import Q,COAST,connections\nUNLOCK={**V8_IDS,Q:11102}")
x=x[:x.index('    for q,star')]+'''    from unicorn.arm_const import UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12
    for q,star,available,data,expected in [
             (11198,11,1,0x0b0a03,[11198,Q]),
             (11198,11,0,0x0b0a03,[11198]),
             (11198,11,1,0x0b0a01,[11198]),
             (11198,11,1,0x0c0a03,[11198]),
             (11198,10,1,0x0b0a03,[11198]),
             (11197,11,1,0x0b0a03,[11197])]:
'''+x[x.index('        s=Sim(after)'):]
x=x.replace('movw r1,#11199','movw r1,#11197').replace('for q in UNLOCK] and','for q in [Q]] and').replace('len(old)-2','len(old)').replace('[(Q,5,40,131)','[(Q,5,42,132),(11199,5,40,131)').replace("assert (d==struct.pack('<fhh',*zoom[i]))==(q in UNLOCK),(q,i,struct.unpack('<fhh',d))","""if q==Q:assert d==struct.pack('<fhh',*zoom[i]),(i,struct.unpack('<fhh',d))
                elif q in V8_IDS:assert d==b[256+0x17a600+i*8:256+0x17a608+i*8]""")
x=x.replace('        assert ptr==','''        if q==Q:
            assert ptr==M+COAST,(q,hex(ptr-M))
            assert s.u.mem_read(ptr+5,2)==bytes([42,0])
            assert list(struct.unpack('<13H',s.u.mem_read(ptr+130,26)))==connections()
            continue
        assert ptr==''')
x=x.replace('11399,11198,11199):','11399,11198,11199,Q):').replace('11137,11198,11199],ids','11137,11198,11199,Q],ids').replace('assert s.get(TABLE)==3','assert s.get(TABLE)==4')
p.write_text(x)
p=s/'verify.py';x=p.read_text().split('def check_stage')[0]
x=x.replace('m40','m42').replace('for a in range(12):','for a in range(COUNT):')
x=x.replace('for (u,v),(p,r,h)','for (u,v,no),(p,r,h)').replace('for (k,d),(q,r,h)','for (k,d,_),(q,r,h)').replace('for (u,v),(qpos,r,h)','for (u,v,no),(qpos,r,h)')
x=x[:x.index('        start={')]+'''        start=np.array(DROPS[u,v,no][0],float) if (u,v,no) in DROPS else arrivals[v,u]
'''+x[x.index('        axis=p-start'):]
x=x.replace('        if t==sbc.T_SBC:', '        if a>=COUNT:continue\n        if t==sbc.T_SBC:')
x=x[:x.index('                if a==6:')]+'''                tri=v[ix]
                assert np.array_equal(tri,original)
'''+x[x.index("                if n.endswith('-g00')"):]
x=x.replace('                assert (a,r[17]) not in exits','                no=int((a,r[17],0) in exits)').replace('exits[a,r[17]]=','exits[a,r[17],no]=')
x=x[:x.index('    assert hits==')]+'''    assert hits==55 and len(triangles)==COUNT and len(exits)==32
    assert set(arrivals)=={(u,v) for u,v,i in exits}|{(255,0)}
    native=list(routes(ELF.read_bytes()))
    assert Counter((u,v) for u,v,i in exits)==Counter((u,v) for u,v,*_ in native)
    for u,v,*_,pt,yaw in native:
        if (u,v)==(10,8) and pt[1]>1000:continue
        assert np.allclose(arrivals[u,v][::2],pt[::2])
    for a in range(COUNT):
        reach={a}
        for _ in range(COUNT):reach.update(v for u,v,i in exits if u in reach)
        assert len(reach)==COUNT
'''+x[x.index('    for (u,v),p in arrivals'):]
x=x[:x.index('    for (u,v,no),(p,r,h) in exits.items()')]+'''    checks=approach_checks(exits,arrivals)
    for row in checks:
        assert row[5]>=85 and sum(x>=70 for x in row[3:])>=3,row
        print('Exit',*row)
    print('55 collision files, 32 departures, 31 directed links and a path to camp for every room.')
'''+x[x.index('    # Read the actual'):]
x=x.replace('n==22 and m==24','n==25 and m==26').replace('46 item pools','51 item pools').replace('11199','11197')
x=x.replace('    for a in range(COUNT):\n        fixed=', '''    def spot(a,b):
        p=np.array(struct.unpack_from('<3f',b));radius,h=struct.unpack_from('<ff',b,12)
        assert abs(floor(a,p)-p[1])<66 and h>0 and radius>0
        tri,ix,att=geom(a)
        valid=tri[(att[ix,2]&0x8000)==0]
        def usable(k,ang):
            q=p+[radius*k*np.cos(ang),0,radius*k*np.sin(ang)]
            hits=vertical(valid,q[0],q[2])
            if not len(hits):return False
            q[1]=min(hits,key=lambda h:abs(h-p[1]))
            if abs(q[1]-p[1])>h*.8 or obstacles(a,q)<80:return False
            return all(u!=a or np.linalg.norm((q-pos)[::2])>r+45 or not 0<q[1]-pos[1]<height for (u,v,no),(pos,r,height) in exits.items())
        assert any(usable(k,j*np.pi/12) for k in [0.,.70,.9,.98] for j in range(24 if k else 1)),(a,p)
    for a in range(COUNT):
        fixed=''').replace('        gp,gt=', '        for z in fixed:spot(a,z[4:])\n        gp,gt=').replace("            count['candidate']+=c","            for j in range(c):spot(a,p[o+28*j:])\n            count['candidate']+=c")
x=x.replace('    names=dict(tour.SPECIES.values())',"    names=dict(tour.SPECIES.values());names[0x100b]='Ioprey'")
x=x[:x.index('    assert small==')]+"""    assert small=={'Ioprey':2,'Slagtoth':5,'Melynx':4,'Bnahabra':3,'Rhenoplos':2,'Uroktor':5}
"""+x[x.index("    print('Small monster spawn"):]
x+='''
def test(src,prev,folder):
    import check
    from climate import gu_tracks
    with zipfile.ZipFile(src) as base,zipfile.ZipFile(prev) as old,zipfile.ZipFile(folder/UPDATE) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==116
        read=lambda n:z.read(ROOT+NX+n)
        prior=lambda n:(old if ROOT+n in old.namelist() else base).read(ROOT+n)
        print(port.quest(lambda name:z.read(ROOT+name),tour.Q))
        print('Testing the V8 module and new handlers in Unicorn')
        module=z.read(ROOT+MODULE)
        check.exercise(old.read(ROOT+MODULE),module,mapui.images()[0])
        check.tour_pass(module,prior,read)
        validate_geo(read)
        validate_models(read)
        rows=list(arc(read('loc/arc/stage/map_com/m42.arc')))
        climate=list(next(d for n,t,d in rows if t==0x6ff78212)[18::20])
        assert climate[:COUNT]==land.temperatures(ELF.read_bytes())
        print('Heat by area',dict(sorted(zip(DISPLAY,climate))))
        for a in range(COUNT):
            light=next(b for n,t,b in arc(read(f'arc/stage/m42d/a{a:02}.arc')) if n.endswith('-f') and t==0x4c0db839)
            for parent,key,typ,num,o in gu_tracks(light):
                if (parent=='HazeFilter' and key in ('Draw','Move')) or (parent=='BloomFilter' and key=='Draw') or key=='mLensFlare':assert light[o]==0
        print('No active moving heat haze, lens flare or bloom. All checks passed.')
if __name__=='__main__':test(*map(Path,sys.argv[1:]))
'''
p.write_text(x)
