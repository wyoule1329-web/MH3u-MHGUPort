# Building the Qurupeco increment

For the complete build, follow the [R22 guide](../notes/r22.md). The individual stages below document how each revision was produced. Older steps describe the state of the mod at that revision.

This source kit uses the supplied PreWater-v4 project from MHGUPort-V3Gigginox_Baleful.7z and the clean MH3uV3 distribution, including Definitive 6.0.1 and the subsequent V3 work. All edits are generated in memory. There is no dependency on an earlier MHFU experiment. The mod build is pinned to original V3 SHA-256 `f7a23498a5f3c1a5901e829824263ebda86265febd231bd1984584d82f8089d1`.

Use Linux with Python 3.12, g++ with C++17, and the supplied inputs. For previews, install DejaVu Sans and Serif plus FFmpeg with libx264. Work in the directory that contains `peco/`. Leave Python assertions enabled.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r peco/requirements.txt
export PECO_SOURCE="$PWD"
export PECO_BUILD="/absolute/path/to/MHGU Definitive Edition-MH3uV3.zip"
export PECO_ROMFS="/absolute/path/to/romfs.zip"
export GIGGI_WUA="/absolute/path/to/MH3U.wua"
python peco/build.py
python peco/audit.py
python peco/preview.py
python peco/reel.py
python peco/merge.py "$PECO_BUILD" out/Qurupeco/Qurupeco-G1-V3-patch.zip out/Qurupeco/MHGU-V3-Qurupeco-G1.zip
python peco/stage.py
```

The original GU archive must be rooted at `romfs/nativeNX/`. An extracted RomFS directory containing `nativeNX` also works. With a partial extraction, supply the full path inventory in `sources/romfs.csv` with a `path` column including the `romfs/` prefix. The Wii U input is the extracted WUA inside the shared archive. The builder reads only the needed Wii U resources and tables. The public source kit omits dumps, inventory data, binaries and saves.

The builder produces the 44-file overlay and its manifest. The merger requires an unused output path, verifies the original ZIP and patch digests, and compares all 5,722 output files against their selected input after writing. The final stage check decodes all 437 map textures from the merged ZIP and verifies the 12 area archives. The two V3 installer metadata files remain as shipped. Use the new folder name to distinguish this manual build. Keep the build manifest with the patch for repeatable merges.

## Allocation and design

- Quest 11165 uses area 6 from the existing V3 Sandy Plains setup. The stage redirect reaches V3 map 40 through the existing map 5 path. The movement graph intersects the MH3U habitat with reciprocal ground and flight markers in V3.
- Regular MH3U em003 is assigned to the private GU archive em008_12. The module scopes the load to this quest. Monster name 303, Notes 268, roster entry 170 and icon 248 use new records. The existing micon pages remain unchanged.
- The equipment extension uses item IDs 3316–3321, armor series 1420 and 1421, and armor model slots 567 and 571. Weapon class, model and base IDs are in `spec.py`. The extension leaves 79,676 bytes in the V3 table pool. Preserve these allocations in later builds.
- `flight.py` contains the motion map and clip sequences. `choices.py` contains the heuristic command map. `bird.py` handles mesh states, texture planes, collision, contact values and carving. `runtime.py` and `loot.py` contain version-checked ARM additions. `check.py` reads the generated streams and shader maps. `test_routes.py` and `test_gear.py` exercise ARM routines with synthetic game services. `audit.py` verifies the packaged files again.
- Each motion report row contains GU bank, slot, MH3U clip IDs, frame count and converted track count. Source IDs are bank times 100 plus slot. Each decision records its GU selector, source selector, roll index, weights and target script IDs.

## Credits

The code follows the supplied PreWater-v4 and MHGU Definitive Edition project by Scrimas and contributors, under GPL-3.0-or-later. Player palette and shader handling adapt the project's Gigginox v01 and equipment v07 converters. The tools also use its catalog, ARC, material, texture, model and gameplay test modules. See the upstream LICENSE and credits included with the source kit. Game content remains with its respective owners. The source archive contains the add-on code and documentation. The V3 source is included at the repository root. Supply game inputs locally.

## Revision 2

Use the same local inputs and environment. Run the original build first, or use the verified R1 patch and manifest at `out/Qurupeco/` and compile the renderer with `PYTHONPATH=peco python -c "import build; build.compile_renderer()"`. The R1 ZIP is pinned to SHA-256 `07ae7ba8247f95d02377f76186ad7cafda4577b09691f84dc35ef71bfc418285`. Run these steps from the parent of `peco/`.

```sh
python peco/revision.py
python peco/verify_r2.py
python peco/review_r2.py
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R2/Qurupeco-G1-R2-V3-patch.zip out/Qurupeco-R2/MHGU-V3-Qurupeco-G1-R2.zip
```

The R2 actor overlay and cumulative patch have distinct paths in `out/Qurupeco-R2/`. The last command writes the full mod to a new file. The original audit and reel commands refer to R1. For the R2 attack checks and the offline video use the commands above. See `R2.md` for installation, fallback behavior and limitations.

## Revision 3

Start with the verified R2 cumulative patch and manifest in `out/Qurupeco-R2/`. Keep the original R1 patch and manifest for the comparison check. Use the same environment as R1 and compile the renderer as described above. The executable test requires Linux liblz4.so.1 and the supplied, extracted MHGU 1.4 `main`. No executable is included in the source kit or copied to the mod.

```sh
python peco/revision3.py
python peco/test_r3.py /path/to/exefs/main
python peco/verify_r3.py
python peco/preview_r3.py --video
```

Optional full installation and three-way comparison, using the earlier R1 and R2 merged archives for the final command.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R3/Qurupeco-G1-R3-V3-patch.zip out/Qurupeco-R3/MHGU-V3-Qurupeco-G1-R3.zip
python peco/compare_r3.py
```

