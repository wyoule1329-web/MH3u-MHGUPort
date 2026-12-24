from pathlib import Path
base=Path('Lucent-v4/src')
p=base/'guide.py'
s=p.read_text().replace('a built update','a full build').replace('two offline','four offline').replace('def make(out,gu,camppic,arenapic):','def make(out,gu,camppic,arenapic,tail3,tail4):').replace("out/'Lucent-v3-update.zip'","out/'MH3U-Port-Lucent-v4.zip'").replace("('DROPS',table)","('OLDTAIL',image(tail3)),('NEWTAIL',image(tail4)),('DROPS',table)").replace('Lucent-v3-guide.html','Lucent-v4-guide.html')
p.write_text(s)
p=base/'guide.template'
s=p.read_text().replace('V3','V4').replace('v3','v4').replace('v2','v3')
s=s.replace('V4 adds new item and equipment IDs to your save.', 'V4 keeps the same item and equipment IDs as v3.')
s=s.replace('replace all 15 matching files, including both files under <code>exefs</code>.','replace the four matching files under <code>romfs</code>. V4 leaves your working v3 <code>exefs</code> in place.')
s=s.replace('Test the exit, hunt Lucent, then check the smithy with your new carves and rewards.', 'Check the camp, look around the sky and inspect the tail after a break or cut. The original v3 smithy progression stays in place.')
a=s.index('<section id="camp">')
b=s.index('<section id="drops">')
s=s[:a]+'''<section id="camp"><h2>Starting area and arena</h2><div class="camp"><figure><img src="@@CAMP@@" alt="Tower camp showing the blue and red boxes in front of the tent"><figcaption>All pictures in this guide are offline renders of mod assets. In-game lighting, effects and camera position can differ.</figcaption></figure>
<div><p>Look west for the tent and bed, the blue supply box and the red delivery box. The camp uses GU furniture on the original Wii U Tower terrace. The chest contents depend on quest rules.</p>
<p>Turn toward the narrow gap in the southern parapet to enter the arena. The player spawn and arena exit are in the same places as v3.</p>
<p>Both areas use a continuous sky made from the MH3U stars, clouds and moon. The arena uses the original ground haze and a second thin layer drifting over the floor.</p></div></div></section>
<section><h2>Alternate tail scales</h2><p>GU reads a separate part of the texture when the tail changes state. V4 fills the missing scales using the matching GU pattern tinted for Lucent. The combat logic and detached tail model are unchanged.</p>
<div class="camp"><figure><img src="@@OLDTAIL@@" alt="Tail showing missing black strips"><figcaption>V3 · The alternate scale areas were black.</figcaption></figure><figure><img src="@@NEWTAIL@@" alt="Tail with a continuous scale texture"><figcaption>V4 · The same mesh now shows the worn scales.</figcaption></figure></div></section>
'''+s[b:]
a=s.index('<section id="undo">')
b=s.index('</main>',a)
s=s[:a]+'''<section id="undo"><h2>Returning to v3</h2><p>Close MHGU. Extract <code>Lucent-v3-rollback.zip</code> over the active installation and replace the same four files. The rollback restores the v3 assets and leaves your save alone.</p></section>
<footer>The player confirmed v3 armor and materials. V4 passed offline checks for texture coverage, geometry, collision paths, mist and package contents. Its visuals and interaction prompts still need an in-game playtest.</footer>
'''+s[b:]
p.write_text(s)
