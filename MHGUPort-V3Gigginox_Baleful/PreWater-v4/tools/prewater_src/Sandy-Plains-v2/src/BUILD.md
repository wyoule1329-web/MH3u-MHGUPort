# Sandy Plains G★1 update v2

This kit targets the full MH3U-Port Lucent v5 build. The game assets, extracted executable and base mod are external inputs. Use Python 3.12 with assertions enabled. Keep the source directory together.

## Build

Prepare the following paths under the working directory using the supplied game files. Paths on Linux are case sensitive.

- `scratch/3u.elf` holds the USA Wii U executable as a decompressed ELF with .rodata at file offset 0xde4360 and .data at 0xeee360. The tables in fields.py and gather.py are specific to this build.
- `scratch/3u` corresponds to nativeCafe. Include `arc/stage/m02/m02.arc`, all 12 `arc/stage/m02/m02aNN.arc`, `arc/ID/map/ID_map_06.arc`, `arc/ID/ID_res_eng.arc`, `quest/us/q_11603.quest`, `pop/m002_000000_c_pop.pop`, `pop/m002_000004_f_pop.pop` and `pop/m002_000004_r_pop.pop`.
- Under `scratch/gu/nativeNX`, include MHGU's `eng/arc/resident_eng.arc` and the native `arc/stage/m05d/a01.arc`, `a06.arc`, and `a07.arc` lighting donors in that folder.
- The SHA-256 of the base ZIP must be `3b8d22fe7f1abe9a4af14b1308f08350c8da015a9da2692aae92a21eae4aa11f`. The installer changes two shared v5 files and adds 115 files. Its module patch accepts only the expected v5 module hash.

```bash
python -m pip install -r src/requirements.txt
python -u src/release.py MH3U-Port-Lucent-v5.zip build
python -u src/verify.py MH3U-Port-Lucent-v5.zip build
python -u src/guide.py build
```

The optional guide uses the six included offline scene renders in scratch/sp2. The `--reuse-scenes` development flag on release.py requires cached local a00 through a11 ARC files from scene.py. Omit that flag for a clean build.

## Changes since v1

Merge the update over the existing mod. To restore Sandy Plains v1, merge the original Sandy-Plains-G1-update.zip. It has the identical set of 117 paths.

- Quest 11199 keeps its save index. The module adds its record on the same board pass as 11198 (Tundra). The simulator runs that pass with the real quest records and stubs for GU data lookup and insertion.
- Source object tracks in sdl.py supply initial positions, rotations and scales. scene.py merges 116 additional models into the 12 static rooms. Shared source models get distinct material names. The original animation controllers remain inactive.
- The outdoor lighting tracks and bloom gain are lower. The mesh converter compresses bright foreground colors, leaves alpha intact on transparent materials and separates the distant sky from the mountains.
- fields.py adjusts the GU trigger cylinders for the walkable approaches, including both exits in Area 3. The player map uses the revised positions for its exit labels.

## Data and design choices

Quest 11199 inherits the G★1 Tundra tour's 50-minute objective, ticket, group and normal tour rewards. Its unlock check follows GU quest 11102. All seven text resources and the loose files are rebuilt. The four starting tickets use supply item 1734. Each of four Cool Drink stacks contains two drinks. No large monster is scheduled. The MH3U G-rank tour lists Jaggi and Altaroth at bytes −442 and −441. The 26 spawns have hand-placed coordinates on collision surfaces. Their original per-area numbers and positions could not be verified.

The quest selects a twelve-area GU stage 5 descriptor and routes its area, common and UI resources to m40. Other quests retain their existing routing. New IDs are appended after the v5 quest and map text entries. Back up the complete working folder before testing. Restore by returning to that folder or by applying the reverse overlay. The latter deactivates the new resources and leaves the paths listed in new-files.txt unused.

The 3U map image, static geometry, collision and POP files follow the Cafe scenery order. Internal slots 6 through 11 correspond to displayed areas 8, 9, 10, 7, 11 and 6. The ELF pointer table at 0xfaad30 identifies each area's 52-byte exit records. Of the 40 records, two use the same exit from area 11 to area 7 with different heights at the destination. The new arrival uses the open floor on the east side of the restored wall. The lower-level exit from area 10 to 11 is moved to the lip of the sand drop. The one-way camp route to 7 lands on the floor. Floor heights are sampled at the actual landing points.

The Switch stage uses GU materials, lighting, camera data and audio. The background uses a generated gradient dome. Animated effects, dynamic sand collapse, interactive breakables, fishing and stolen-item recovery are outside this build. Stage-specific behavior of the Dunes host, small-monster navigation, lighting, gathering interactions, camp prompts, quest completion and multiplayer require in-game tests.

Gathering uses Cafe's G-rank fixed and random point lists with translated GU models, tool actions and item IDs. The two weighted item banks start at ELF offsets 0xfba38c and 0xfba3e8. Missing item equivalents are specified in gather.py. Use the interactive field guide to see each area's items and odds.

## Validation

The included report covers file consistency, duplicate names, restoration of both shared files, simulated ARM quest selection and routing, 12 room maps in seven languages, geometry, collision grids, floor samples, exits and reachability, supply entries, enemy locations and gathering records. The simulator supplies the GU allocator and unlock result. The tests trace five straight approaches at each exit using the collision floor, wall distance and trigger bounds. These samples do not exercise the GU movement code. No console or game emulator was used.

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The included mod.py, sbc.py, tex.py and arcpack.py come from [Definitive Edition 6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. Its stage conversion, quest and alias tools informed this work. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools use the included GPLv3 license. Game materials remain the property of their respective owners.