- `source_r3.py` rebuilds the LMT directories and anchors the bill to joint 3. Intact vertex influences on 134–136 are scaled by 0.32. The damaged bill uses the skull alone. The original local vertices and the jaw are unchanged.
- `contact_r3.py` rebuilds the hit tables. Source 3 is the regular sweep. Row 17 covers the GU handler, while row 56 starts immediately when the new handler reaches the source tick. The fan volume is an adaptation to cover movement between updates.
- `dispatch_r3.py` links the V3 em008 callback to private category 7 actions 104–123. It preserves the original handler outside the quest and action range. It uses the existing IPS jump at main+0xd52f50. Program offsets and role assignments are recorded in the code and build manifest. The twenty programs are adaptations, as are the secondary weights. GU contact flags remain in native format.
- The MH3U action references used here include 0x23304d4 for the bite, 0x23306a0 and 0x233083c for the sweep, 0x2330e40 for the charge and 0x23313c8 for four pecks. The spit lookup at 0x10036444 selects 235, 206 and 233. GU 7/26 supplies the reference request layout. The test runs this original action and checks both implementations against the same synthetic command parameters.
- `source_directory` lists the original-rate copies. `source_bindings` records the choices for the new dispatcher. The `motion_slots` list covers GU compatibility slots. Presence in the directory does not establish that every motion will be selected in a hunt. See R3.md for remaining limitations.

## Revision 4

Use the same environment and original game inputs as R3. Keep the R3 cumulative archive and its manifest in `out/Qurupeco-R3`. The motion regression test uses the R2 cumulative archive and manifest. The installation comparison reads the R1 and R2 merged copies in place.

```sh
python peco/revision4.py
python peco/test_r4.py /path/to/exefs/main
python peco/compare_r4.py
```

For a local full ZIP, run `python peco/merge.py "$PECO_BUILD" out/Qurupeco-R4/Qurupeco-G1-R4-V3-patch.zip out/Qurupeco-R4/MHGU-V3-Qurupeco-G1-R4.zip` with the R4 manifest beside the cumulative patch.

- The original GU bite handler at main+0xd4e938 starts attack records 1 and 33. On quest 11165 the R4 dispatcher routes actions 7/0 and 7/3 through the same path as 7/105. It uses source 47 on ticks 54–77. Source 9 in the rush sequence uses ticks 46–69. These windows and the two skull and jaw capsules are adaptations based on skinned bill positions.
- The regular Tetsucabra files reside in V3's em066_01 archive under em066_00. Shell 13 row 0 supplies direct contact and shell 01 row 2 supplies splash. Each keeps its local shape index. Effect codes 0–2 use Tetsucabra's projectile and impact records. Motion effects 200 and 220 keep the head joint. The GU launch command and R3 release times are unchanged.
- The Wii U routines at 0x23327a4 and 0x2332c08 release shell 010 at ticks 24 and 46. Its first damage record adds four ticks of delay, ten active ticks, power 50 and element 5. The first shape has radius 190. R4 adapts that blast to GU rows 68 and 69 at ticks 28–37 and 50–59. A separate post at release uses GU's world effect request and code 880. Broken flint groups 7 and 9 select the physical fallback when groups 6 and 8 are hidden. A release already in flight keeps its selected effect until the phase ends or is interrupted.
- Quality Flint is item 3319. The patch reads the icon and palette from GU Firestone and compares them to Bloodstone. It writes the matching pair to the final appended item table in tundra.bin. Only the icon byte changes.

## Revision 5

Use the original inputs described above plus the verified R4 cumulative patch and manifest under `out/Qurupeco-R4/`. Keep assertions enabled. The preview requires the same triangle renderer, fonts and FFmpeg installation as R3. It is silent and uses the actual meshes, decoded poses and root tracks in the two actor archives.

```sh
python peco/revision5.py
python peco/test_r5.py /path/to/exefs/main
python peco/compare_r5.py
python peco/preview_r5.py
```

For a full merged ZIP, run `python peco/merge.py "$PECO_BUILD" out/Qurupeco-R5/Qurupeco-G1-R5-V3-patch.zip out/Qurupeco-R5/MHGU-V3-Qurupeco-G1-R5.zip` with the R5 manifest beside the cumulative patch.

