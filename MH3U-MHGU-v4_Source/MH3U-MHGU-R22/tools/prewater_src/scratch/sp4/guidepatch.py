from pathlib import Path
f=Path('Sandy-Plains-v4/src/guide.py')
s=f.read_text()
i=s.index('    for e in [')
s=s[:i]+'''    import huntroutes
    hunters=[]
    for q,(m,_,_,_,star,fee,money,_) in hunts.SPEC.items():
        tr=huntroutes.transitions(m)
        hunters.append(dict(q=q,star=star-10,fee=fee,z=money,start=DISPLAY[huntroutes.SPAWN[m][0]],
                            title=hunts.EN[len(hunters)][0],name=hunts.NAMES[0][len(hunters)],
                            meal=DISPLAY[huntroutes.EAT[m][0]],rest=DISPLAY[huntroutes.SLEEP],
                            routes={DISPLAY[a]:{'other' if k==None else 'first' if k==255 else str(DISPLAY[k]):[(w,DISPLAY[z]) for w,z in opts] for k,opts in cases.items()} for a,cases in tr.items()}))
    page=page.replace('@HUNTS@',json.dumps(hunters))
''' +s[i:]
f.write_text(s)
f=f.with_name('guide.template')
s=f.read_text().replace('G★1 Field Guide · v3','Hunting Guide · v4').replace('G★1 · v3','Field guide · v4').replace('Harvest Tour &nbsp; / &nbsp; 50 minutes','Three hunts and a G★1 Harvest Tour').replace('Take a Paw Pass Ticket from the blue supply box as soon as you arrive. Deliver one to the red box when you’re ready to leave.','Daylight returns to the plains. The sand still gets hot in Areas 8, 9 and 10. Pick up Cool Drinks at camp before crossing.').replace('SandyPlainsV3.zip','SandyPlainsV4.zip').replace('back up <code>','back up your save and <code>').replace('at the start.</li>','at the start. Return a ticket to the red box to end the tour.</li>')
s=s.replace('</style>','''.hunt{border-radius:12px;background:#fffaf0;padding:18px 20px;border:1px solid #e5d7b8}.hunt h3{font:700 23px Georgia;margin:6px 0 12px}.hunt b{color:#173f3c}.hunt button{margin-top:9px}#prediction{border-left:4px solid #b5682b;padding:8px 14px;margin-bottom:12px;background:#f7eedc}select{max-width:100%;font:inherit;color:#173f3c;border:1px solid #bdaf94;background:white;padding:7px;border-radius:6px}#prediction p{margin:6px 0}#prediction small{letter-spacing:1px}
</style>''')
s=s.replace('<h2>What to look for in v3</h2>','''<h2>Choose a hunt</h2>
<p>Each hunt starts at camp with 50 minutes and three faints. Both Diablos hunts include a horn break subquest. Select a starting area to see where the monster may go next.</p>
<div id="huntlist" class="views"></div>
<p class="note">The starting areas are choices for this port. Normal movement weights come from the Wii U game. Combat AI, stay times and movement animations use MHGU and Definitive. Hunger and injury can change the route.</p>
<h2>Daylight and heat</h2>
<p>The moving heat shimmer is off throughout Sandy Plains. The outdoor lighting uses MHGU’s daytime Dunes settings with brighter terrain and sky. Bloom and lens flare remain off.</p>''')
s=s.replace('Choose an area to see its exits, wildlife and gathering odds.','Choose an area to see its exits, wildlife and gathering odds. Select the monster and the area it came from for its next destination odds.').replace('<article id="area" aria-live="polite"></article>','''<div><div id="prediction"><label for="monster"><small>Track a monster</small></label><br><select id="monster"></select><div id="forecast" aria-live="polite"></div></div><article id="area" aria-live="polite"></article></div>''')
s=s.replace('document.querySelectorAll(\'button\')','document.querySelectorAll(\'button[data-room]\')')
s=s.replace('function show(i){','''const hunts=@HUNTS@
let active=0
hunts.forEach((h,i)=>{
 const card=document.createElement('div')
 card.className='hunt'
 card.innerHTML='<small>G★'+h.star+' · '+h.name+'</small><h3>'+h.title+'</h3><b>'+h.z.toLocaleString('en-US')+'z</b> reward<br>'+h.fee.toLocaleString('en-US')+'z fee<br>'
 const jump=document.createElement('button')
 jump.textContent='Find in Area '+h.start+' →'
 jump.onclick=()=>{q('monster').value=i;show(h.start);q('prediction').scrollIntoView({block:'center'})}
 card.append(jump);q('huntlist').append(card)
 q('monster').add(new Option(h.name,i))
})
q('monster').onchange=()=>show(hunts[q('monster').value].start)
function forecast(i){
 const h=hunts[q('monster').value], paths=h.routes[i], dest=q('forecast')
 dest.innerHTML='<p>Feeds in '+nameOf(h.meal)+' · Rests in '+nameOf(h.rest)+'</p>'
 if(!paths){dest.innerHTML+='<b>'+nameOf(i)+' is outside its route.</b>';return}
 const prev=document.createElement('select')
 prev.setAttribute('aria-label','Previous monster area')
 const odds=document.createElement('p')
 if(paths.first)prev.add(new Option('First move','first'))
 for(const k of Object.keys(paths))if(!isNaN(+k))prev.add(new Option('From '+nameOf(k),k))
 prev.add(new Option('Other or unknown','other'))
 if(prev.length>1)dest.append(prev)
 dest.append(odds)
 prev.onchange=()=>{odds.innerHTML='<b>Next move from '+nameOf(i)+'</b><br>'+paths[prev.value].map(([w,a])=>nameOf(a)+' · '+w+'%').join('<br>')}
 prev.onchange()
}
function show(i){
 forecast(i)''').replace('show(9)','show(3)')
s=s.replace('To return to Sandy Plains v2, extract <code>SandyPlainsV2.zip</code> or all three original v2 parts over the mod and replace matching files.','Restore the matching save if you saved after testing. The v4 update adds three quest entries, so restore the whole backup to remove the added files.').replace('lowers bright terrain highlights','limits the brightest terrain highlights').replace('let active=0\n','')
f.write_text(s)
