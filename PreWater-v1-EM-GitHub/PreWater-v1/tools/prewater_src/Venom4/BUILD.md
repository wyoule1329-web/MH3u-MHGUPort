# Rebuild Venom Hunts V4

Run the following from the original project root with Python 3.12 and the packages in Venom4/src/requirements.txt. The V4 source kit depends on the same extracted inputs as V3. Keep VenomHuntsV3.zip, CoastalVolcanoV7.zip, SandyPlainsV8.zip, Lucent-v5/build/MH3U-Port-Lucent-v5.zip, the converted Coastal Volcano intermediates and the original scratch trees available. The new native references are scratch/gu/nativeNX/loc/arc/npc/qnpc_camp.arc and scratch/gu/nativeNX/arc/stage/m08d/a00.arc. Rebuilding writes the V4 files in the project root.

```sh
mkdir -p Venom4/build
python Venom4/src/v4.py > Venom4/build/build.log
python Venom4/src/check4.py > Venom4/build/check.log
python Venom4/src/proof4.py camp
python Venom4/src/proof4.py sheet
```

The two preview commands need EGL and DejaVu Sans. The checks run against the ZIP read back from disk. Source files retained from previous versions provide imports for these four commands. Older release scripts target earlier filenames.

## Implementation

* v4.py retags the root of affected lower-body rigs from 13 to 0 and reverses the corresponding remap entries. Skinning weights, palette indices, mesh geometry and inverse binds stay intact.
* creatures.py maps MH3U throat groups 2 and 4 to the host’s normal and broken groups 1 and 11. v4.py imports MH3U head and sac contact volumes while retaining GU part indices and controller flags. The stock Purple Ludroth host break tables and Misty Peaks navigation already match the intended behavior.
* The camp uses the MHGU Volcano tent cutout pass for three box meshes. The old Dunes camera-facing object has draw and movement disabled. The item-return cat uses a separate path in the Coastal Volcano common archive. The new selector checks the original resource path hash, resource type and quest before looking up that path. It falls back to the previous handler when unavailable. The shared Dunes route is untouched.
* check4.py runs archive, armor, break-state and camp checks plus the previous ARM and route regression tests. The courier test uses a simulated file table and resource manager. A live game is needed to confirm the lookup path, NPC facing, interactions and rendering during motion.
