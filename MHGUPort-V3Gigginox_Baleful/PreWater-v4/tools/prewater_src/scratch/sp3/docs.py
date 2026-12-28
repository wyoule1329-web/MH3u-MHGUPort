from pathlib import Path
p=Path('Sandy-Plains-v3/src/guide.py')
s=p.read_text()
s=s[:s.index("        mobs=''")]+"""        from collections import Counter
        placed=Counter(dict(tour.SPECIES.values())[e[0]] for e in tour.wildlife().get(a,[]))
        mobs=' · '.join(f'{name} × {total}' for name,total in placed.items()) or 'No small monsters placed'
        if i in (8,9,10):mobs+=' · Hot area, bring a Cool Drink'
"""+s[s.index('        edges=sorted'):]
s=s.replace("['a','04','07','11','3to2','3to4']","['a','04','07','11','3to2','3to4','lake','05','10']").replace('Sandy-Plains-G1-v3-guide.html','SandyPlainsV3-Guide.html')
p.write_text(s)
p=p.with_name('guide.template')
s=p.read_text().replace('v2','v3')
s=s[:s.index('<ol>')]+'''<ol><li>Close MHGU and back up <code>MHGU Definitive Edition-MH3uPort</code>.</li><li>Extract <code>SandyPlainsV3.zip</code> into the directory containing that folder. If using the three smaller downloads instead, extract <strong>each</strong> into that same directory. Merge matching folders and replace files. Keep one copy of the mod enabled.</li><li>On the Hunters’ Pub G★1 board, choose <strong>Harvest Tour: Sandy Plains</strong> after Tundra. The blue box has four maps, four Paw Pass Tickets and four stacks of two Cool Drinks at the start.</li></ol>
<h2>What to look for in v3</h2>
<p>Take a Cool Drink from camp before heading into <strong>Areas 8, 9 and 10</strong>. These sand zones use the same heat setting as daytime Dunes. Check for Felynes in 8, Delex in 9 and Rhenoplos in 10. Tundra already has cold and very cold zones, so this update leaves its climate alone.</p>
<div class="views"><figure><img src="@piclake@" alt="Distant shoreline beneath hills"><figcaption>Area 1 · Lake and hills</figcaption></figure><figure><img src="@pic05@" alt="Sandy floor near the bone piles"><figcaption>Area 5 · Bone piles</figcaption></figure><figure><img src="@pic10@" alt="Open cavern in Area 11"><figcaption>Area 11 · Underground passage</figcaption></figure></div>
<p class="note">These are offline geometry previews. Game lighting and gathering objects are rendered separately. The Area 1 horizon is a static view rendered from the original Wii U landscape. The trees and slopes close to the player remain three-dimensional.</p>
''' + s[s.index('<h2>Finding'):]
s=s.replace('Choose an area to see exits, small monsters and gathering odds.', 'Choose an area to see its exits, wildlife and gathering odds. Counts show spawn points. Some monsters can respawn.').replace('show(3)','show(9)')
s=s.replace('The update restores 116 additional scenery models, lowers bright terrain highlights and reduces bloom.', 'The update keeps the restored scenery, turns off bloom, lowers bright terrain highlights and removes the Dunes rocks that appeared above the floor.')
s=s.replace('MH3U quest 11603 names Jaggi and Altaroth. Their counts and positions are custom.', 'The first population in MH3U quest 11603 supplies 31 spawn points across nine species. Ground spawns follow the ported floor. Bnahabra keep their original flight heights. Delex uses the existing Definitive Edition port, built for a different desert quest. Its behavior here still needs an in-game test.')
s=s[:s.index('<details><summary>Restore')]+'''<details><summary>Restore your previous build</summary><p>Close the game and restore the folder you backed up. To return to Sandy Plains v2, extract <code>SandyPlainsV2.zip</code> or all three original v2 parts over the mod and replace matching files.</p></details>
'''+s[s.index('<script>'):]
p.write_text(s)
p=p.with_name('BUILD.md')
s=p.read_text().replace('update v2','update v3').replace('six included offline scene renders in scratch/sp2.', 'nine included offline scene renders in scratch/sp3. The lake renderer uses ModernGL with headless EGL, including Mesa software rendering.').replace('quest/us/q_11603.quest','quest/btl/q_11603.quest_btl`, `quest/us/q_11603.quest')
s=s.replace('The MH3U G-rank tour lists Jaggi and Altaroth at bytes −442 and −441. The 26 spawns have hand-placed coordinates on collision surfaces. Their original per-area numbers and positions could not be verified.', 'The MH3U board lists Jaggi and Altaroth. The first small-monster population in the BDTQ file has 33 records. Two are rock props, leaving 31 animal spawns. The base includes the Delex registry, model and behavior. Tests here do not determine how this port swims on the new map.')
s=s[:s.index('## Changes since v1')]+'''## Changes since v2

The full ZIP contains all 117 paths for a merge over v2 or the full Lucent v5 build. The separate ZIPs are disjoint subsets of the same files. Return to v2 by reinstalling its full ZIP or three parts. The activation module, quest ID, board order, collisions, routes and gathering are unchanged.

- Use the first MH3U battle set in quest/btl/q_11603.quest_btl. The conversion keeps horizontal positions, facing, group states and counts with 255 translated to GU's respawn value of 99. Only grounded spawns are projected onto GU's floor.
- The area table at 0xfa9620 identifies the three daytime heat records at byte 52. Their internal slots 6 through 8 correspond to display areas 8 through 10. The GU map record stores temperature at byte 10 of each 20-byte row. Existing Tundra map m38 contains cold states 3 and 4 and is untouched.
- climate.py parks the Dunes breakable controllers below the map and disables their meshes while keeping the resource paths. It suppresses bloom, sun glare and bright bone materials. The three hot rooms retain native heat shimmer.
- horizon.py renders the far mountains and water from the Cafe models at their original coordinates. The distant panorama has fixed parallax. Normal offsets separate transparent terrain details from the ground in scene.py.

## Existing v2 features

'''+s[s.index('- Quest 11199 keeps'):]
s=s.replace('scene.py merges 116 additional models into the 12 static rooms.', 'scene.py merges auxiliary models into the 12 rooms and the Area 1 panorama.').replace('The outdoor lighting tracks and bloom gain are lower.', 'Outdoor light gains are reduced.').replace('The background uses a generated gradient dome.', 'Other rooms use a gradient behind their own landscape and cloud geometry.')
p.write_text(s)
p=p.with_name('requirements.txt')
if 'moderngl' not in p.read_text():p.write_text(p.read_text().rstrip()+'\nmoderngl==5.13.0\n')
