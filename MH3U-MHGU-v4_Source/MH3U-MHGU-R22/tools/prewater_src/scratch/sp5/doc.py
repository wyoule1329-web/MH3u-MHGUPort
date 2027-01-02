from pathlib import Path
import shutil
for n in ('a','04','07','11','3to2','3to4','lake','05','10'):
 dst=Path('scratch/sp5/v'+n+'.png')
 if not dst.exists():shutil.copyfile('scratch/sp4/'+dst.name,dst)
f=Path('Sandy-Plains-v5/src/guide.py')
s=f.read_text().replace('    import huntroutes','''    import huntroutes,extras,roster
    with zipfile.ZipFile(sys.argv[2]) as base:
        from port import arc
        extras.hydrate(list(arc(base.read(ROOT+NX+'loc/arc/stage/map_com/m32.arc'))))''')
s=s.replace('for q,(m,_,_,_,star,fee,money,_) in hunts.SPEC.items():','for q,(m,_,_,_,star,fee,money,_) in sorted(hunts.SPEC.items(),key=lambda x:x[1][4]):')
s=s.replace('        hunters.append','''        name,title=roster.TITLE[m][:2] if m in roster.TITLE else (hunts.NAMES[0][[1,6,58].index(m)],hunts.EN[[1,6,58].index(m)][0])
        hunters.append''').replace('huntroutes.SPAWN','roster.SPAWN').replace('title=hunts.EN[len(hunters)][0],name=hunts.NAMES[0][len(hunters)],','title=title,name=name,source="MH3U" if m<100 else "Adapted Dunes",').replace('huntroutes.EAT[m][0]','roster.MEAL[m]').replace('huntroutes.SLEEP]','roster.SLEEP[m]]')
f.write_text(s)
f=f.with_name('guide.template')
s=f.read_text().replace('v4','v5').replace('SandyPlainsV4','SandyPlainsV5').replace('three smaller downloads','four smaller downloads').replace('Three hunts','15 hunts').replace('three quest entries','15 hunt entries')
s=s.replace('Normal movement weights come from the Wii U game.','MH3U marks destinations and weights read from the Wii U game. Adapted Dunes marks Definitive route choices matched to Sandy Plains habitats.').replace('<div id="huntlist"','''<nav id="stars" aria-label="Filter by rank"></nav><div id="huntlist"''')
s=s.replace('card.className=\'hunt\'','''card.className='hunt'
 card.dataset.rank=h.star''').replace("+'z fee<br>'","+'z fee<br><span class=\"note\">'+h.source+' routes</span><br>'")
s=s.replace("q('monster').onchange=",'''for(const rank of [0,1,2,3,4]){
 const btn=document.createElement('button')
 btn.textContent=rank?'G★'+rank:'All ranks'
 btn.onclick=()=>{
  document.querySelectorAll('#stars button').forEach(b=>{b.classList.toggle('active',b===btn);b.setAttribute('aria-pressed',b===btn)})
  document.querySelectorAll('.hunt').forEach(c=>c.hidden=!!rank&&+c.dataset.rank!==rank)
 }
 q('stars').append(btn)
 if(!rank)btn.click()
}
q('monster').onchange=''')
s=s.replace('#pick,#links{','#pick,#links,#stars{').replace('show(3)\n</script>','show(hunts[0].start)\n</script>')
s=s.replace('Area 9 · Open sand','Area 9 · Nibelsnarf decoy').replace('alt="Sand dunes"','alt="A false sand mound in Area 9"')
s=s.replace('<h2>First run checks</h2>','''<h2>Beneath the Dunes</h2><p>Look for Nibelsnarf in Area 9. Three false mounds appear in each of Areas 8, 9 and 10 on this quest alone. They use the camouflage model from MHGU with the local sand texture. The added mounds stay put and have no collision. The monster retains its own burrowing effects.</p>
<h2>First run checks</h2>''')
s=s.replace('<p>The tour uses','<p>The tour uses')
f.write_text(s)