- `revision5.py` scales only the three Tetsucabra flight and impact effect records and their shell volumes. The fire post and stamina data stay intact. Group 1 follows the skull. The jaw's local X twist retains its opening movement. Only tracks with off-axis rotation are re-encoded.
- `flint_r5.py` reads the MH3U speed samples used at 0x2332754 and integrates the linear curve at unit scale into a separate copy of 224 at motion 2/91. The original motion had a stationary root. Each copy exits on tick 40, just after the hit window. GU's turn service uses the source 0x800 step during the first 20 ticks of 226. The final approach length and attack weights are GU adaptations.
- Actions 7/109 and 7/115 use 226, two or three travelling 224 phases and 225. The retreat uses 7/110 with 227 alone. All previously available options remain in place. In 105 eligible combat choices a direct flint attack takes 12 or 20 points of the roll. The other weights are reduced proportionally. The manifest lists offsets in the R4 input under `ground_rolls` and preserves earlier decisions as `r4_decisions`.
- `test_r5.py` decodes all prior motion slots and compares every channel. It enumerates the possible roll results separately from the ARM simulation. The harness exercises the supplied GU turn and contact routines at two update speeds with synthetic actors. The live GU AI interpreter, renderer and hunter collision response remain outside this test.

## Revision 6

Start with the original inputs and the verified R5 cumulative overlay and manifest under `out/Qurupeco-R5/`. Use the renderer setup above for the optional silent comparison.

```sh
python peco/revision6.py
python peco/test_r6.py /path/to/exefs/main
python peco/compare_r6.py
python peco/preview_r6.py
```

- The supplied GU 1.4 reaction dispatcher selects motion 0x367 for subtypes 1 and 2 of action 10/7. It ends without a separate get-up. In R5 it shared MH3U 130 with the terminal pitfall motion 0x314. R6 uses a complete flinch and recovery there. It also changes 0x366 and 0x31c. Genuine knockdowns, trap and lethal playlists retain their previous data.
- The R5 animation archive provides all 97 original takes. R6 re-encodes local joints in ten host motions. The manifest lists each destination and source tick under `retimed`. World travel, embedded events, timers, sound records and particle schedules stay in place. R6 uses the existing ground effect times to place the bill during the two peck struggles, ground pulls and other dips. The original move in the live report could not be identified with certainty.
- Action 7/111 uses one non-looping 453-tick composite in slot 2/1, keeping tag 202 for the dispatcher. Clips 200, 202 and 201 overlap at the phrase boundaries. The display in 0/101 uses a shorter arrangement of the same three clips. The converted individual originals remain available at their prior directory indices. Song effects on combat stats and other monsters remain unimplemented.
- The first large monster's little-endian size field at offset 109 of each quest record changes from 100 to 125. The world-space flint effect applies the record's live scale at offset 0x1b0 to its local center before rotation and translation.
- The test decodes all motion channels, visits each of the eight ordinary reaction subtypes with supplied subtype responses and checks three different death playlists. It runs the packaged attack dispatcher at 1.17 and 1.25 scale, tests interruption in each part of the song and compares both install paths against MH3uV3. See `Verification.txt` for the limits of the simulation.

To build a merged ZIP with the clean project locally, keep `build.json` beside the cumulative patch and run the following command.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R6/Qurupeco-G1-R6-V3-patch.zip out/Qurupeco-R6/MHGU-V3-Qurupeco-G1-R6.zip
```

## Revision 7

Use the original inputs plus the verified R6 cumulative overlay and manifest under `out/Qurupeco-R6/`. The upgrade only replaces the actor archive. The comparison video needs the optional renderer setup above.

```sh
python peco/revision7.py
python peco/test_r7.py /path/to/exefs/main
python peco/compare_r7.py
python peco/preview_r7.py
```

MHGU 1.4 starts slots 1/24 and 1/104 in ground mode. The first path lifts the actor by 403 local units before 1/25. Both branches of the second path lift it by 300 before 1/105. GU multiplies this displacement by the actor scale. R6 used MH3U 68 and 66 for the windups, which already expect that height. R7 uses MH3U 42 with separate timing curves and blends into each incoming pose in ground coordinates. The manifest records anchors and lift values under `flight_corrections`.

The builder measures clearance from both feet. It also checks all rendered parts throughout the two takeoffs and their first flight motions, including the broken variants. In 1/14, 1/25, 1/101, 1/105, 2/20, 2/86 and 2/87 only the local height is adjusted. All nine revised motions keep their original clocks. The verifier separately skins both full leg draws and the main torso every quarter tick. It runs all three native lift paths with synthetic records and checks each joint across the coordinate change. See `Verification.txt` for coverage and limitations.

For a merged ZIP, keep `build.json` beside the cumulative patch and run the following command.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R7/Qurupeco-G1-R7-V3-patch.zip out/Qurupeco-R7/MHGU-V3-Qurupeco-G1-R7.zip
```

## Revision 8

Use the original project inputs and the R7 cumulative overlay and manifest under `out/Qurupeco-R7/`. The pinned R7 ZIP hash is `aaf97c78345b6047d6cebbdf71b73288e0e447b75e9b48259bbcf3bda77e47f5`. Use the renderer setup above for the optional comparison.

```sh
python peco/revision8.py
python peco/test_r8.py /path/to/exefs/main
python peco/compare_r8.py
python peco/preview_r8.py
```

The output directory is `out/Qurupeco-R8/`. Keep `build.json` beside the cumulative patch to use `merge.py`. The manifest's `r8` entry records the actual area weights, patrols, additional song choices, break ranks and timings.

### Area and quest data

