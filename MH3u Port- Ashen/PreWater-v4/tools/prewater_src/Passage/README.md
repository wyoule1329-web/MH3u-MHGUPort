# PreWater v1 • Sandy Plains and Coastal Volcano

This is an optional build tool for the four-file update. To play, use the combined update or the three smaller downloads. The original project, saves and install archive are unchanged.

## Installing the update

1. Close MHGU. Back up the active mod folder.
2. Extract `PreWater-Passage.zip` into the directory containing `MHGU Definitive Edition-MH3u NoSwim`. Alternatively, extract all three numbered ZIPs there. Merge folders and replace the four matching files. If the mod folder has a different name, merge the enclosed `exefs` and `romfs` into that existing folder.
3. Keep only one copy of the mod enabled. This update targets the supplied PreWater v1 build. The module replaces the previous `subsdk1`, so separate custom module builds need to be merged before using them together.

To undo, restore your backup. The provided `Restore-PreWater-v1.zip` restores the four stock PreWater v1 files. It cannot recover other local edits.

## Rebuilding

The standalone script uses the archived build helpers in the existing PreWater project. It reads the import lock and the original module and map files. It creates a new output directory and leaves the input tree untouched. Keep `routes.json` beside `build_update.py`.

Use Python 3.11 or later with the packages in `requirements.txt`. In this folder, run either command with the appropriate local paths.

With an imported project, run

```sh
python build_update.py /path/to/PreWater-v1 ./new-build
```

With a source checkout and separate private inputs, run

```sh
python build_update.py /path/to/PreWater-v1 ./new-build --input /path/to/PreWater-v1-EM-Private.zip
```

The second form also accepts the original install ZIP or the original installed mod folder. Each input must match the v1 lock. The script emits the combined ZIP, all three split ZIPs and a restore ZIP. Keep generated archives private. The script and route coordinates can be maintained separately from the game files. The build uses zlib, so compressed bytes may vary across platforms.

## Route data

`routes.json` is keyed by map, origin and destination using internal area numbers. Each entry holds the original waypoint index, the approach point and the outer point. Both points are in XYZ order. Departure and arrival use opposite headings. Sandy Plains internal 8 and 10 correspond to displayed Areas 10 and 11. Coastal Volcano uses its own numbering.

The builder adds links to the existing navigation graph and rebuilds node distances and spatial indexing. The module uses the existing quest, monster and route checks. When a species has the required scripts, it can walk to the approach before taking off or burrowing. Rust uses its native dig on the cave connection in either direction. An expired approach timer asks the game to plan a path again. The existing area stay timers, player exits, gathering and quest definitions are preserved.

Sandy Plains Area 3 uses paired shallow-mud and water-contact properties. The mud surface, floating debris, ripples and scum use separate animation tracks. Barroth patrol and waypoint heights follow the bed.

## Verification and playtest

The offline checks covered the 32 target hunts listed in `Hunts.csv`. The 428 directed moves include repeated crossings in different hunts. There are 84 distinct directional lanes, including 32 monster-only lanes. The checks walked normal, feeding and resting choices, verified 558 positive timer fields, checked 747 waypoint links and compared the serialized approaches to sampled collision and scenery. All 56 contact-triangle centers have lower mud beneath them. All four material tracks were checked after packing.

The movement tests executed the updated ARM routines with simulated actors, supplied movement records and representative records for some species. External engine calls, including the path planner, were simulated. These tests check the branch and data choices. In-game pathfinding, body clearance, animation playback and water effects still need a live playtest.

Check Rust Duramboros during the G4 Sandy Plains hunt, especially its retreat from Area 10 to 11 and its return. Follow a flying monster through an exit on each map and check a ground walker near the intact breakable obstacles. In Sandy Plains Area 3, walk from a dry bank into the muddy water, stop, roll, and check the foot height and splash response.
