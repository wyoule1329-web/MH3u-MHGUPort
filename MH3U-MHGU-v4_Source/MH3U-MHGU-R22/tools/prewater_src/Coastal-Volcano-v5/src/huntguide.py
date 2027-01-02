"""Add an offline, keyboard-accessible hunt index to the existing map guide."""
import volcanic as vh, expedition as ex
from html import escape
STYLE="""
#hunts{scroll-margin:116px;margin-bottom:28px}#hunts details{margin:4px 0;background:#1d2326;border-radius:8px}
#hunts summary{cursor:pointer;padding:12px 16px;color:#ffb485}#hunts summary:hover,#hunts summary:focus-visible{background:#333b3f;border-radius:8px}
#hunts summary span{display:inline-grid;grid-template-columns:56px minmax(180px,1fr) 1.5fr auto;align-items:center;width:calc(100% - 24px);font-size:15px}
#hunts summary b{color:#faf1e6;font-size:16px}#hunts summary i{color:#c9d2d2;font-style:normal}
#hunts summary em{font-style:normal;text-align:right;color:#98daca}#hunts .more{padding:0 18px 18px}
#hunts .more>p{font-size:14px;margin:0 0 10px}#hunts table{border-collapse:collapse;font-size:14px;color:#e8e9e9;width:100%}
#hunts th,#hunts td{text-align:left;border-top:1px solid #363e43;padding:6px 8px}#hunts th{font-size:13px;color:#95c7c0}
#hunts td:first-child{width:20%}#hunts td:last-child{width:30%}#hunts small{display:block;color:#b3bfc1;margin-top:14px}#hunts a{margin:2px}
#hunts .note{font-size:14px;max-width:86ch;margin:12px 0 20px}.startlink{background:#804126}
@media(max-width:650px){#hunts summary{padding:12px 8px}#hunts summary span{grid-template-columns:42px 1fr auto;font-size:13px}
#hunts summary b{font-size:14px}#hunts summary i{grid-row:2;grid-column:2/4}#hunts summary em{grid-column:3;grid-row:1}#hunts .more{padding:0 8px 12px}
#hunts td,#hunts th{padding:4px}#hunts td:last-child{width:23%}nav{gap:4px;padding:8px 0}}
"""
def hunts():
    def area(a):
        n=vh.DISPLAY[a]
        return f'<a aria-label="Area {n}" href="#zone{n}">{n}</a>'
    out=['''<section id="hunts"><h2>Hunt routes</h2>
<p class="note">Open a hunt to see where your target can go. Select an area number to see the terrain and hunter exits. The first area is fixed. The odds show the default MH3U movement choices. A monster can choose differently based on its previous area, hunger or injuries.</p>''']
    for q,m in vh.QIDS.items():
        donor,name,start,meal,sleep,star=vh.H[m]
        title=escape(ex.NOTES[m][0])
        source='Definitive Edition' if m in vh.OWNERS else 'MHGU'
        out.append(f'''<details><summary><span>G★{star-10}<b>{name}</b><i>{title}</i><em>Area {vh.DISPLAY[start]}</em></span></summary>
<div class="more"><p>Quest {q} &nbsp; · &nbsp; {source} &nbsp; · &nbsp; 50 minutes &nbsp; · &nbsp; Hunt one {name}</p>
<table><thead><tr><th>Area</th><th>Usual next area</th><th>Activity</th></tr></thead><tbody>''')
        for a,cases in sorted(vh.transitions(m).items(),key=lambda it:vh.DISPLAY[it[0]]):
            roles=', '.join(role for zone,role in [(start,'Start'),(meal,'Feed'),(sleep,'Rest')] if zone==a)
            destinations=' &nbsp; '.join(f'<span style="white-space:nowrap">{area(z)} {w}%</span>' for w,z in sorted(cases[None],reverse=True))
            out.append(f'<tr><td>{area(a)}</td><td>{destinations}</td><td>{roles}</td></tr>')
        out.append('</tbody></table></div></details>')
    out.append('''<small>G★1 Harvest Tour · Take one Paw Pass Ticket from the blue box at camp and deliver it to the red box to finish. The tour and all 13 hunts use the Volcano location picture.</small>
<small>Qurupeco, Crimson Qurupeco, Great Wroggi and Steel Uragaan have no playable match in the supplied MHGU and Definitive Edition builds.</small>
</section><h2>Field map</h2><p class="note">These views use the packaged terrain and textures with simplified lighting. In-game brightness, particles and moving actors can differ.</p>''')
    return ''.join(out)