- `habitat_r8.py` translates Wii U em003 command group 1 script 58, map 2. The switch at 0x2336eb4 calls 0x23372bc. Route 0 uses the 2, 3, 4, 6, 9 branch. Routes 2 and 3 use 6, 7, 8, 9. GU reads the route at record +0x1a6, selects a previous-area row at 0xb7b1c and calculates the next hop at 0xb31a0. Quest 11165 keeps route 0. If the alternate route is forced into Area 4, the default branch there avoids a self transfer.
- The two map-2 lookups at Wii U 0x2337514 and 0x23375d8 both select 9. Map positions and order come from em_mappos00 and em_arearoute00. Each point uses the height of the nearest overlapping floor triangle. GU private patrol entries 0 and 1 use that same ordered walk. The stage and its paired transition markers stay unchanged.
- The second quest entry uses the original Area 3 resource from V3 quest 11290. It retains regular Rathian's size variation and AI grade with G1 multipliers from 11288. Both external and embedded quest resources change. GU's boss setup at 0x3aadcc and route copy at 0x3aa0d8 are checked using decoded records.

### Parts and calls

- Wii U em_status00 supplies the base stagger thresholds of 130 for the head and 120 for each wing. The head check at 0x23372ac requires rank 3. Each flint check at 0x2333130 and 0x2333144 requires rank 1. GU 0x99f98 combines both wing ranks for the reward flag. The display callback updates draw pairs 1/2, 6/7 and 8/9 using the matching damaged geometry and UVs in the original texture atlas.
- `calls_r8.py` uses four existing module call sites and an extra zero-initialized page at module +0x253000. Each actor reads its own state. The long call releases at motion tick 360. The wing display releases at tick 219 of its second phase. There are 93 additional six-percent choices in eligible ground decisions. Existing direct flint weights stay intact.
- GU 0xb75b0 queues travel with reason 7. A busy Rathian has up to 1,800 update ticks to accept the request. The travel cooldown is 4,500 ticks. Buffs have a separate 900-tick cooldown and a 2,700-tick duration for attack and defense. Buff timers use the actor's own time step. The code restores a saved rate only if the active rate still matches its own write. No extra audio files or IPS edits are required.
- The tests exercise the packaged ARM instructions and portions of the supplied executable on synthetic records. See `Verification.txt` for boundaries. To reproduce the installable merged ZIP, run the following command with a new output path.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R8/Qurupeco-G1-R8-V3-patch.zip out/Qurupeco-R8/MHGU-V3-Qurupeco-G1-R8.zip
```

## Revision 9

Use the same project inputs with the R8 cumulative patch and manifest in `out/Qurupeco-R8/`. The expected R8 patch SHA-256 is `33680bb1a86f93c5e26d7012d43f05f0172b853d08b82b95ea6205b2d6f03b5a`. The build uses the project's existing `tools/sbc.py`. The preview requires the earlier renderer setup.

```sh
python peco/revision9.py
python peco/test_r9.py /path/to/exefs/main
python peco/compare_r9.py
python peco/preview_r9.py
```

The R8 update changes four files. The cumulative ZIP now contains 45 files because the shared stage replaces an existing V3 file. The merge tool accepts either cumulative version with its matching manifest.

### Player transitions and the ruin

`plains_r9.py` reads 12 area pointers and 40 rows from the supplied MH3U executable. The two 11 to 7 rows share a cylinder, facing and horizontal destination. The return uses the upper of their two floors with GU’s five-unit landing clearance. Displayed Area 7 is internal slot 9. This also explains the internal area labels in the R8 movement notes. The original monster movement and patrol resources carry over.

The manifest records all 39 distinct exits in `r9.zones` using displayed numbers and [X, Y, Z, radius, height]. Thirty-two cylinders match MH3U exactly. The following seven have adjustments.

| Exit | Reason for adjustment |
|---|---|
| Camp → 7 | Widen the rim so the exit can be reached before the edge of the walkable approach. |
| 5 → 6 | Fit the trigger to the passage and separate it from the nearby path to 7. |
| 6 → 5 and 6 → 7 | Extend each opening to the last safe part of its approach. |
| 7 → 11 | Keep the upper threshold and fit the trigger to the landing, clear of the lower floor and ramp to 2. |
| 10 → 11 | Use the original horizontal center with a smaller radius and reachable height. The MH3U sand-fall event takes the player below the GU floor. |
| 11 → 10 | Put the trigger on the near side of the solid return chute. |

The wall editor follows the V3 Tundra collision setup. It uses the native camp wall contact, lateral mask and reverse-facing pull-up strip. It retains the ten original wall sections under the ruin and rebuilds the polygon bounds and grid. The other 59 collision resources and all monster, gathering and display records remain untouched.

### Neck and quest board

`FITS` contains fixed-point offsets and joint weights for the narrow bands of skin linking the throat and the inflatable sac. They were fitted against the surrounding mesh in contracted poses and the original surface in expanded poses. The two throat states use the same correction, including mirrored and duplicate vertices. The verifier projects the two inner rings onto the line between the unchanged neighbors at five locations in every stored frame. A negative result indicates reversed order along that line. This check cannot detect every possible lighting or blending artifact.

Both quest data copies clear the second icon byte at offset 215. The actual spawn rows, resource links and objective remain byte-identical to R8. The diagnostic runs GU boss setup and board tests separately.

For an optional merged mod use a new output path.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R9/Qurupeco-G1-R9-V3-patch.zip out/Qurupeco-R9/MHGU-V3-Qurupeco-G1-R9.zip
```

## Revision 10

