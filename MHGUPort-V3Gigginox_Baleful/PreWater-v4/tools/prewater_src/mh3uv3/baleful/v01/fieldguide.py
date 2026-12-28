"""Compose a self-contained offline reference from the release and diffuse model renders."""
from pathlib import Path as P
import base64,csv,io,html,json
from PIL import Image
from ref import tools_tex as tex
from runtime_bale import CELL
from catalog import tables
def image(name,alt):
 if name=='icon':
  a=tex.decode(P('Patch/romfs/nativeNX/mhgu_de/micon_hd.tex').read_bytes())
  i,j=divmod(CELL-196,7)
  im=Image.fromarray(a[i*144:i*144+144,j*144:j*144+144])
 else:im=Image.open(name+'.ppm')
 f=io.BytesIO()
 im.save(f,'PNG')
 return '<img alt="'+html.escape(alt)+'" src="data:image/png;base64,'+base64.b64encode(f.getvalue()).decode()+'">'
rows=list(csv.reader(P('release/Recipes.csv').open(encoding='utf-8-sig')))[1:]
assert len(rows)==14
table={k:d for k,i,n,h,d in tables(P('Patch/romfs/nativeNX/mhgu_de/tundra.bin').read_bytes())}
s='''<!doctype html><html lang=en><meta charset="utf-8"><meta name=viewport content="width=device-width, initial-scale=1">
<title>Baleful Gigginox · Static in the Tundra</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f8f6ef;color:#202939;font:16px/1.5 system-ui,sans-serif}main,header>div{max-width:1060px;margin:auto;padding:0 4%}header{background:#162438;color:#f8f6ef;border-bottom:5px solid #da952d}header>div{display:flex;align-items:center;gap:5%;padding-block:32px}header img{width:17%;max-width:132px;image-rendering:pixelated}
.k,small{display:block;font-weight:bold;letter-spacing:.13em;font-size:.75rem;text-transform:uppercase;color:#146768}header .k{color:#ffcf71}h1,h2,h3{font: bold 2.08rem/1.15 Georgia,serif;margin:0 0 .4em}h1{font-size:clamp(1.8rem,5vw,3.55rem);margin:.18em 0}h2{border-top:2px solid #2f4c59;padding-top:20px;margin-top:30px}h3{font-size:1.38rem}p{margin:.4em 0 1em}header p{margin:0;color:#ddecee}b{font-weight:650}.two,.four{display:grid;grid-template-columns:1fr 1fr;gap:14px}img{width:100%;display:block}figure{margin:0;min-width:0}figcaption{text-align:center}figure b{display:block;color:#7e460f}figure+figure b{color:#9d361f}.four{grid-template-columns:repeat(4,1fr);font-size:14px;gap:1%}.four figcaption{line-height:1.4}.tag{font-variant-numeric:tabular-nums;color:#166263;font-weight:bold}section{margin:32px 0 26px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px 32px}.card{border-bottom:1px solid #cdc9bd;padding-bottom:16px}.card img{max-width:390px;margin:auto}.card p{font-size:.91rem;margin:6px 0 8px}
table{border-collapse:collapse;width:100%;text-align:left;font-size:15px}td,th{padding:11px;border-bottom:1px solid #cdc9bd;vertical-align:top}th{color:#15595c}td:first-child{font-weight:600;width:35%}td span{white-space:nowrap;display:inline-block}label{cursor:pointer;display:flex;align-items:start;gap:8px}input{accent-color:#146768;width:18px;height:18px;flex-shrink:0}aside{margin:28px 0 14px;background:#e3efeb;padding:20px 22px;border-left:4px solid #146768}button{background:#fff;border:1px solid #146768;color:#135558;font-weight:600;padding:9px 12px;cursor:pointer;font-size:14px;border-radius:3px;margin:4px 4px 2px 0}#list{display:grid;grid-template-columns:repeat(2,1fr);gap:4px;margin-top:9px}footer{font-size:.85rem;color:#4a5561;margin:26px 0 44px}button:hover{background:#146768;color:white}
@media(max-width:640px){.grid,.two{grid-template-columns:1fr}.four{grid-template-columns:repeat(2,1fr)}.four img{max-height:246px;object-fit:contain}#list{grid-template-columns:1fr}th,td{padding:8px 4px;font-size:13px}h2{font-size:1.8rem}header img{width:19%}.k{font-size:10px}.card img{max-width:290px}}
@media print{header{background:none;color:black}header p,header .k{color:black}button{display:none}.card,figure,aside,tr{break-inside:avoid}body{font-size:13px}h2{break-after:avoid}}
</style>
<header><div>'''+image('icon','Baleful Gigginox quest icon')+'''<div><span class=k>Hunter’s Hub &nbsp; / &nbsp; G2 &nbsp; / &nbsp; Quest 11163</span>
<h1>Static in the Tundra</h1><p>Hunt a Baleful Gigginox &nbsp; · &nbsp; 12,600z &nbsp; · &nbsp; Target in Area 6</p></div></div></header>
<main><section><small>Field notes &nbsp; / &nbsp; Baleful Gigginox</small>
<p>Look for this hunt just below <i>The Creeping Venom</i>. Wound the head for the subquest. Watch the sac after the laying motion. It discharges electricity after a delay and never hatches Giggi.</p>
<div class=two><figure>'''+image('calm','Gold skin with violet underside')+'''<figcaption><b>Calm</b>Gold hide and violet membranes</figcaption></figure><figure>'''+image('rage','Red enraged hide')+'''<figcaption><b>Enraged</b>Harder head and neck, softer tail</figcaption></figure></div></section>
<h2>Gigginox Z armor</h2><p>Both Rarity 8 sets cost 9,000z per piece. Defense below is per piece, from level 1 to level 7. A full set gives Thunder Atk +15, Paralysis +10, Stamina +10 and Health −10 in skill points.</p>
<div class=four>'''
for v,name in [('m565','Blademaster'),('f565','Blademaster'),('m566','Gunner'),('f566','Gunner')]:
 s+='<figure>'+image(v,name+' Gigginox Z armor, '+('male' if v[0]=='m' else 'female')+' model')+'<figcaption>'+name+'<br><span class=tag>'+('108 → 150' if v.endswith('5') else '64 → 91')+' DEF</span></figcaption></figure>'
