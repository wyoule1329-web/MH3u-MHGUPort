from pathlib import Path
d=Path('Coastal-Volcano-v3/src')
f=d/'BUILD.md';s=f.read_text()
s=s.replace('Coastal Volcano V2','Coastal Volcano V3').replace('exact V2 installation','exact V3 installation').replace('CoastalVolcanoV2','CoastalVolcanoV3').replace('CoastalVolcanoV1','CoastalVolcanoV2').replace('verify against V1','verify against V2')
i=s.index('This is an update');j=s.index('The G★1 board')
s=s[:i]+"""Close the game and back up the mod folder and save. Choose one installation method.

- **Upgrading from V2** — Extract `CoastalVolcanoV3-Patch.zip` into the parent of the existing `MHGU Definitive Edition-MH3uPort` folder. Merge and replace all four files. The patch updates the mod executable, two rooms and the stage particle colors.
- **Installing over Sandy Plains V8, Coastal Volcano V1 or V2** — Extract `CoastalVolcanoV3.zip` the same way. It contains the complete 116-file Coastal Volcano update for the Lucent V5 and Sandy Plains V8 mod. For smaller downloads, extract all four numbered parts into that location.

Avoid nesting the mod folder inside a second copy. The patch and full download both produce the same V3 files when applied to V2. If another mod has since replaced `exefs/subsdk1`, restore the matching base before using this update. To roll back one version, restore the V2 backup.

"""+s[j:]
i=s.index('## Lava and the Area 9 exit')
s=s[:i]+"""## Changes since V2

### Uroktor

In quest 11197, the mod selects the molten group of Uroktor's native ground effects in Areas 7 and 10. These include the common ground contacts for digging, so other Uroktor movements that reuse the same contacts can also throw embers. The selector runs in the existing Definitive Edition common effect handler and passes control back to that handler. The original monster files stay intact. No player collision or hazard flag changes. The two rooms also use their GU Volcano particle colors.

The Uroktor archive has 19 motion entries that use its common ground effects. Its six common motion records reference three emitters, cm202_001, cm202_004 and cm202_006. Each has a lava group with mask 8. The request uses 9 to allow that group plus any common elements. The tests run the installed handler with emulated monster and quest state and check the selected mask against the supplied native resources. The exact timing and final in-game playback still require a live check.

### Area 7

The original lamps overlapped across the trail. V3 reduces their reach, lowers them closer to the banks, removes the orange sheets and balances the ambient and baked rock colors. The pool animation remains. Each of the other six volcanic rooms retains the V2 lighting schedule.

### Camp

The large animated lava sheets behind the supply box have been removed. The original Wii U summit, ridges, shoreline and sea use a revised distance fit for GU. The ash sky uses the camp cloud texture mapped to a dome. This approximates the Wii U background within the available draw distance. The tent, bed and boxes remain in place.

"""+s[i:]
s=s.replace('The new materials come from', 'The V2 lava materials come from').replace('The center of the Area 9 exit moved','In V2 the center of the Area 9 exit moved')
s=s.replace('and `arc/stage/m08d/a09.arc`.', '`arc/stage/m08d/a09.arc`, `arc/stage/m08d/m08d.arc` and `arc/enemy/ems040_00.arc`.').replace('scratch/cv2/cache','scratch/cv3/cache')
s=s.replace('python src/edges.py','python src/burrowcheck.py build/CoastalVolcanoV3.zip\npython src/edges.py').replace('python src/lavacheck.py','python src/upgrade.py build CoastalVolcanoV2.zip\npython src/lavacheck.py')
s=s.replace('## What to try first','''## What to try first

- Watch Uroktor dive and surface in Areas 7 and 10. Look for orange particles at contact, then check the color of the path between the pools in Area 7.
- Turn toward the blue chest at camp, then lift the camera toward the summit and pan across the shoreline.''')
f.write_text(s)