Use the inputs above and keep the R9 cumulative patch and manifest in `out/Qurupeco-R9/`. The expected patch SHA-256 is `a96c393f9ef2e6b682025195094bd18b5b2175969787cf58e7f20bfa4e0576c9`.

```sh
python peco/revision10.py
python peco/test_r10.py /path/to/exefs/main
python peco/compare_r10.py
```

The builder produces a one-file update, a cumulative V3 overlay, a matching rollback and a manifest. To create a merged ZIP optionally run the following with a new output path.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R10/Qurupeco-G1-R10-V3-patch.zip out/Qurupeco-R10/MHGU-V3-Qurupeco-G1-R10.zip
```

### Corrected travel checks

R9’s offline check treated the stored Y as a lower bound. MHGU 1.4 uses the center. Both the player travel loop and the position query calculate the limits as Y − height/2 and Y + height/2. All five Area 4 triggers in R9 had an upper limit of zero. Three of their sampled approaches rise above it. The two downhill approaches can still register farther along the passage. The test compares both revisions at the same depth past their respective edges and also tests the old triggers at the new, closer positions.

Use `r10.zones` in the manifest for the installed map. Earlier revision keys record the build history. R10 restores the positions, radii and heights of 38 V3 passages. The 7 → 11 trigger is centered at (−2250, 305, 2335) with radius 630 and vertical limits 195 to 415. This keeps the lower level clear and gives the hunter about 277 units of horizontal space after arriving from 11. R9's climb geometry, all hunter arrivals, MH3U-facing directions and monster navigation are preserved.

`test_r10.py` rebuilds synthetic stage records from the final archive. It runs MHGU’s point query and player transition loop using the supplied executable and the packaged V3 camp exception. Tests resolve the Sandy Plains descriptor for quest 11165 and verify both the requested destination and area-change flag. The terrain tests sample all entry points, five parallel lines per exit, 20 directed paths through Area 4, and the two levels of the Area 7 ruin. The approach lines use offsets of 0, ±35 and ±70, 32 floor samples each, and at least 60 units of clearance at chest height. Player state, access permissions, configuration switches and manager objects are simulated. These checks stop before the game loads a new room.

## Revision 11 · Crimson Qurupeco

Use the original V3, PreWater, MHGU 1.4 and Wii U inputs above. Supply the pinned R10 cumulative patch as `out/Qurupeco-R10/Qurupeco-G1-R10-V3-patch.zip` (SHA-256 `01e71e338cda4a464e09844f58942b6fdde3d3c03dc876bc90625d10a64323f7`). If using a partial RomFS cache, include the island quests 11357 and 11478, the original `arc/enemy/em001_00.arc` and `loc/arc/stage/map_com/m06.arc` alongside the R10 inputs. Previews use the same renderer as previous releases.

```sh
python peco/crimson.py
python peco/test_crimson.py /path/to/exefs/main
python peco/compare_crimson.py
python peco/preview_crimson.py
```

`crimson.py` builds the 44-file incremental update, 85-file cumulative overlay, four-file recovery ZIP and manifest in `out/Crimson-Qurupeco-R11/`. For an optional merged install on a machine with enough space, choose a new output path and run

```sh
python peco/merge.py "$PECO_BUILD" out/Crimson-Qurupeco-R11/Both-Qurupecos-G1-R11-V3-patch.zip out/Crimson-Qurupeco-R11/MHGU-V3-Qurupeco-G1-R11.zip
```

### Implementation

- `crimson.py` converts the em051 model, skins and hitzones, checks the R10 bone layout, reapplies throat and nose corrections, sets both clap contacts to the GU Thunder code 0x41 and redirects event 880 to the electrical effect. The compact spit, attack windows, calls and 125% quest size carry over from R10.
- `island.py` uses native map 6 and stock spawn records. The private actor has island area links, feeding data, area mask 0x1ac, nest and area choices from a GU flyer. The test compares them against the guest Rathian and checks the two common patrol indexes and sky points. Sandy Plains redirects stay specific to the regular quest.
- `crimson_runtime.py` extends the existing V3 quest, actor, icon, calls, equipment, history and loot handlers. Quest 11166 uses private actor em008_13 with Monster List row 171, name 304, Notes 269 and icon 249. The original quest keeps em008_12. Both quests use the native Kut-Ku objective identifier.
- `crimson_gear.py` adds materials 3322–3325, armor series 1422 and 1423, and one weapon per supported class. The builder checks source mesh numbers, text offsets, vacant model slots and available table space.
- `test_crimson.py` reads the packaged files and runs ARM code against simulated actors and save images. `compare_crimson.py` streams the complete V3 install and compares both update paths. See [R11.md](R11.md) for the live checks still needed.

## Revision 12 · Roaming Nargacuga

Keep the R10 and R11 cumulative patches in their original output folders and the R11 manifest alongside its patch. Use the same environment as R11. The partial RomFS cache also needs the original `arc/enemy/em037_00.arc` and quests 837, 10223, 10637 and 11470, including the 11470 quest header.

```sh
python peco/revision12.py
python peco/test_r12.py /path/to/exefs/main
python peco/compare_r12.py
```

R12 uses 11470's regular Nargacuga spawn and the prior G1 guest multipliers. The guest callback only accepts species 37 for quest 11166 and species 1 for 11165. The island guest can start a trip from Area 6, while Crimson's five call destinations are unchanged. The R11 update replaces the module, quest archive, header and link. The builder also produces the direct R10 update, cumulative V3 patch and rollback to R11. See [R12.md](R12.md).

## Revision 13 · Wing sparks

Use the R12 environment and keep its cumulative patch and manifest in `out/Crimson-Qurupeco-R12/`. The effect readback uses the supplied PreWater `efxpreview` decoder. Blender is only needed for optional renders.

```sh
python peco/revision13.py
python peco/test_r13.py /path/to/exefs/main
```

The builder extracts just the two branching arc models into a private effect for Crimson’s event 880. Each has a single finite alpha envelope and no held flag. The callback in quest 11166 starts the forward effect at tick 28 and the retreat effect at 46. The one-tick rise puts first visibility at the first close wing pose of each animation. The test checks the generated particle schedules, mesh positions, event requests and unchanged damage windows. See [R13.md](R13.md) for installation.

## R14 · Crimson neck and both equipment sets

Keep the R13 cumulative ZIP and its manifest under `out/Crimson-Qurupeco-R13/`. Use the original Wii U and GU sources and the same environment as R13.

```sh
mkdir -p work/peco
g++ -std=c++17 -O3 -fPIC -shared peco/render.cpp -o work/peco/tri.so
python peco/revision14.py
python peco/test_r14.py
python peco/preview_r14.py
```

The supplied Cafe TEX files for these models use format 12 with explicit BC2 alpha. R14 unpacks each low nibble first. It fits BC4 blocks for the alpha in BC3 and the separate gloss plane, retaining each material's cut threshold. The RGB blocks and native GU skin and environment maps remain intact. Follow this conversion for future ports using this format. The earlier revisions remain reproducible with their original checksums.

`FITS` stores the baked weights for 56 interior vertices on each of Crimson's throat meshes. The fit minimized sharp changes between adjacent triangle normals with penalties for displacement and reversing the five R9 strips. The test counts adjacent pairs opening past 120 degrees across every frame and compares the results with R13. These counts measure mesh curvature, not the number of visible glitches. The render test compares the hammer's silhouette against the original MH3U mask from the same camera. See [R14.md](R14.md) for installation.

## R15 · Crimson throat sac

Keep R14's cumulative patch and manifest together under `out/Crimson-Qurupeco-R14/`. Use the same environment and renderer as R14, with the supplied MHGU 1.4 main.

```sh
python peco/revision15.py
python peco/test_r15.py /path/to/exefs/main
python peco/preview_r15.py /path/to/exefs/main
```

The model has two sets of texture coordinates for its throat meshes. The R8 visibility pass cleared group 5 on every update. R15 generates 18 intervals from joint 131's scale in the retimed R14 clips. For quest 11166 the parts pass reads the current motion and fractional frame and selects group 5 at or above double scale and group 4 otherwise. It keeps the existing beak and wing checks. The module stores no extra state. The test runs the packaged callback on synthetic actors and checks its output against joint transforms for every frame. See [R15.md](R15.md) for installation.

## R16 · Sandy Plains scenery

Keep the R15 cumulative ZIP and its manifest in `out/Crimson-Qurupeco-R15/`. Keep the R9 inputs for the original route comparison. The builder reads the same V3 and Wii U sources as the earlier releases. It reuses the mesh encoder in the supplied `tools/prewater_src/Sandy-Plains-v8/src/tower.py`. The stage-only ZIP is ready to apply over R15. See [R16.md](R16.md) for the alternative packages.

```sh
python peco/revision16.py
python peco/test_r16.py /path/to/exefs/main
# Optional preview requires EGL, DejaVu Sans, FFmpeg and ModernGL
python -m pip install moderngl==5.13.0
python peco/preview_r16.py
```

The input is the Wii U daytime `m02` map. The twelve internal slots map to displayed camp, 1, 2, 3, 4, 5, 8, 9, 10, 7, 11 and 6. `plains_r16.py` matches each texture path and material name, including object and material numbers for flattened props. It converts linear keys and periodic ramps to GU autoplay loops, reverses V for the converted coordinates and retains the original cycle durations. The earlier water loops, baked panoramas and non-linear or sprite animations are left alone.

The new mist draws append to the existing meshes in camp and Areas 9 and 10. Their source alpha masks are encoded in BC3. Area 8 restores the source ground layer's vertex opacity. The heat scheduler uses the MH3U map scale, speed, strength and bias on existing GU keys. GU has no corresponding map-offset track here. Area 1 reuses an unused helper model and the scheduler's existing object class. The two MH3U bird meshes move together on a 2,400-tick path scaled to the port's draw distance. Their atlas cell is isolated before mip generation.

For a manual merge into a new mod ZIP, pass the cumulative R16 patch and leave its `build.json` alongside it. The expected result contains 5,762 files.

```sh
python peco/merge.py "$PECO_BUILD" out/Sandy-Plains-R16/Both-Qurupecos-Sandy-Plains-R16-V3-patch.zip out/MHGU-V3-R16.zip
```

## R17 · Regular Qurupeco in Sandy Plains

Keep R16’s cumulative ZIP, manifest and optional no-shimmer ZIP under `out/Sandy-Plains-R16/`. Use the same V3, Wii U and MHGU sources as above. The regression tests also read the R9 and R10 cumulative builds and use the supplied MHGU 1.4 main. Build from the repository root.

```sh
mkdir -p work/peco
g++ -std=c++17 -O3 -fPIC -shared peco/render.cpp -o work/peco/tri.so
python peco/revision17.py
python peco/test_r17.py /path/to/exefs/main
python peco/preview_r17.py
python peco/check_install_r17.py
```

The builder verifies the cumulative R16 digest, then changes only three paths. In both copies of quest 11165, boss 0 uses size 135 at byte 109 and variation table 0 at byte 111. The V3 quest 11491 notes document that table as a single 100% roll. The cumulative manifest retains the Crimson allocation fields at the top level. Read `r17.quest` for the edited hunt.

The regular em008_12 model shares Crimson's throat geometry, bind transforms and motion keys. The builder verifies that correspondence before reusing the R14 weights. It keeps the R9 positions and UVs and converts the two alpha channels from MH3U em003. The test reopens the packaged files, measures the five strips and adjacent face angles across all clips, then reads each hunt’s size from its own quest data when simulating contacts. The preview applies those same sizes to the full models and uses identical magnification for the throat detail.

The browser checker generator uses just Python’s standard library. It embeds the R17 patch hashes, the three previous versions and the three alternate R16 room hashes into a single HTML file. See [R17.md](R17.md) for how to check a local folder.

For a single merged mod ZIP, run the following with a new destination. The result should contain 5,762 files.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R17/Qurupeco-R17-Complete-V3-Patch.zip out/MHGU-V3-R17.zip
```

