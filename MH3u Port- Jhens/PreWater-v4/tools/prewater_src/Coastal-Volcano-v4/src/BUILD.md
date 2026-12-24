# Coastal Volcano V4

## Install the Harvest Tour

Close the game and back up your existing mod folder. Pick one download method.

- **From Coastal Volcano V3** extract `CoastalVolcanoV4-Patch.zip` into the folder containing `MHGU Definitive Edition-MH3uPort`. Merge the folders, replace the mod module and Area 7 archive, and allow the new Uroktor file to be added.
- **From Sandy Plains V8 or an earlier Coastal Volcano** extract `CoastalVolcanoV4.zip` in the same location. It includes all 117 Coastal Volcano files and assumes the existing Lucent V5 and Sandy Plains V8 installation.
- **For smaller downloads** extract all four numbered V4 ZIPs to the same location. Together they reproduce the full V4 update.

Keep a single copy of the mod folder at that level. Check for `exefs/subsdk1` and `romfs/nativeNX/arc/enemy/ems040_13.arc` under it. A separate mod replacing that module may prevent the new effects from loading. Restart the game after updating.

To return to V3, restore your backup or extract the complete V3 update over V4 and remove only the V4 file `romfs/nativeNX/arc/enemy/ems040_13.arc`. If returning all the way to Sandy Plains V8, use your V8 backup. The tools kit includes `RestoreSandyV8.zip`, which restores the two shared files of that exact version and leaves unused map files on disk. Use it only before any later updates. None of these steps changes your save.

The G★1 board lists **Harvest Tour: Coastal Volcano** after Sandy Plains. The unlock follows the Sandy Plains tour. The blue supply box starts with four Paw Pass Tickets and eight Cool Drinks. Deliver one ticket to the red box to end the tour. There are no large-monster hunts in this update. GU's original Volcano has its own slot and remains accessible.

## Changes since V3

### Area 7

Two localized lights reach farther along the lava banks and the nearby rock has a warmer baked color. The light ranges stay separate across the trail. The original lava animation remains, with no new glow sheets or moving haze. In the offline test, 2,236 low terrain vertices averaged RGB 82, 66, 60 compared with 62, 64, 63 in V3. None reached the maximum red value in this sample. These values describe the mesh before in-game lighting. V3 camp scenery, room temperatures and all other rooms remain unchanged.

### Uroktor

V4 loads a separate Uroktor archive for the Coastal Volcano Harvest Tour, quest 11197. The Definitive Edition enemy path handler selects variant 13 for the archive request only. The original Uroktor ID, skeleton, animations, timings, hitboxes and AI remain intact. The other quests retain their normal archive paths.

Four private effect lists draw from the molten elements in the supplied Switch resources. The six common motion contacts and the separate effect numbered 1400 now reference these lists. They contain the glowing ring and splashes, with sparks on contacts 40, 41 and 42. They exclude dust, the earth ring and both flying rock variations. The seven records skip the automatic ground color blend. Other Uroktor movements in this tour may also produce small lava splashes if they reuse these contacts.

The offline tests execute the mod handlers with simulated game state and parse the files inside the ZIP. They check all seven assignments, the original 19 common motion entries, the native dependencies, the private lists and the quest condition. Actual event timing, asset loading and final appearance need an in-game check. The side-by-side guide shows only the baked color change in Area 7.

## Lava and the Area 9 exit

The V2 lava materials come from the Switch Volcano. The m08d room 06 pool and room 09 body, transparent and additive materials retain their original texture data, parameter blocks and 1,024 or 2,048 frame animation tracks. Only the texture indices, names and storage offsets change. The pools and vertical faces use different texture coordinates. The 3D model uses the original MH3U banks, with a lower distant lava surface and a single ash sky in Area 8. Where two layers of lava occupied the same space, the port now uses a solid base with a moving highlight. The sea stays separate.

In Areas 4 through 10, the GU Volcano lighting schedule has two localized warm lights per room. Strength, position, ambient color, actor lighting, bank tint and distance fog are adapted to each setting. The daylight at camp and on the outer slope has a slight warm fill. Heat levels, supplies, quest data, wildlife, gathering positions and terrain collision are unchanged.

In V2 the center of the Area 9 exit moved 131.14 game units along the approach to Area 10. The activation radius is still 185. The return landing and reverse exit have not moved. The old trigger edge was 215 units from the return landing. It is now 346 units away. The guide shows the new close-up.

## What to try first

- Watch Uroktor dive and surface in Areas 7 and 10. Look for a glowing splash in place of the dusty ring and airborne clods. Walk the narrow path between the pools and check that the stone stays visible in the orange light.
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
- Under `scratch/gu/nativeNX` place `eng/arc/resident_eng.arc`, `arc/stage/m05d/a01.arc`, `arc/stage/m05d/a06.arc`, `arc/stage/m08d/a06.arc`, `arc/stage/m08d/a09.arc`, `arc/stage/m08d/m08d.arc` and `arc/enemy/ems040_00.arc`. Use an empty cache when the source files change.

```bash
python -m pip install -r src/requirements.txt
python src/release.py MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build scratch/cv4/cache
python src/verify.py MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build
python src/burrowcheck.py build/CoastalVolcanoV4.zip
python src/particlecheck.py build/CoastalVolcanoV4.zip
python src/edges.py build/CoastalVolcanoV4.zip
python src/publish.py build
python src/preview.py build/CoastalVolcanoV4.zip build/CoastalVolcanoV4.html
```

Preview generation requires EGL. To verify against V3 and add comparison views to the guide, use the original release ZIP.

```bash
python src/upgrade.py build CoastalVolcanoV3.zip
python src/lavacheck.py CoastalVolcanoV3.zip build/CoastalVolcanoV4.zip
python src/changes.py CoastalVolcanoV3.zip build/CoastalVolcanoV4.zip build/CoastalVolcanoV4.html
```

For the optional previous-map regression use the original V8 tool kit with its own game inputs and prepared scratch/sp5 directory.

```bash
python src/regression.py Sandy-Plains-v8/src MH3U-Port-Lucent-v5.zip SandyPlainsV8.zip build/CoastalVolcanoV4.zip
```

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The included mod.py, sbc.py, tex.py, waypoint.py and arcpack.py come from [Definitive Edition 6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. Its stage conversion, quest and alias tools informed this work. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools use the included GPLv3 license. Game materials remain the property of their respective owners.

guigame.py adapts the GUI functions from Definitive Edition’s mapui4u2gu.py. gusdl.py is based on its sdl.py.
