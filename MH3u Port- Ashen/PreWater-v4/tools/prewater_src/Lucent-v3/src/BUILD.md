# Lucent v3 build kit

Use Python 3.12 with assertions enabled. Run the following in the source directory, with the five path arguments replaced by your local paths. The script reads the source files and writes a new v3 release in the output directory. Use an empty output directory.

```sh
python -m pip install -r requirements.txt
python -u make3.py /path/to/MH3U-Port-Lucent-v2.zip /path/to/nativeNX /path/to/nativeCafe /path/to/output /path/to/MH3U-Port-fixed.zip
```

The first ZIP is the complete working v2 build, verified by SHA-256 in make3.py. The last is the pre-Lucent corrected project used to compare the registered quests. The game data and compiled base module remain external inputs. This kit contains the scripts for the update. Some files also include earlier helper entry points. Use make3.py to build v3.

| Source | Required files |
|---|---|
| MHGU nativeNX | `loc/arc/resident.arc`, `eng/arc/resident_eng.arc`, `arc/facility/blacksmith.arc` |
| MH3U nativeCafe | `arc/stage/m25/m25.arc`, `arc/stage/m25/m25a00.arc`, `arc/stage/m25/m25a01.arc`, `arc/ID/map/ID_map_21.arc`, `arc/ID/ID_res_LANG.arc` for eng, fre, ger, ita and spa |

The optional guide generator reads the completed update and two offline renders in PNG format.

```sh
python guide.py /path/to/output /path/to/nativeNX /path/to/camp.png /path/to/arena.png
```

## What changed

- tower.py imports the 3U camp and its collision, moves the supply point and GU transfer trigger, and updates all seven local camp map images. It filters out the non-rendered dummy mesh. The spawn is near the center of the Wii U terrace. The exit points toward the physical opening in the southern parapet. The start orientation, trigger dimensions, GU wall attributes and camera setup are adaptations.
- The stage now includes the source mist meshes. It converts three Wii U textures to GU BC3 and reuses GU's animated background material for 19 mist materials with source animation periods. The remaining mist material is static. The original animated shader is approximated by GU UV scroll and distance fog.
- forge.py appends items 3258 through 3263 and armor series 1398 and 1399, plus 18 weapons across 11 classes. The tables are appended to the final project data package, tundra.bin. Its prior labels and the Tundra hunt are preserved. Both the existing IPS32 bounds and the module's three obtained-item checks increase by six. Do not mix these files between versions.
- Equipment uses GU Nargacuga X and Hidden line models. The initial armor dye is pale. The names and descriptions come from the five MH3U localization banks, with English fallback for the two Chinese slots. Skill assignments, attack, defense, status, upgrade costs and reward weights use GU adaptations. Weapons without a direct forge option in 3U can be forged here. The smithy uses existing GU scraps and armor spheres. The original 3U body and tail probabilities are retained. Quest-specific rewards cover all six materials. Capture and ordinary part-break rewards retain their GU tables to avoid altering regular Nargacuga.
- The file overlay changes only 15 v2 paths. The rollback puts the original bytes back in all 15. Back up saves separately before playing with new IDs.

## Verification

test3.py checks the binary table append sequence using the data order of the supplied module and the original game counts. It validates recipes, upgrade links, loot and new label counts. It verifies the physical path from spawn to the pickup and exit and compares the new terrain against the visible model. test_tower.py checks the arena, including wall and projectile collision and hunter and boss arrival positions. test_runtime.py executes the module's selected ARM handlers with Unicorn and simulated GU objects. It checks quest routing, unlock logic, names, HUD and cloak handling. The build also reads back the update, rollback and full ZIP and compares every uncompressed entry.

These tests cannot verify drawing, game heap usage, crafting, saving, quest loading or multiplayer in MHGU. Back up the save and test in single player. Check the quest start, supplies, exit, mist from several viewing angles, carves and subquest. Try forging and equipping both armor classes and upgrading one Eclipse weapon. Reload a test save with the same version active before using it for regular play. If rolling back to v2, restore the pre-v3 save.

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The project retains its original credits and license. The included emc.py, mod.py, sbc.py, tex.py and arcpack.py come from [MHGU Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. The project module and tools informed the stage, item bounds and forge table layouts. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools are provided under GPLv3 with the included LICENSE. Input game materials remain the property of their respective owners.
