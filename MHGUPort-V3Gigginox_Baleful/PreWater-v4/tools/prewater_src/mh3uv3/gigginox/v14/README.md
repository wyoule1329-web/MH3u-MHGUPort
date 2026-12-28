# Gigginox G2 v14

This kit builds the three-file update for The Creeping Venom, quest 11162 on the existing MHGU 1.4 mod. See Install.txt for installation and rollback. This kit includes source and checks for the changes since v13. You need the installed v13 files or the three earlier updates.

## Rebuild

Use Python 3.12 with assertions enabled. The release used Python 3.12.14 and zlib 1.3.2. Run from this directory and choose a new output directory.

```sh
python -m pip install -r requirements.txt
python build14.py --v13 /path/to/installed-v13 --out release
```

To supply previous update ZIPs instead, use the following command. The module comes from v13, the private boss archive from v12 and the small monster archive from v11.

```sh
python build14.py --v13 Gigginox-G2-v12-to-v13.zip --v12 Gigginox-G2-v11-to-v12.zip --v11 Gigginox-G2-v10-to-v11.zip --out release
```

The builder checks all three source hashes, assembles and tests the modified module, verifies the reloaded archives and writes the update ZIP and upgrade.json. It does not modify the installed files.

## Body visibility

The main body in v13 shared group 0 with the host monster's visibility controls. The screenshot shows remaining effects and small details while the main body is absent. Offline motion samples show no whole-body collapse. A random in-game fade cannot be reproduced in this environment, so v14 guards both the group and material paths.

Seven primary draws move to group 17. Group 16 remains the alternate body. The initially disabled legacy group 101 mesh stays disabled, sharing group 100 with the other legacy alpha meshes. The first visibility row now includes the private group. After the existing early and late skin updates, the module mirrors the original primary selection to group 17 and restores the opacity of a living Gigginox's two body materials when their CBMaterial descriptors match. The color channels, skin map exchange, rage timing, hitzones, break states and particle effects are unchanged.

## Egg clutch

The three animated hatchlings are part of the boss mesh. They end on motion frames 188 and 230. This update starts the handoff at 166 or 208. The controller samples the current layer-0 frame over a window and latches the action serial and motion. It records which slots were already occupied and spreads the native spawn requests across separate updates. Only the machine controlling Gigginox requests monsters. The policy targets three per hatch with at most five live Giggi in the same room, subject to free slots.

For up to 120 boss updates the controller observes the room even after the move changes. When a new local Giggi appears in a previously empty slot, a terrain probe checks its landing position near one of the three paths. A miss keeps the engine's normal placement. Only a new Giggi receives a one-time position change. Its AI, HP and subsequent movement remain game-controlled. The v13 size routine is unchanged. The patch tracks slot occupancy and does not retain enemy references for later dereferencing.

Missing requests and vacant newborn slots can be retried for up to three passes. Observed deaths are excluded. If the game releases a slot without showing a death state, that loss can look like a missing spawn. If all requests are rejected or all slots are occupied, fewer Giggi may appear. Delayed spawns may affect the observed count. Exact acceptance, position, lifetime and multiplayer behavior depend on MHGU. Room, boss, manager, ownership and hunt changes cancel pending work. The state occupies 76 bytes at module offset 0x251f00 within the existing writable area, beyond the notes entries and SandyFix records. No save fields are added.

## Carves

All five private Giggi body tables are configured for one Monster Essence, MHGU item 539, on a successful carve. This replaces the previous mixed family drops on Giggi only. The boss, quest rewards and original Zamite files are untouched. Carve availability still depends on game state.

## Verification

test14.py executes the assembled code in Unicorn with a simulated monster manager, terrain and game API calls. It checks force-hidden draws, transparency, both hatch motions, timing, placement, retries, kills, full rooms and off-target controls. regression.py, harness14.py and regress8.py cover the existing skin exchange, hitzones, objective and effects. The separate Verification.txt report includes checks against the merged project. No live emulator test is included.

To reproduce the optional geometry checks, point the measurement script at the unpacked update folder.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0
python dimensions14.py /path/to/unpacked-v14
```

The scripts are licensed under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md. The supplied PreWater tools provided the model, XFS and archive readers. The runtime references used were module/game.h, module/nextact.c, the Great Jaggi pack call, the Rusted Kushala material code, and the existing G2 floor query.
