# Coastal Volcano V3

## Installing the Harvest Tour

Close the game and back up the mod folder and save. Choose one installation method.

- **Upgrading from V2** — Extract `CoastalVolcanoV3-Patch.zip` into the parent of the existing `MHGU Definitive Edition-MH3uPort` folder. Merge and replace all four files. The patch updates the mod executable, two rooms and the stage particle colors.
- **Installing over Sandy Plains V8, Coastal Volcano V1 or V2** — Extract `CoastalVolcanoV3.zip` the same way. It contains the complete 116-file Coastal Volcano update for the Lucent V5 and Sandy Plains V8 mod. For smaller downloads, extract all four numbered parts into that location.

Avoid nesting the mod folder inside a second copy. The patch and full download both produce the same V3 files when applied to V2. If another mod has since replaced `exefs/subsdk1`, restore the matching base before using this update. To roll back one version, restore the V2 backup.

The G★1 board lists **Harvest Tour: Coastal Volcano** after Sandy Plains. The unlock follows the Sandy Plains tour. The blue supply box starts with four Paw Pass Tickets and eight Cool Drinks. Deliver one ticket to the red box to end the tour. There are no large-monster hunts in this update. GU's original Volcano has its own slot and remains accessible.

The game files shared with V8 are `exefs/subsdk1` and `romfs/nativeNX/mhgu_de/tundra.bin`. Restoring your backup removes the update. As a shortcut, extract the included RestoreSandyV8.zip over this same installation with the game closed to revert those two files. The remaining 114 files will stay on disk unused. Only use this shortcut on this exact V3 installation, before applying later updates. It does not roll back save data.

## Changes since V2

### Uroktor

In quest 11197, the mod selects the molten group of Uroktor's native ground effects in Areas 7 and 10. These include the common ground contacts for digging, so other Uroktor movements that reuse the same contacts can also throw embers. The selector runs in the existing Definitive Edition common effect handler and passes control back to that handler. The original monster files stay intact. No player collision or hazard flag changes. The two rooms also use their GU Volcano particle colors.

The Uroktor archive has 19 motion entries that use its common ground effects. Its six common motion records reference three emitters, cm202_001, cm202_004 and cm202_006. Each has a lava group with mask 8. The request uses 9 to allow that group plus any common elements. The tests run the installed handler with emulated monster and quest state and check the selected mask against the supplied native resources. The exact timing and final in-game playback still require a live check.

### Area 7

The original lamps overlapped across the trail. V3 reduces their reach, lowers them closer to the banks, removes the orange sheets and balances the ambient and baked rock colors. The pool animation remains. Each of the other six volcanic rooms retains the V2 lighting schedule.

### Camp

The large animated lava sheets behind the supply box have been removed. The original Wii U summit, ridges, shoreline and sea use a revised distance fit for GU. The ash sky uses the camp cloud texture mapped to a dome. This approximates the Wii U background within the available draw distance. The tent, bed and boxes remain in place.

## Lava and the Area 9 exit

The V2 lava materials come from the Switch Volcano. The m08d room 06 pool and room 09 body, transparent and additive materials retain their original texture data, parameter blocks and 1,024 or 2,048 frame animation tracks. Only the texture indices, names and storage offsets change. The pools and vertical faces use different texture coordinates. The 3D model uses the original MH3U banks, with a lower distant lava surface and a single ash sky in Area 8. Where two layers of lava occupied the same space, the port now uses a solid base with a moving highlight. The sea stays separate.

In Areas 4 through 10, the GU Volcano lighting schedule has two localized warm lights per room. Strength, position, ambient color, actor lighting, bank tint and distance fog are adapted to each setting. The daylight at camp and on the outer slope has a slight warm fill. Heat levels, supplies, quest data, wildlife, gathering positions and terrain collision are unchanged.

In V2 the center of the Area 9 exit moved 131.14 game units along the approach to Area 10. The activation radius is still 185. The return landing and reverse exit have not moved. The old trigger edge was 215 units from the return landing. It is now 346 units away. The guide shows the new close-up.

## What to try first

- Watch Uroktor dive and surface in Areas 7 and 10. Look for orange particles at contact, then check the color of the path between the pools in Area 7.
- Turn toward the blue chest at camp, then lift the camera toward the summit and pan across the shoreline.

- Look across the pool in Area 7 and down over the crater edge in Area 8. Check the lava falls on the cliff in Area 10. Motion should stay on the lava, with a warm light on nearby rocks.
- Mine near the Area 9 exit, then keep walking toward Area 10 until the transition fires. Try the return path as well.

- At camp, check the blue box, bed and red box. Try both paths out of camp and compare the full and local maps.
- Check Area 3's exit toward Area 5, especially near the high gathering point.
- Check normal temperatures in camp and Areas 1–4, heat in 5–7 and stronger heat in 8–10. Try a Cool Drink and look across the lava as you move the camera.
- Visit both levels of Area 9 if available. Check the mining shelf, the gate beside the ore and the Area 8 landing. From Area 10, check the one-way descent to Area 5. The return path goes through 8 and 9.
- Check ground seams and horizon lines in Areas 3 and 9. Lighting, access to the lower ledge, gathering animations, wildlife behavior and actual fades between areas still need live testing.

