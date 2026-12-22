from pathlib import Path
d=Path('Coastal-Volcano-v3/src')
f=d/'preview.py';s=f.read_text().replace(' / &nbsp; V2',' / &nbsp; V3').replace("0:(0,47)","0:(0,18)").replace("yaw,-.105,size","yaw,.305 if not a and size[0]>400 else -.105,size")
s=s.replace("The river has a moving surface and a second layer of bright veins. Check the edge where the pool meets the bank.", "Check the gray path between the pools and watch for molten bursts as Uroktor surface.").replace("The exit to Area 10 now triggers", "Since V2 the exit to Area 10 triggers").replace("The drop to Area 5 is one-way.", "Watch for Uroktor near the center. The drop to Area 5 is one-way.")
s=s.replace('Try the upper and lower routes in Area 9, the drop from Area 10 and a return to camp. Check the two heat levels, the supply box and a mining node while rotating the camera.', 'Look past the camp supply box, then watch Uroktor dive and surface in Areas 7 and 10. The offline tests confirm which effect the mod selects. Only the game can show how it plays back.')
f.write_text(s)
f=d/'changes.py';s=f.read_text()
s=s[:s.index('VIEWS=[')]+"""VIEWS=[
    (0,0,'Supply box',(-460,410,20),71,-.44),
    (0,0,'Volcano and ridgeline',(-890,290,160),18,.33),
    (7,7,'Path between the pools',(0,315,-410),345,-.215),
    (7,7,'Lava bank',(3100,260,-1330),78,-.15)]
"""+s[s.index('def insert('):]
s=s.replace('enumerate(sources,1)','enumerate(sources,2)').replace("        pairs.append(f'<section><h3>Area {area}", "        label=f'Area {area}' if area else 'Base camp'\n        pairs.append(f'<section><h3>{label}").replace('Compare the lava in V1 and V2','Compare V2 and V3').replace('The Area 9 exit also moved about 1.3 m farther toward Area 10.', 'V3 also selects Uroktor’s own lava particles for ground effects in this Harvest Tour. The particle bursts and the hunter are only visible in game.')
f.write_text(s)
f=d/'lavacheck.py';s=f.read_text().replace('V1 -> V2','V2 -> V3')
i=s.index('    for x in changed:');j=s.index('    count=nt=',i)
s=s[:i]+"""    assert set(changed)=={ROOT+'exefs/subsdk1',*(ROOT+NX+'arc/stage/m42d/'+n+'.arc' for n in ('a00','a07','m42d'))}
    print('Four changes verified. All quests, gathering, collision, spawns, transitions and map UI match V2.')
    def read(z,x):return {(n,t):d for n,t,d in arc(z.read(x))}
    path=ROOT+NX+'arc/stage/m42d/m42d.arc'
    bef=read(old,path);aft=read(new,path)
    assert set(bef)==set(aft)
    delta=[k for k in aft if bef[k]!=aft[k]]
    assert delta==[('effect/pec/pec_m05d',0x6fcc7ad4)]
    pec=next(d for _,t,d in arc((lava.GU/'m08d.arc').read_bytes()) if t==0x6fcc7ad4)
    for a in range(12):
        key=delta[0];o=12+8*a
        assert aft[key][o:o+8]==(pec if a in (7,9) else bef[key])[o:o+8]
    print('Volcano particle colors verified in Areas 7 and 10.')
    camp=read(new,ROOT+NX+'arc/stage/m42d/a00.arc')
    assert all('molten' not in n for n,t in camp)
    assert all(b'XfB_Coastal_' not in b for (n,t),b in camp.items() if t==MOD)
    print('No GU lava surface left at base camp.')
"""+s[j:]
s=s.replace('for n,t in camp','for n,t in camp').replace('for n,t in camp.keys()','for n,t in camp.keys()')
s=s.replace('            hot+=1', '''            if a==7:
                lights=[tr for _,name,_,tr in gs.objects(s) if name=='s2-PointLight']
                for tr in lights:
                    assert gs.values(s,tr['mColor'])[0][0]<.25 and gs.values(s,tr['mEnd'])[0]<1700
                assert np.linalg.norm(np.subtract(*lamps))>sum(gs.values(s,t['mEnd'])[0] for t in lights)
                print('Area 7 local light falloff volumes are separated.')
            hot+=1''')
f.write_text(s)
