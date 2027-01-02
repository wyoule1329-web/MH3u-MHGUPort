# Coastal Volcano V7

## Updating from Coastal Volcano V6

1. Close MHGU and back up your mod folder.
2. Extract `CoastalVolcanoV7-Patch.zip` into the folder containing `MHGU Definitive Edition-MH3uPort`. Merge folders and replace the three files when prompted.
3. Start a fresh quest. Volvidon in **The Rolling Furnace** and Brachydios in **A Short Fuse** both start in Area 5.

To return from V7 to V6, extract the included `RestoreCoastalV6.zip` the same way. Only use it over this version. The tools and guide belong outside the mod folder.

For earlier Coastal Volcano versions, extract the full `CoastalVolcanoV7.zip` over your existing project with Lucent V5 and Sandy Plains V8. The four numbered ZIPs together install the same files as the full ZIP. Extract all four to the same destination before starting the game.

## Area 5

The two rock formations use the six MH3U meshes in their original positions. Each formation has its own break controller and wall collision. The three pieces in one formation disappear together. Both use the MHGU Dunes pillar break animation and the same break value of 100 used for the Sandy Plains mounds. This is an adaptation of the GU behavior. The exact damage required in a live hunt remains unconfirmed.

Volvidon, Uragaan, Agnaktor, Brachydios, Stygian Zinogre, Deviljho and Savage Deviljho now use patrols that clear both formations while they stand. The route stays clear even after a formation falls. The destination choices, timer settings, starting locations, gathering tables, small monster spawns and hunter transitions are unchanged.

## Checking a hunt

Watch the monster travel around the pillars before engaging it. Draw an attack toward one formation. Walk across the cleared spot, check that the other formation still blocks movement, then repeat for the other one. Leave and return to Area 5. The offline field guide has switches to see the four expected end states.

The packaged data passed checks on 47 patrol legs, 59 two-way links, four exit approaches and all four combinations of intact and cleared collision. Checks also covered 174 directed moves and 213 timer values across all 13 hunts. The updated room retains all six rock meshes and 71 static meshes. Installing the three V7 files over V6 and applying the rollback each reproduced the target installation byte for byte.

These tests use the packaged data, simplified rendering and simulated mod handlers. They cannot confirm live impacts, animation timing, pursuit behavior, multiplayer synchronization or how the game retains a broken formation after re-entry.


## Finding the hunts

The G★1 Harvest Tour still offers four Paw Pass Tickets and eight Cool Drinks in the blue supply box. Deliver one ticket to the red box to finish. Each new quest has one large target, a 50-minute limit and Cool Drinks. The quests use their G-rank board's normal progression. The numbers below are the ones on the in-game map.

| G rank | Target | Quest | Start | Feed | Rest |
| --- | --- | --- | --- | --- | --- |
| G★2 | Volvidon | 11263 · The Rolling Furnace | 5 | 3 | 4 |
| G★2 | Rathian | 11264 · Cinders on the Coast | 3 | 2 | 8 |
| G★2 | Pink Rathian | 11265 · Rose Among the Rocks | 4 | 2 | 8 |
| G★3 | Rathalos | 11266 · Wings Above the Crater | 8 | 2 | 8 |
| G★3 | Azure Rathalos | 11267 · Azure in the Ash | 6 | 2 | 8 |
| G★3 | Uragaan | 11268 · The Moving Mountain | 6 | 5 | 4 |
| G★4 | Agnaktor | 11269 · Beneath the Lava | 7 | 7 | 10 |
| G★4 | Brachydios | 11270 · A Short Fuse | 5 | 6 | 8 |
| G★4 | Stygian Zinogre | 11271 · Lightning in the Caldera | 8 | 5 | 7 |
| G★4 | Deviljho | 11272 · Ravenous on the Rim | 3 | 2 | 4 |
| G★4 | Savage Deviljho | 11273 · A Hunger That Burns | 7 | 2 | 4 |
| G★4 | Gold Rathian | 11274 · Gold in the Ashes | 8 | 2 | 8 |
| G★4 | Silver Rathalos | 11275 · Silver Over the Shore | 3 | 2 | 8 |