## Source choices and checks

This update uses the supplied Wii U daytime m05 field, G-rank tour q_11701 and its initial battle population. Internal stage indices are 0, 2, 1, 3, 6, 4, 5, 7, 8, 10, 9 for camp and displayed areas 1 through 10. The Wii U scene includes camp objects. Collision is converted from its floor and wall meshes, flattening three ground sections in Area 10. GU camera and lighting resources come from the host maps and the supplied MHGU ROMFS.

All 32 departure records were compared against the MH3U graph. The tour uses 31 distinct directed area pairs. GU uses a landing keyed by source area, so both departures from 9 to 8 land at the regular entrance. The two drops use reachable trigger volumes instead of relying on Wii U fall events. The lower shelf is shown on the Area 9 close-up. The 10 to 5 landing is grounded, and the camera and activation radii are adapted. The route tests cover approach lanes, floor contact, wall clearance, return-trigger overlap and connectivity. They cannot simulate climbing or prove every route can be walked end to end.

The initial population has 21 spawn records across nine areas. Ioprey substitutes for the two Wroggi spawns in Area 2. Other species are Slagtoth, Bnahabra, Rhenoplos, Uroktor and Melynx. The conversion uses GU behavior, new local waypoints around those points, and original Bnahabra flight heights. The separate rock events, later population swaps, fishing and special stash interactions are outside the initial tour conversion. The ordinary G-rank gathering tables cover 17 fixed points and 26 candidates in 9 random groups. All 51 item pools total 100 percent. Killer Beetle maps to Shiny Beetle and Bughopper to Stinkhopper. Armor Sphere names use GU spelling.

The 3D conversion uses V8's shared-edge matching, full-opacity surfaces, removal of duplicate faces and underlapping strips. It converts the main scenery and placed props at their initial pose. Coastal daylight uses the Wii U land fog color. The volcanic rooms use warm GU distance fog. Bloom, lens flare and moving heat distortion are off. Some animated backgrounds and environmental events are approximated. GU's audio and item presentation can differ from MH3U. The standalone guide uses the final decoded models and textures with a simplified, unlit preview shader. Its pins are optional annotations for the guide only.

The logs record offline geometry, file, placement and script tests. The Unicorn tests run the mod's ARM handlers with stand-ins for GU services. They check the board, expansion of the save table, previous quest IDs, map paths, zoom scales, area masks and isolation from the Sandy Plains timers. The separate regression test uses the Sandy Plains V8 test suite on the merged installation. There was no live game or multiplayer test.

## Rebuilding from your supplied files

Use Python 3.12 with assertions enabled. Run from the working directory containing the extracted kit. The game and base archives are external inputs. The expected ZIP digests are pinned in release.py.

- `scratch/3u.elf` is the USA Wii U decompressed ELF with .rodata at file offset 0xde4360 and .data at 0xeee360.
- Under `scratch/3u` place the nativeCafe paths `arc/stage/m05/m05.arc`, all eleven `arc/stage/m05/m05aNN.arc` files, `arc/ID/map/ID_map_11.arc`, `arc/ID/ID_res_eng.arc`, `quest/btl/q_11701.quest_btl`, `pop/m005_000000_c_pop.pop`, `pop/m005_000004_f_pop.pop` and `pop/m005_000004_r_pop.pop`.
- Under `scratch/gu/nativeNX` place `eng/arc/resident_eng.arc`, `arc/stage/m05d/a01.arc`, `arc/stage/m05d/a06.arc`, `arc/stage/m08d/a06.arc` `arc/stage/m08d/a09.arc`, `arc/stage/m08d/m08d.arc` and `arc/enemy/ems040_00.arc`. Use an empty cache when the source files change.

```bash
python -m pip install -r src/requirements.txt
python src/release.py MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build scratch/cv3/cache
python src/verify.py MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build
python src/burrowcheck.py build/CoastalVolcanoV3.zip
python src/edges.py build/CoastalVolcanoV3.zip
python src/publish.py build
python src/preview.py build/CoastalVolcanoV3.zip build/CoastalVolcanoV3.html
```

Preview generation requires EGL. To verify against V2 and add comparison views to the guide, use the original release ZIP.

```bash
python src/upgrade.py build CoastalVolcanoV2.zip
python src/lavacheck.py CoastalVolcanoV2.zip build/CoastalVolcanoV3.zip
python src/changes.py CoastalVolcanoV2.zip build/CoastalVolcanoV3.zip build/CoastalVolcanoV3.html
```

For the optional previous-map regression use the original V8 tool kit with its own game inputs and prepared scratch/sp5 directory.

```bash
python src/regression.py Sandy-Plains-v8/src MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build/CoastalVolcanoV3.zip
```

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The included mod.py, sbc.py, tex.py, waypoint.py and arcpack.py come from [Definitive Edition 6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. Its stage conversion, quest and alias tools informed this work. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools use the included GPLv3 license. Game materials remain the property of their respective owners.

guigame.py adapts the GUI functions from Definitive Edition’s mapui4u2gu.py. gusdl.py is based on its sdl.py.
