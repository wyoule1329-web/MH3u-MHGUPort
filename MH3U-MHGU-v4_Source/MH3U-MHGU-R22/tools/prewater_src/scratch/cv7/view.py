from pathlib import Path
p=Path('Coastal-Volcano-v7/src/preview.py')
s=p.read_text().replace('V6','V7').replace("import compare,tour", "import outcrops, compare,tour").replace("        ms=compare.load(a,arc)",'''        ms=compare.load(a,arc)
        if a==4:
            shared=src.read(ROOT+NX+'arc/stage/m42d/m42d.arc')
            rocks={k:compare.load(4,shared,key=outcrops.key(k),origin=v) for k,v in outcrops.BASE.items()}
            snapshots=[]
            for mask in range(4):
                meshes=ms+[r for k in rocks if not (mask&k) for r in rocks[k]]
                snapshots.append(compare.render(meshes,(3410,810,3110),309,-.112,(992,558)))
            for k in (1,2):
                delta=np.abs(np.array(snapshots[0],int)-np.array(snapshots[k],int)).max(2)
                print('Area 5 rock',k,'changed pixels',int((delta>4).sum()))
                assert (delta>4).sum()>1000
            ms+=rocks[1]+rocks[2]''')
s=s.replace("            7:'Look for orange light", """            5:'The short and tall rock formations break separately. Volvidon and Brachydios start here.',
            7:'Look for orange light""")
s=s.replace('href="#hunts">Hunts</a>{nav}', 'href="#hunts">Hunts</a><a href="#rocks">Rocks</a>{nav}')
s=s.replace('Try Area 3 to 5 and back on the Harvest Tour. Cross the shallows in Area 4, then look for Pink Rathian there on Rose Among the Rocks.', 'Try The Rolling Furnace or the Brachydios hunt. Watch a patrol before combat, then draw attacks toward one formation at a time. Walk across the cleared ground and revisit Area 5.')
s=s.replace('V7 · Two places to visit','On the way to Area 5')
s=s.replace("    dest.write_text(html,encoding='utf8')",'''    rock_css="""
#rocks{scroll-margin:100px;padding:clamp(16px,3vw,32px);background:#211e1d;border-radius:14px;margin:0 0 24px}
#rocks h2{font-size:clamp(22px,3vw,30px);line-height:1.2;margin:.25em 0}
#rocks p{max-width:72ch;color:#ddd9d3;line-height:1.55}
#rocks img{display:none;width:100%;height:auto;border-radius:10px;margin-top:16px}
#rocks input{accent-color:#fa9356;width:18px;height:18px;vertical-align:middle;margin:0 7px 0 0}
#rocks label{font-size:16px;vertical-align:middle;margin-right:18px;line-height:2.2;cursor:pointer}
#rocks small{display:block;margin-top:12px;line-height:1.5;color:#cbc3bb}
#short:not(:checked)~#tall:not(:checked)~.state0,
#short:checked~#tall:not(:checked)~.state1,
#short:not(:checked)~#tall:checked~.state2,
#short:checked~#tall:checked~.state3{display:block}
"""
    alts=['Both rock formations intact','Only the tall formation remains','Only the short formation remains','Both rock formations cleared']
    views=''.join(f'<img class="state{n}" width="992" height="558" alt="{alts[n]}" src="{data(pic)}">' for n,pic in enumerate(snapshots))
    rock_section=f"""<section id="rocks"><h3>Area 5 &nbsp; / &nbsp; V7</h3><h2>Two breakable rock formations</h2>
<p>The tall formation is on the left. The short one sits near the back wall on the right. Toggle each one to see the ground it covers.</p>
<input id="tall" type="checkbox"><label for="tall">Break tall rock</label>
<input id="short" type="checkbox"><label for="short">Break short rock</label>
{views}<small>These four offline views use the packaged rock models and simplified lighting. They show the end states. Impacts and monster movement still need an in-game check.</small></section>"""
    html=html.replace('</style>',rock_css+'</style>').replace('<section id="shore">',rock_section+'<section id="shore">')
    dest.write_text(html,encoding='utf8')''')
s=s.replace('#short:not(:checked)~#tall', '#tall:not(:checked)~#short').replace('#short:checked~#tall', '#tall:checked~#short').replace('~.state1,','~.state2,').replace('~.state2,\n#tall:checked~#short:checked','~.state1,\n#tall:checked~#short:checked')
p.write_text(s)
