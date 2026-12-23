from pathlib import Path
p=Path('Sandy-Plains-v2/src/guide.template')
s=p.read_text().replace('G★1 Field Guide','G★1 Field Guide · v2').replace('Hunters’ Pub · G★1','Hunters’ Pub · G★1 · v2')
s=s[:s.index('<h2>Install')]+'''<h2>Update your existing mod</h2>
<ol><li>Close MHGU and back up the working mod folder.</li><li>Extract <code>Sandy-Plains-G1-v2-update.zip</code> into the directory containing <code>MHGU Definitive Edition-MH3uPort</code>. Merge that folder and replace matching files. Keep one copy enabled. This update works over the first Sandy Plains build or the full Lucent v5 mod.</li><li>At the Hunters’ Pub G★1 board, look for <strong>Harvest Tour: Sandy Plains</strong> immediately after the Tundra tour. Quest 11199 still unlocks with the G★1 Desert tour. The blue box has four maps, four Paw Pass Tickets and four stacks of two Cool Drinks at the start.</li></ol>
<h2>Finding the Area 3 exits</h2>
<p>From camp, head through Areas 1 and 2 into 3. Follow the right-hand passage on the map to return to Area 2, or follow the northern path to Area 4. These are offline views looking out of Area 3.</p>
<div class="views" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr))"><figure><img src="@pic3to2@" alt="Narrow uphill path with rocks on both sides"><figcaption>3 → 2 · East, up the rocky passage</figcaption></figure><figure><img src="@pic3to4@" alt="Open track between the fallen tree and the overhang"><figcaption>3 → 4 · North, past the fallen tree</figcaption></figure></div>
''' + s[s.index('<h2>Routes'):]
s=s.replace('The Area 10 sand drop has a smaller trigger near its lip, and the return from 11 to 7 lands on the upper ledge.', 'Exit triggers now follow the elevation at each approach. The Area 10 sand drop starts at its lip. The return from 11 to 7 lands on clear ground east of the ruin. The update restores 116 additional scenery models, lowers bright terrain highlights and reduces bloom. Breakable props are shown intact and remain static.').replace('and breakable scenery are outside','and destructible objects are outside')
s=s.replace('Close the game. Restore the folder you backed up, or merge', 'Close the game and restore the folder you backed up. To return to the first Sandy Plains release, extract <code>Sandy-Plains-G1-update.zip</code> over v2 and replace matching files. To remove Sandy Plains and return to Lucent v5 instead, merge')
s=s.replace('show(0)','show(3)')
p.write_text(s)
p=p.with_name('guide.py')
p.write_text(p.read_text().replace("'a','04','07','11'","'a','04','07','11','3to2','3to4'").replace('Sandy-Plains-G1-guide.html','Sandy-Plains-G1-v2-guide.html'))
p=p.with_name('BUILD.md')
s=p.read_text().replace('G★1 update','G★1 update v2',1).replace('four included offline scene renders in scratch/sp.', 'six included offline scene renders in scratch/sp2.')
s=s.replace('The port uses the upper surface and moves the hunter away from the adjacent wall.', 'The new arrival uses the open floor on the east side of the restored wall.').replace('Reachability is a graph test and cannot establish that every wall opening is traversable.', 'The tests trace five straight approaches at each exit using the collision floor, wall distance and trigger bounds. These samples do not exercise the GU movement code.')
s=s.replace('## Data and design choices','''## Changes since v1

Merge the update over the existing mod. To restore Sandy Plains v1, merge the original Sandy-Plains-G1-update.zip. It has the identical set of 117 paths.

- Quest 11199 keeps its save index. The module adds its record on the same board pass as 11198 (Tundra). The simulator runs that pass with the real quest records and stubs for GU data lookup and insertion.
- Source object tracks in sdl.py supply initial positions, rotations and scales. scene.py merges 116 additional models into the 12 static rooms. Shared source models get distinct material names. The original animation controllers remain inactive.
- The outdoor lighting tracks and bloom gain are lower. The mesh converter compresses bright foreground colors, leaves alpha intact on transparent materials and separates the distant sky from the mountains.
- fields.py adjusts the GU trigger cylinders for the walkable approaches, including both exits in Area 3. The player map uses the revised positions for its exit labels.

## Data and design choices''')
p.write_text(s)