s+='''</div><h2>Thunder weapons</h2><p>Each weapon is a direct forge for 78,000z. Select gear here and in the armor table to total the materials below.</p><div class=grid>'''
def check(j,label):
 return f'<label><input type="checkbox" value="{j}"><span>{label}</span></label>'
def pretty(r):return ' · '.join('<span>'+i+'</span>'for i in r[3:7])
for i,(r,k) in enumerate(zip(rows[10:],[6,7,11,12])):
 d=table[f'table\\weapon{k:02}LevelData']
 d=d[len(d)//2:]
 val=lambda n:int.from_bytes(d[n:n+2],'little')
 stats=(str(val(6))+' ATK · Thunder ammo' if k==6 else str(val(8))+' ATK · '+str(val(12))+' Thunder')
 s+='<div class=card>'+image(f'w{i}',r[0]+' main model')+'<small>'+r[1]+'</small><h3>'+check(10+i,r[0])+'</h3><div class=tag>'+stats+'</div><p>'+pretty(r)+'</p></div>'
s+='''</div><h2>Armor recipes</h2><p>Each row covers one piece from either set. Select both pieces to count the recipe twice.</p><table><thead><tr><th>Equipment</th><th>Materials per piece</th></tr></thead><tbody>'''
for j in range(5):
 s+='<tr><td>'+check(j,rows[j][0])+check(j+5,rows[j+5][0])+'</td><td>'+pretty(rows[j])+'</td></tr>'
s+='''</tbody></table>
<aside><h3>Forge shopping list</h3>
<button data-idx=0>Blademaster set</button><button data-idx=5>Gunner set</button><button data-idx=10>All weapons</button><button data-idx=-1>Clear</button>
<p id=total aria-live=polite>Select equipment to calculate the forge cost.</p><div id=list></div>
</aside>
<p>Every required material is in the main hunt reward pool. Each forge also yields two B.Giggi Scrap+. Upgrades are separate. Levels 2 through 7 each use one armor sphere and one material per piece.</p>
<table><tr><th>Level</th><th>Armor sphere</th><th>Material</th></tr>'''
for i,v in enumerate(['B.Giggi Piel','B.Giggi Hide+','B.Giggi Talon','B.Giggi Claw+','Lightning Sac','Fearsome Maw']):
 s+=f'<tr><td>{i+2}</td><td>{"True" if i else "King"} Armor Sphere</td><td>{v}</td></tr>'
s+='''</table><footer>MHGU 1.4 &nbsp; / &nbsp; Baleful Gigginox v1 for Gigginox v20<br>Offline renders of the converted models use diffuse textures and a neutral background. Armor is shown without the hunter’s body. Weapons show the primary model. In-game lighting and poses will differ.</footer></main>
<script>const data='''+json.dumps(rows)+''';
const boxes=[...document.querySelectorAll('input')];
function total(){
 let z=0,n=0,need={};
 for(const b of boxes.filter(x=>x.checked)){
 const r=data[+b.value];n++;z+=+r[2];
 for(const t of r.slice(3,7)){
 const [q,k]=t.split(' × ');need[k]=(need[k]||0)+Number(q);
 }}
 document.querySelector('#total').textContent=n?n+' selected · '+z.toLocaleString('en-US')+'z · '+(n*2)+' B.Giggi Scrap+ received':'Select equipment to calculate the forge cost.';
 document.querySelector('#list').replaceChildren(...Object.keys(need).sort().map(k=>{let el=document.createElement('b');el.textContent=need[k]+' × '+k;return el}));
}
boxes.forEach(x=>x.onchange=total);
document.querySelectorAll('button').forEach(x=>x.onclick=()=>{let i=+x.dataset.idx;for(const b of boxes){if(i<0)b.checked=false;else if(+b.value>=i&&+b.value<i+5)b.checked=true}total()});
total();</script></html>'''
P('release/Field-Guide.html').write_text(s,encoding='utf8')
