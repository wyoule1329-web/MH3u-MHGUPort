"""Refresh the standalone v4 guide using the v5 overlay and unchanged v4 field carves."""
import sys
from lucent5 import *
def make(v4,guide,out):
    s=guide.read_text()
    def span(a,b,value):
        nonlocal s
        start=s.index(a)
        s=s[:start]+value+s[s.index(b,start):]
    s=s.replace('V4 hunt and forge','V5 hunt and forge').replace('V4</small>','V5</small>').replace('Hub G★4 &nbsp;', 'Hub G★4 &nbsp; · &nbsp; HR 13 and up &nbsp;')
    span('<section id="install">','<section id="camp">','''<section id="install"><details open><summary>Update your working v4 installation</summary>
<ol><li>Close the game and back up your mod folder and save.</li>
<li>Extract <code>Lucent-v5-update.zip</code> into the folder containing <code>MHGU Definitive Edition-MH3uPort</code>. Merge and replace all four matching files. The update has one file in <code>exefs</code> and three in <code>romfs</code>.</li>
<li>Use a single active mod folder. The quest and reward code must be installed together.</li>
<li>Check the conditions for <strong>The Invisible Predator</strong> on Hub G★4. Quest 11369 now requires <strong>HR 13 and up</strong>. Test the completion rewards and the head-wound subquest.</li></ol>
<p>For a fresh install, use <code>MH3U-Port-Lucent-v5.zip</code> on MHGU 1.4. It includes the complete MH3uPort build on Definitive Edition 6.0.1, including the v5 update.</p></details></section>
''')
    with zipfile.ZipFile(out/UPDATE) as overlay,zipfile.ZipFile(v4) as base:
        raw=overlay.read(ROOT+SUB)
        record=raw[256+RECORD:256+RECORD+468]
        hagi=next(b for n,t,b in arc(base.read(ROOT+NX+'arc/enemy/em037_02.arc')) if n.endswith('hagi_s4_em037_00'))
        rems={n.split('/')[-1]:b for n,t,b in arc(overlay.read(ROOT+QUEST)) if 'rem_' in n}
    def drops(data,p):
        lines=[]
        while data[p]!=255:
            chance,count,k=struct.unpack_from('<BBH',data,p)
            lines.append((k,count,chance))
            p+=4
        assert sum(a[2] for a in lines)==100
        return lines
    fields=[drops(hagi,26+4*j) for j in (0,hagi[8],hagi[14])]
    main=[]
    for k in SLOTS:
        b=rems[k]
        if b[9]:main.append([struct.unpack_from('<HBB',b,24+4*i) for i in range(b[9])])
    parts=[]
    p=42
    for c in record[24:28]:
        parts.append(drops(record,p))
        p+=4*(c+1)
    def rate(k,pool):
        d={}
        for it,n,chance in pool:
            if it==k:d[n]=d.get(n,0)+chance
        return '<br>'.join(str(p)+'%'+(' ×'+str(n) if n>1 else '') for n,p in sorted(d.items())) or '—'
    def table(titles,groups):
        names=['L.Narga Shard','L.Narga Dapples','L.Narga Razor','Hvy L.Narga Fang','L.Narg Tailspear','Cloudy Moonshard']
        headers=''.join('<th>'+x+'</th>' for x in titles)
        rows=''
        for k in sorted(MATERIALS):
            rows+='<tr><th>'+names[k-SH]+'</th>'+''.join('<td>'+rate(k,pool)+'</td>' for pool in groups)+'</tr>'
        return '<div class="scroll"><table><thead><tr><th>Material</th>'+headers+'</tr></thead><tbody>'+rows+'</tbody></table></div>'
    span('<section id="drops">','<section id="smithy">','''<section id="drops"><h2>Lucent materials</h2>
<p>All quest item rolls, including captures and part breaks, now draw from Lucent materials. Zenny, points and equipment recipes remain unchanged. Percentages below are weights per random roll. A multiplier gives the quantity for that outcome.</p>
<h3>Quest rewards</h3><p>Row A starts with a Shard and row B with Dapples. The subquest for wounding the head starts with a Heavy Fang. The bonus row rolls separately.</p>'''+table(['Main A','Main B','Bonus','Subquest'],main)+'''
<h3 style="margin-top:26px">Capture and part breaks</h3><p>These rewards apply only to Lucent in this quest. The head break roll is separate from the head-wound subquest.</p>'''+table(['Capture','Wing','Head','Tail'],parts)+'''
<h3 style="margin-top:26px">Field carves and pickups</h3><p>These retain v4 rates. The other field drops are Nargacuga Mantles, Nargacuga Lashes and Large Wyvern Tears.</p>'''+table(['Body','Tail','Shiny'],fields)+'</section>\n')
    span('<section id="undo">','<script>','''<section id="undo"><h2>Returning to v4</h2><p>Close MHGU and merge <code>Lucent-v4-rollback.zip</code> over the same installation. Replace all four files. V4 and v5 share the same item and gear IDs.</p></section>
<footer>The update passed offline checks for the HR requirement, quest links, reward tables and simulated capture and part-break lookups. In-game joining and results still need a playtest.</footer>\n''')
    assert 'Lucent-v4-update' not in s and 'Lucent-v5-update' in s and 'HR 13' in s
    (out/'Lucent-v5-guide.html').write_text(s)
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