I matched the large monsters with MH3U Volcano movement data against the playable actors available in MHGU and this mod. The selection includes monsters that have a route even if the original game did not give them a dedicated solo quest here. Pink Rathian, Azure Rathalos and Stygian Zinogre use the installed Definitive Edition versions. Qurupeco, Crimson Qurupeco, Great Wroggi and Steel Uragaan lacked playable matches and were left out.

The hunts use original English hunt titles and client text. The other six language files use localized objectives and location prompts with English species names. Each hunt draws its two main reward tables from the matching GU or Definitive Edition quest. Pink Rathian uses both material pools from Pink Problems with a single target and adjusted health.

## How movement was adapted

The builder reads the Wii U Volcano point lists, patrols and movement scripts for each monster. These supply the normal choices and the choices that depend on the last area visited. Seven sets of movement resources cover the 13 targets that share these routes. Starting, feeding and resting areas were selected within each habitat. On the converted terrain, patrols avoid isolated lava shelves and use intermediate points around obstacles. The linked entrance and departure points use the Sandy Plains V8 approach. The same timer handles repeated circling near an exit. Timers are isolated by quest.

MHGU and Definitive Edition still run monster combat and actions. Movement timings use GU schedules adapted to these rooms, including the Brachydios schedule for Stygian Zinogre and manually selected timing for Volvidon. The port uses GU feeding parameters. Flying and burrowing monsters can have different connections from hunters. No normal large-monster route in the supplied data visits the Area 9 mining shelf.

## Source choices and checks

This update uses the supplied Wii U daytime m05 field, G-rank tour q_11701 and its initial battle population. Internal stage indices are 0, 2, 1, 3, 6, 4, 5, 7, 8, 10, 9 for camp and displayed areas 1 through 10. The Wii U scene includes camp objects. Collision is converted from its floor and wall meshes, flattening three ground sections in Area 10. GU camera and lighting resources come from the host maps and the supplied MHGU ROMFS.

All 32 departure records were compared against the MH3U graph. The tour uses 31 distinct directed area pairs. GU uses a landing keyed by source area, so both departures from 9 to 8 land at the regular entrance. The two drops use reachable trigger volumes instead of relying on Wii U fall events. The lower shelf is shown on the Area 9 close-up. The 10 to 5 landing is grounded, and the camera and activation radii are adapted. The route tests cover approach lanes, floor contact, wall clearance, return-trigger overlap and connectivity. They cannot simulate climbing or prove every route can be walked end to end.

The initial population has 21 spawn records across nine areas. Ioprey substitutes for the two Wroggi spawns in Area 2. Other species are Slagtoth, Bnahabra, Rhenoplos, Uroktor and Melynx. The conversion uses GU behavior, new local waypoints around those points, and original Bnahabra flight heights. Other environmental events, later population swaps, fishing and special stash interactions are outside the initial tour conversion. The ordinary G-rank gathering tables cover 17 fixed points and 26 candidates in 9 random groups. All 51 item pools total 100 percent. Killer Beetle maps to Shiny Beetle and Bughopper to Stinkhopper. Armor Sphere names use GU spelling.

The 3D conversion uses V8's shared-edge matching, full-opacity surfaces, removal of duplicate faces and underlapping strips. It converts the main scenery and placed props at their initial pose. Coastal daylight uses the Wii U land fog color. The volcanic rooms use warm GU distance fog. Bloom, lens flare and moving heat distortion are off. Some animated backgrounds and environmental events are approximated. GU's audio and item presentation can differ from MH3U. The standalone guide uses the final decoded models and textures with a simplified, unlit preview shader. Its pins are optional annotations for the guide only.

