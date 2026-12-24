# PreWater Phase 2

This page describes a historical update. Use the [Phase 2e guide](../../../notes/prewater-v3.md) for the current installation and the combined rebuild.

## Install on V2

Close MHGU and back up the active mod folder. Extract **PreWater-Phase2.zip** into the directory containing `MHGU Definitive Edition-MH3u NoSwim`. Merge and replace matching files. If you renamed your mod, copy the enclosed `romfs` and `exefs` into your existing mod folder. Keep one copy enabled.

For smaller downloads, extract all three numbered ZIPs into that same location. They contain the same 117 files as the combined download. Part 1 includes the quest, monster and icon changes, including the small Wroggi code that both map packages use. Parts 2 and 3 hold the campsite changes.

This patch replaces the V2 `subsdk1`. Any separate custom changes to that file need to be merged first. The original V2 IPS stays in place. To undo the update, restore your backed-up folder or re-extract your complete V2 ZIP over the same paths.

## What changed

- Sandy Plains and Coastal Volcano each had one fixed scene camera inherited from the Dunes base camp. Its trigger list is now empty. The camera collision, cart path, boxes, NPCs and exits are unchanged.
- The Monster Log record screen checks the quest and monster before choosing a host portrait. The patch handles result callers and both versions of the result UI's virtual function table. Great Wroggi accounts for the slot assigned to Great Baggi. Great Baggi now uses its own portrait in the HD and SD atlases. Definitive's intentional question mark for Gogmazios stays in place.
- The 13 regular Coastal Volcano hunts and Steel Uragaan use the same small Wroggi spawns as Great Wroggi and the Harvest Tour. The actor, name and tally handlers recognize all 16 quests. All seven languages include matching small-monster lists inside the quest archives and in the loose text files.

## Check in game

1. Enter both camps, cross the clearing by the boxes and walk around the tent. Rotate the camera, leave and return, then try a cart return.
2. On a new record, compare Lucent and Green Nargacuga with regular Nargacuga. Check Great Wroggi and Great Baggi on separate hunts. The Monster Log should keep each name and size paired with its own icon.
3. Check a regular Coastal Volcano hunt and A Stench of Steel. Small Wroggi should appear at the original spawn points. Confirm Ioprey still appears on unrelated maps where it belongs.

## Rebuild

Use Python 3.12 with this PreWater-v3 source directory and the unpatched V2 mod ZIP. The output directory must be new. Run from this directory.

```sh
python -m pip install -r requirements.txt
python package.py "/path/to/PreWater-v3" "/path/to/MHGU Definitive Edition-MH3uV2.zip" "./output"
```

The builder checks its private inputs against the V2 lock and writes the combined update, three parts, an optional V2 restore ZIP, a file manifest and a roster report. The source package contains no game archives. The original checkout, private ZIP and save files are never modified.

The offline tests execute the mod's ARM code in Unicorn with simulated GU services, including the ID lookup and graphics resources. Monster-Log.csv lists all added entries with size data. The tests cover both icon paths, slot leases, independent counts, quests, camera records and archive contents. They cannot establish the precise caller at every point in the running game or verify screen appearance and camera motion.