## R18 · Prevent the host ear controller from stretching the throat

Keep R17’s cumulative ZIP and manifest together under `out/Qurupeco-R17/`. Use the earlier V3, MH3U, MHGU and renderer setup. Regression checks also read R10’s cumulative archive. Generating the optional offline installation checker needs the R16 manifest and its three-room no-shimmer ZIP.

```sh
python peco/revision18.py
python peco/test_r18.py /path/to/exefs/main
python peco/preview_r18.py /path/to/exefs/main
python peco/check_install_r18.py
```

The MHGU 1.4 em008 ear pass at `0xd53f64` uses the actor’s remap table when accessing logical joints 132, 133 and 134. In R17 the first two resolved to physical slots 33 and 43, the throat helpers. The ordinary animation preview skipped the ear pass. Its output could look clean while the live actor had a protrusion.

In both models R18 swaps logical IDs 132 ↔ 135 and 133 ↔ 136 in the bone list, remap table and every affected track descriptor in all four LMT banks. The mesh continues to use the same physical slots. The ear pass now targets slots 40, 41 and 39, which are leaves attached to the skull with zero references from any vertex. This holds because the earlier bill fixes removed the original flare influences. Recheck this condition before replacing the model or changing the bill. Joint 131 still drives inflation. The archive builder leaves the model’s positions, weight and index streams, inverse binds, UVs, materials, animation samples, timings and events intact.