The logs record offline geometry, file, placement and script tests. The Unicorn tests run the mod's ARM handlers with stand-ins for GU services. They check the board, expansion of the save table, previous quest IDs, map paths, zoom scales, area masks and isolation from the Sandy Plains timers. The separate regression test uses the Sandy Plains V8 test suite on the merged installation. There was no live game or multiplayer test.

## Rebuilding from your supplied files

Use Python 3.12 with assertions enabled. Run from the working directory containing the extracted kit. The game and base archives are external inputs.

- `scratch/3u.elf` is the USA Wii U decompressed ELF with .rodata at file offset 0xde4360 and .data at 0xeee360.
- Under `scratch/3u` place the nativeCafe paths `arc/stage/m05/m05.arc`, all eleven `arc/stage/m05/m05aNN.arc` files, `arc/ID/map/ID_map_11.arc`, `arc/ID/ID_res_eng.arc`, `quest/btl/q_11701.quest_btl`, `pop/m005_000000_c_pop.pop`, `pop/m005_000004_f_pop.pop` and `pop/m005_000004_r_pop.pop`.
- Under `scratch/gu/nativeNX` place `eng/arc/resident_eng.arc`, `arc/stage/m05d/a01.arc`, `arc/stage/m05d/a06.arc`, `arc/stage/m08d/a06.arc`, `arc/stage/m08d/a09.arc`, `arc/stage/m08d/m08d.arc` and `arc/enemy/ems040_00.arc`. Use an empty cache when the source files change.

- For the route checks add the MH3U enemy archives `emNNN.arc` for 001, 002, 007, 009, 019, 044, 062, 063, 064, 065, 071, 072 and 074 under `scratch/3u/arc/enemy`.
- Place the supplied MHGU G-rank quest archives under `scratch/sp5/gu/nativeNX/loc/arc/quest`. Use the Sandy Plains V8 input `scratch/sp5/routes44.arc` containing the five area resources from GU's `em044_00.arc`. The additional checks use the original Sandy Plains V8 toolkit and its working inputs.
- The V7 builder uses the exact Coastal Volcano V6 release ZIP and the supplied files. The checks also use the original Lucent V5, Sandy Plains V8 and Coastal Volcano V4 archives. The guide renderer uses EGL. Use seventh.py for this version. The earlier builders are included for reference.
- Include `scratch/gu/nativeNX/loc/arc/stage/map_com/m05.arc`, `scratch/gu/nativeNX/loc/arc/stage/map_com/m08.arc` and `scratch/gu/nativeNX/arc/stage/m08d/a00.arc` for the matching GU collision data and wave track.

```bash
python -m pip install -r src/requirements.txt
base=MH3U-Port-Lucent-v5.zip
sandy=SandyPlainsV8.zip
prior=CoastalVolcanoV6.zip
full=build/CoastalVolcanoV7.zip
python src/seventh.py "$base" "$prior" build cache-v7
python src/rockcheck.py "$full" "$prior"
python src/shorecheck.py "$full"
python src/fieldcheck.py "$full" "$base" CoastalVolcanoV4.zip
python src/verify.py "$base" "$sandy" build
python src/migration.py "$full" "$base"
python src/edges.py "$full"
python src/burrowcheck.py "$full"
python src/particlecheck.py "$full"
python src/regression.py Sandy-Plains-v8/src "$base" "$sandy" "$full"
python src/publish.py build
python src/upgrade.py build "$prior"
python src/preview.py "$full" build/CoastalVolcanoV7.html
python src/guidecheck.py build/CoastalVolcanoV7.html
```

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The included mod.py, sbc.py, tex.py, waypoint.py, xfs.py and arcpack.py come from [Definitive Edition 6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. Its stage conversion, quest and alias tools informed this work. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools use the included GPLv3 license. Game materials remain the property of their respective owners.

guigame.py adapts the GUI functions from Definitive Edition’s mapui4u2gu.py. gusdl.py is based on its sdl.py.
