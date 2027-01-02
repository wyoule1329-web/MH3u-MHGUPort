"""Optional standalone field guide based on a full build, GU labels and four offline scene checks."""
from pathlib import Path
import sys,base64,zipfile,html
from forge import *
def image(p):return 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
def make(out,gu,camppic,arenapic,tail3,tail4):
    with zipfile.ZipFile(out/'MH3U-Port-Lucent-v4.zip') as z:
        names={k:lang[0] for k,_,lang in labels(list(sections(z.read(ROOT+TUNDRA)))[-1][1])}
    b=archives(gu)['itemData_eng']
    items=b[-u(b,32):].decode().split('\0')[::2]
    def item(k):return names['itemData'][2*(k-FIRST)] if k>=FIRST else items[k]
    def ingredients(recipe):
        return ''.join(f'<li>{html.escape(item(k))} <b>×{n}</b></li>' for k,n in recipe)
    def card(category,title,rec,note):
        return f'<article><small>{category}</small><h3>{html.escape(title)}</h3><p>{html.escape(note)}</p><ul>{ingredients(rec)}</ul></article>'
    armor=names['armorSeriesData']
    gear=''
    for g in range(2):
        for part,r in enumerate(SUITS):
            gear+=card(['Blademaster','Gunner'][g],armor[10*g+part],r,'Forge · '+str([112,67][g])+' defense · '+str([2,1,2,1,2][part])+' slot'+('s' if part%2==0 else ''))
    classes={0:'Great Sword',1:'Sword &amp; Shield',3:'Lance',4:'Heavy Bowgun',6:'Light Bowgun',7:'Long Sword',8:'Switch Axe',9:'Gunlance',10:'Bow',11:'Dual Blades',12:'Hunting Horn'}
    for i,(_,_,poison,rec,up) in LINES.items():
        labels0=names[f'weapon{i:02}MsgData']
        gear+=card(classes[i],labels0[0],rec,'Forge · '+('275 attack' if up else '315 attack' if i==4 else '300 attack'))
        if up:gear+=card(classes[i],labels0[6],up,'Upgrade from '+labels0[0])
    def rate(k,group):
        return next((str(p)+'%'+(' ×'+str(n) if n>1 else '') for key,n,p in group if k==key),'—')
    table=''
    for k in range(SH,MO+1):
        table+=f'<tr><th>{item(k)}</th>'+''.join('<td>'+rate(k,g)+'</td>' for g in [*CARVES,*REWARDS.values()])+'</tr>'
    template=(Path(__file__).with_name('guide.template')).read_text()
    for k,x in [('CAMP',image(camppic)),('ARENA',image(arenapic)),('OLDTAIL',image(tail3)),('NEWTAIL',image(tail4)),('DROPS',table),('GEAR',gear)]:
        template=template.replace('@@'+k+'@@',x)
    (out/'Lucent-v4-guide.html').write_text(template)
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