The test restores logical IDs in memory and requires every other motion byte to agree with R17. It resolves each old and new descriptor to its original physical joint. The ARM harness uses the supplied `main`, the em008 virtual table, the game’s joint reader and writer, synthetic actor storage, a controlled ear clock and host sine and cosine functions. Tests cover 61 timer values. They compare all non-ear world transforms across every frame with the ear controller at 0, 30 and 60. Six poses also compare the maximum vertex displacement from the authored throat animation, including the final frame of motion `0x311`. The comparison image uses timer 0 to reproduce the flap. See [R18.md](R18.md) for installation and in-game checks.

For an optional single merged mod ZIP, run the merger below with an unused output path. It expects 5,762 files.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R18/Qurupeco-R18-Complete-V3-Patch.zip out/MHGU-V3-R18.zip
```

## R19 · Consecutive Qurupeco hunts

Keep the R18 complete patch and its build.json in `out/Qurupeco-R18/`. The tests use the original setup, the R10 and R17 complete patches, the supplied 1.4 main file and the user's MH3U data. The offline checker uses manifests through R19 plus the optional R16 patch. The preview uses the existing mesh renderer. Run from the project root with Python assertions enabled.

```sh
python peco/revision19.py
python peco/test_r19.py /path/to/exefs/main
python peco/preview_r19.py /path/to/exefs/main
python peco/check_install_r19.py
```

The loader adapts the paired-quest logic from the supplied MH3uV3 source, particularly `tools/prewater_src/mh3uv3/baleful/v05/isolate.py` and its manifest and routing checks. The pinned R18 archive has 545 common resource keys between the variants. Twelve have differing payloads. Twenty keys per archive get private paths, including the associated material and effect references. The common paths that remain must have identical contents. Model bytes and all four motion banks stay identical to R18 within each variant.

The module resolves 11165 and 11166 using the active quest when the posted and active IDs identify different members of this pair. It accepts the native actor and either previous private ID. The file lookup matches path hash and resource type after the existing V3 rewards handler. The branch preserves the old handlers for unrelated or absent resources. The shell list in row 525 resolves slot 174 to the local effect in row 365, with the stamina projectile dependencies and Crimson helper included.

The replay runs the packed module and the supplied game's original file lookup against a first-loaded-wins resource manager. The test models the unrelated base quest overrides as empty. It submits game file IDs from the supplied executable and exercises the fifteen direct file mappings as well as the resources bound by name. The R18 control retains green on the second hunt. For R19 the harness keeps both archives resident, checks both hunt orders and changes the posted and live quest IDs independently. The neck tests use R19's selected resources and compare against R17, retaining the R18 label for its identical joint and motion data. A real game session is needed to confirm live resource lifetimes.

To merge into a new single-mod archive, use a fresh output path with sufficient disk space for the existing mod. The merger expects 5,762 files.

```sh
python peco/merge.py "$PECO_BUILD" out/Qurupeco-R19/Qurupeco-R19-Complete-V3-Patch.zip out/MHGU-V3-R19.zip
```

## R20 · MH3U Village and Hub High Rank

Build R19 and its prerequisites first. Keep the original V3, Wii U data, GU RomFS, representative R16 and R17 manifests, and R18 and R19 complete patches available. The R19 input is pinned to `5b059cb1c260dbe1dd57a468b1b63b301b35d9982897786cc1110db8cfb4ed26`. From the project root with the environment described above, run

```sh
python peco/highrank.py
python peco/test_hr.py /path/to/exefs/main
python peco/preview_hr.py
```

The output is in `out/MH3U-High-Rank-R20/`. The update includes four replacements shared with R19 and 480 new files. The complete patch has 577 files. The optional merger expects 6,242 files and a fresh destination.

```sh
python peco/merge.py "$PECO_BUILD" out/MH3U-High-Rank-R20/MH3U-R20-Complete-V3-Patch.zip out/MHGU-V3-R20.zip
```

`hr_data.py` associates V3 actors with new IDs, the two MH3U QTDS references and armor and material records. `hr_quests.py` keeps named dependencies intact while substituting High Rank parameters, reward tables and command banks. `hr_module.py` appends 24 board entries after the R19 list, defers unlocks to native same-tier checks and maps the new IDs to existing handlers only for the relevant mod lookups. The numeric IDs of the new hunts remain separate for clear flags and rank-specific data. The new carve and command lookups rely on the game loading the quest's private resources. The tests provide a simulated resource manager, so live load timing still requires playtesting.

`hr_gear.py` matches existing items using the numeric item rows and their paired name and description indexes. It appends 28 items and 24 armor series, with 60 shared forge rows and 72 shared upgrade rows. The 240 player archives use separate model IDs. The test reads packed files back, checks the supplied game's file IDs, runs ARM code with synthetic objects, verifies the previous G1 routes, and exercises the four new Qurupeco quests. See [R20 installation and quest guide](R20.md) for scope and limits.

## R21 · High Rank board order

Keep the R20 complete patch, checker and build manifest in their output directory. The builder verifies the pinned R20 ZIP and module before writing a separate R21 directory.

```sh
python peco/board_r21.py
python peco/test_board_r21.py /path/to/exefs/main
python peco/preview_hr.py --r21
```

The builder extends the V3 display table from 222 to 246 rows within the original capacity of 255. It resolves already-inserted quests to their original anchor and uses the stable order of rows sharing that anchor. All 1,809 entries in the save-indexed quest group stay in place. Ten hunts change the star byte in both the loose and packed headers. The module uses the new tier's availability reference and adjusts the clear-award calculation for those IDs. The command banks, difficulty parameters, rewards and equipment are unchanged.

The tests run the packaged board logic against the supplied quest list, compare both sides with R20, remove selected resources to test partial availability, and execute the displaced 32-bit award instruction. They also check exact rollback, underlying quest dependencies, R20 gameplay hooks, synthetic equipment saves and both Qurupeco orders. For the exact placements see [R21 quest guide](R21.md).

```sh
python peco/merge.py "$PECO_BUILD" out/MH3U-High-Rank-R21/MH3U-R21-Complete-V3-Patch.zip out/MHGU-V3-R21.zip
```

## R22 · High Rank armor

Keep the complete R19, R20 and R21 patches and the R21 checker and manifest in their original release directories. Use the same V3, GU RomFS and MH3U inputs as R21. The test and preview use the local triangle renderer.

```sh
PYTHONPATH=peco python -c "import build; build.compile_renderer()"
python peco/armor_r22.py
python peco/test_armor_r22.py /path/to/exefs/main
python peco/preview_r22.py
```

The outputs go to `out/MH3U-High-Rank-R22/`. The builder pins the input ZIP and verifies all existing hashes. Helmet edits are confined to the two visibility halfwords in each of 32 XFS entries. Armor series 1424–1447 keep their IDs. Defense and upgrade limits come from bytes 104–107 of the reference series. The upgrade table has 126 paired rows from 5607 through 5732 in two consecutive entries of 66 and 60 rows. Preserve the two entries in order. Either entry alone fits the V3 loader's 4,096-byte buffer including 64 bytes of padding. A combined entry exceeds the buffer.

The test loads the supplied MHGU 1.4 executable and executes its record parsers on zeroed objects with a simulated reader. It verifies the exact number of consumed bytes, decoded fields, all 1,380 per-piece values, item requirements, R21 board order, quest routes and synthetic save round trips. The hairstyle tests read 30 actual hair archives per character model and all 32 visibility entries per helmet. The previews approximate the rest pose and lighting. See the [R22 guide](R22.md) for installation and upgrade details.

```sh
python peco/merge.py "$PECO_BUILD" out/MH3U-High-Rank-R22/MH3U-R22-Complete-V3-Patch.zip out/MHGU-V3-R22.zip
```
