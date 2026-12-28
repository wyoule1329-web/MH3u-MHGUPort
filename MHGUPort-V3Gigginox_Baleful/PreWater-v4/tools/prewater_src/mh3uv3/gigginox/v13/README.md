# Gigginox G2 v13

This kit rebuilds the Giggi update for The Creeping Venom in the MHGU 1.4 mod. Installation and rollback are covered in Install.txt. The kit includes the changes to the v12 module, a builder and tests. It needs your previous release files.

## Rebuild

Use Python 3.12 with assertions enabled in the extracted kit. The release uses Python 3.12.14 and zlib 1.3.2. Choose a new directory for the output.

```sh
python -m pip install -r requirements.txt
python build13.py --v12 /path/to/installed-v12 --out release
```

You can also supply the two incremental ZIPs. The v12 ZIP contains the module and boss archive. The v11 ZIP supplies the same small monster archive used in v12.

```sh
python build13.py --v12 Gigginox-G2-v11-to-v12.zip --v11 Gigginox-G2-v10-to-v11.zip --out release
```

The builder checks the input hashes, assembles the changes, verifies the revised NSO and tests the module extracted from the new ZIP. The release directory receives the one-file update and upgrade.json with before and after hashes. No game files are modified in place.

## How the changes work

The three hatchlings seen in the attack are animated parts of the boss model. They shrink away at the end of the motion. The original visuals stay in place. The new code uses MHGU’s small monster spawn function to request independent, fightable Giggi as those meshes disappear. It never stores an enemy pointer between frames.

In brood13.py the driver runs during quest 11162 in the existing Gigginox frame callback, independently of the effects list. It scans ten monster slots, applies the size correction and counts live Giggi in the current area. Only the machine controlling a live Gigginox can request a hatch. The two frame crossings are 180 on motion 0x20C and 222 on motion 0x401. Each occurs eight ticks before the hatchling geometry disappears. The loop on 0x20C starts after the trigger. A canceled move before that point makes no request.

The call follows the Great Jaggi pack behavior in the supplied PreWater v4 project, monsters/4u/great_jaggi/module/em093.c. The game receives Gigginox’s unit number, area and the small monster ID 0x102C. The existing quest-specific archive selection uses ems044_12.arc for that ID. The engine chooses the exact locations and can reject requests. The code asks for up to three, subject to available slots and a maximum of five live Giggi in that area. Natural despawns and deaths remain under game control.

The shared size routine also runs from the post-parts callback. It covers live Giggi in areas 2 through 6 of this quest. It assigns one absolute model scale and matching size factors, so later updates can correct a controller reset without stacking multipliers. At the chosen scale the movement sample measures about 124 units, within the 122 to 125 units measured on the animated hatchlings. These are model measurements at nominal boss size. The cause of the small size in Suyu has not been confirmed.

## Tests

test13.py executes the compiled ARM callbacks using Unicorn. Engine calls, the manager and actors are simulated. Tests check the arguments sent to the game, skipped frames, room limits, missed or canceled hatches, subsequent actions, and non-target controls. regression.py, harness12.py and regress8.py check the boss skin, hitzones, quest credit and effect requests. See Verification.txt beside the release for the integration checks. Only a live hunt can confirm game acceptance, spawn locations, rendering and combat.

To reproduce the optional posed mesh measurements, supply the same input paths as the builder. The script works with either an installed directory or both ZIP arguments.

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0
python dimensions13.py --v12 /path/to/installed-v12
```

The update scripts are licensed under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md. Archive and model readers derive from the supplied PreWater tools. The engine interfaces follow its module/game.h, module/nextact.c and Great Jaggi code.
