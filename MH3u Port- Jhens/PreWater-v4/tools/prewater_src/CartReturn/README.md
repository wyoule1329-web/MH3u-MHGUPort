# Camp Returns V5

## Install

Close MHGU and back up your V4 mod folder. Extract CampReturns-V5.zip into the folder containing `MHGU Definitive Edition-MH3uPort`. Merge the folders and replace the four matching files. Keep the rest of your V4 installation. This update requires the existing port with Lucent V5, Sandy Plains V8, Coastal Volcano V7 and Venom Hunts V4.

CampReturns-RestoreV4.zip restores those four original files. If you made local edits to the camp archives, use your own backup to restore them.

## Optional small download

If the full update won't save, extract the tools ZIP. With Python 3 installed, run `python local_builder.py` from the extracted folder and enter the path to your V4 mod folder containing romfs. On Windows you can also run `py local_builder.py`. The script reads the four matching V4 files, checks the input and output hashes and creates CampReturns-V5-local.zip alongside the script. Install that ZIP as described above. The builder leaves the live mod folder alone. Both the script and camp_changes.json are required.

## Changes and checks

Camp placement now follows the MH3U day and night area references for Tundra, Tower 3, Sandy Plains and Coastal Volcano. Tower 3 uses the camp origin shift from the previous port. Placement follows each converted floor. Tundra turns from 110° to 100° to gain clearance at the wall. Because the camp arrival is shared with quest starts, your initial position or facing can also change. Normal area arrivals, exits, both boxes and the V4 courier route are unchanged.

The route diagram shows a conservative straight-line test using the MHGU qnpc002 run clip. It covers one cycle behind each placement and two ahead. The clearance check uses the model's bounding radius, three wall cross-sections and five ground tracks. Distances to boxes are measured from the center line to their interaction markers. These are offline checks. The game controls the live animation timing and turns.

To playtest, faint once on a quest that allows more than one faint in each map. Watch the cart from entry until the cats leave. Check where the hunter lands and that you can recover, use the boxes and leave camp. Tower 3 can be checked in the Lucent hunt.

## Reproduce from the original workspace

The scripts in CartReturn use the installed Venom4/src modules and original reference files, including scratch/3u.elf, the original game archives, the prior stage ZIPs and the V3 and V4 releases. Use Python 3.12 and the Venom4 dependencies. These commands recreate the update and restore archives in the project root.

```sh
export PYTHONPATH="$PWD/Venom4/src"
python CartReturn/return5.py
python CartReturn/checkreturn.py
python CartReturn/guide.py
```

The local builder needs only Python 3 and your installed V4 files.
