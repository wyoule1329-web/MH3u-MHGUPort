# Coastal Volcano V1

## Installing the Harvest Tour

This is an update for the working MHGU Definitive Edition MH3uPort mod with Lucent V5 and Sandy Plains V8 installed. Back up your working mod folder and save. With the game closed, extract CoastalVolcanoV1.zip into the parent of the existing `MHGU Definitive Edition-MH3uPort` folder. Merge the matching folder and replace the two shared files when prompted. Avoid creating a second nested mod folder. For smaller downloads, extract all four numbered ZIPs to the same location. Both methods install the same 116 files.

The G★1 board lists **Harvest Tour: Coastal Volcano** after Sandy Plains. The unlock follows the Sandy Plains tour. The blue supply box starts with four Paw Pass Tickets and eight Cool Drinks. Deliver one ticket to the red box to end the tour. There are no large-monster hunts in this update. GU's original Volcano has its own slot and remains accessible.

The game files shared with V8 are `exefs/subsdk1` and `romfs/nativeNX/mhgu_de/tundra.bin`. Restoring your backup removes the update. As a shortcut, extract the included RestoreSandyV8.zip over this same installation with the game closed to revert those two files. The remaining 114 files will stay on disk unused. Only use this shortcut on this exact V1 installation, before applying later updates. It does not roll back save data.

## What to try first

- At camp, check the blue box, bed and red box. Try both paths out of camp and compare the full and local maps.
- Check Area 3's exit toward Area 5, especially near the high gathering point.
- Check normal temperatures in camp and Areas 1–4, heat in 5–7 and stronger heat in 8–10. Try a Cool Drink and look across the lava as you move the camera.
- Visit both levels of Area 9 if available. Check the mining shelf, the gate beside the ore and the Area 8 landing. From Area 10, check the one-way descent to Area 5. The return path goes through 8 and 9.
- Check ground seams and horizon lines in Areas 3 and 9. Lighting, access to the lower ledge, gathering animations, wildlife behavior and actual fades between areas still need live testing.

## Source choices and checks

This update uses the supplied Wii U daytime m05 field, G-rank tour q_11701 and its initial battle population. Internal stage indices are 0, 2, 1, 3, 6, 4, 5, 7, 8, 10, 9 for camp and displayed areas 1 through 10. The Wii U scene includes camp objects. Collision is converted from its floor and wall meshes, flattening three ground sections in Area 10. GU camera and lighting resources come from the installed host maps.

All 32 departure records were compared against the MH3U graph. The tour uses 31 distinct directed area pairs. GU uses a landing keyed by source area, so both departures from 9 to 8 land at the regular entrance. The two drops use reachable trigger volumes instead of relying on Wii U fall events. The lower shelf is shown on the Area 9 close-up. The 10 to 5 landing is grounded, and the camera and activation radii are adapted. The route tests cover approach lanes, floor contact, wall clearance, return-trigger overlap and connectivity. They cannot simulate climbing or prove every route can be walked end to end.

The initial population has 21 spawn records across nine areas. Ioprey substitutes for the two Wroggi spawns in Area 2. Other species are Slagtoth, Bnahabra, Rhenoplos, Uroktor and Melynx. The conversion uses GU behavior, new local waypoints around those points, and original Bnahabra flight heights. The separate rock events, later population swaps, fishing and special stash interactions are outside the initial tour conversion. The ordinary G-rank gathering tables cover 17 fixed points and 26 candidates in 9 random groups. All 51 item pools total 100 percent. Killer Beetle maps to Shiny Beetle and Bughopper to Stinkhopper. Armor Sphere names use GU spelling.

The 3D conversion uses V8's shared-edge matching, full-opacity surfaces, removal of duplicate faces and underlapping strips. It converts the main scenery and placed props at their initial pose. Static fog uses the Wii U land colour. Bloom, lens flare and moving heat distortion are off. Some animated backgrounds and environmental events are approximated. GU's audio and item presentation can differ from MH3U. The standalone guide uses the final decoded models and textures with a simplified, unlit preview shader. Its pins are optional annotations for the guide only.

The logs record offline geometry, file, placement and script tests. The Unicorn tests run the mod's ARM handlers with stand-ins for GU services. They check the board, expansion of the save table, previous quest IDs, map paths, zoom scales, area masks and isolation from the Sandy Plains timers. The separate regression test uses the Sandy Plains V8 test suite on the merged installation. There was no live game or multiplayer test.

## Rebuilding from your supplied files

Use Python 3.12 with assertions enabled. Run from the working directory containing the extracted kit. The game and base archives are external inputs. The expected ZIP digests are pinned in release.py.

- `scratch/3u.elf` is the USA Wii U decompressed ELF with .rodata at file offset 0xde4360 and .data at 0xeee360.
- Under `scratch/3u` place the nativeCafe paths `arc/stage/m05/m05.arc`, all eleven `arc/stage/m05/m05aNN.arc` files, `arc/ID/map/ID_map_11.arc`, `arc/ID/ID_res_eng.arc`, `quest/btl/q_11701.quest_btl`, `pop/m005_000000_c_pop.pop`, `pop/m005_000004_f_pop.pop` and `pop/m005_000004_r_pop.pop`.
- Under `scratch/gu/nativeNX` place `eng/arc/resident_eng.arc`, `arc/stage/m05d/a01.arc` and `arc/stage/m05d/a06.arc`. Use an empty cache when the source files change.

```bash
python -m pip install -r src/requirements.txt
python src/release.py MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build scratch/cv/cache
python src/verify.py MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build
python src/edges.py build/CoastalVolcanoV1.zip
python src/publish.py build
python src/preview.py build/CoastalVolcanoV1.zip build/CoastalVolcanoV1.html
```

Preview generation requires EGL. For the optional previous-map regression use the original V8 tool kit with its own game inputs and prepared scratch/sp5 directory.

```bash
python src/regression.py Sandy-Plains-v8/src MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build/CoastalVolcanoV1.zip
```

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The included mod.py, sbc.py, tex.py, waypoint.py and arcpack.py come from [Definitive Edition 6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. Its stage conversion, quest and alias tools informed this work. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools use the included GPLv3 license. Game materials remain the property of their respective owners.

guigame.py adapts the GUI functions from Definitive Edition’s mapui4u2gu.py. gusdl.py is based on its sdl.py.
