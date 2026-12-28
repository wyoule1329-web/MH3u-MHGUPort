# Gigginox G2 v3 | The Creeping Venom

Source kit for the supplied PreWater v4 and Jhen G4 v6 mod. This kit includes no game archives, finished models or game executable. Install archives are distributed separately. Build in a new directory with the original inputs. Use Python 3.11 or newer. All scripts run locally and require no network once dependencies are installed.

## Build and verify

```sh
python -m pip install -r requirements.txt
python build.py --v4 "/path/to/PreWater-v4.zip" --jhen "/path/to/Jhen-G4-v6-Update.zip" --rom "/path/to/MHGU-ROMFS.zip" --wua "/path/to/MH3U.wua" --out build-g2
```

* Use the original PreWater v4 install ZIP with one top-level mod directory. The v6 input is the cumulative Jhen update with Patch/exefs and Patch/romfs.
* Use the supplied Switch RomFS ZIP containing romfs/nativeNX, including the original em003_00 archive, common.arc, resident.arc and 1,849 quest headers. A reduced ZIP containing the headers and those two common archives also works when you supply the original enemy archive with `--khezu /path/to/em003_00.arc`.
* Point --wua at the original Wii U WUA file, extracted from its outer ZIP if needed. The build reads em004, nativeCafe models and textures, messages, quest 11626 and the matching item and gear tables. It checks versions before patching. No save is used.
* The output directory must be new. The build writes intermediate game data there. Keep that directory private. ImageMagick 7 is optional for the loose PNG from the installed atlas.
* A successful run produces the two install ZIPs, verification log, hashes, manifest, recipe list and a motion map. Compare the results with the files in reference/. ZIP compression can vary by platform. Compare the per-file hashes in manifest.json if archive hashes differ.

## Upgrade from v2

Set SRC to the absolute path of this source directory. Inside the new build output, run the following command with a matching v2 release.

```sh
python "$SRC/upgrade.py" "/path/to/Gigginox-G2-v2-for-Jhen-v6.zip" Gigginox-G2-v3-for-Jhen-v6.zip
```

The command also works on a matching pair of 121-file cumulative releases. It requires both file sets to match and checks that the only changed path is romfs/nativeNX/arc/enemy/em003_12.arc. It writes the single-file upgrade ZIP and upgrade.json. Compare the latter to reference/upgrade.json. Install.txt covers installation and rollback.

## Implementation

* hunt.py, title.py and hooks.py register G2 quest 11162. Roster slot 168 uses private ID 0x0c03. The icons, quest, tallies, reward tables, roster and gear are preserved from v2. The full overlay retains the ten direct-forge armor pieces and six weapons, custom prices and English descriptions across language slots.
* skin.py sets the light em004_01 body as the default with a cool tint. The m03 material uses native albedo keys for Angry_Start, Angry_Repeat and Angry_End. The v2 violet em004_02 body is selected for rage. The scale remains 0.70 with quest size variation.
* motion.py, timing.py, phases.py, wrists.py and wings.py adapt 61 original motions to 132 slots. In motions.csv each source ID is bank × 100 + slot. Seven sustained travel and jump slots use the two-beat loop from MH3U clip 17. Landing uses clip 25. Both roar slots retain the v2 voice timing.
* brood.py converts the MH3U em004 group 16 sac and two poses of the em026 Giggi. vapour.py replaces the private lightning effects with smoke and adds the clutch, hatch and poison bomb events. In combat slot 12, clip 250 shows the sac from frame 73 and the hatch from frame 114. Slots 3 and 37 combine clips 26 and 33 with bomb cues at 140 and 64 and burst cues at 170 and 94. The hatch emits three moving models. These effects cannot be damaged. The Giggi cannot independently move toward targets or attack. The bomb uses the monster's timed poison contact.
* combat.py and reach.py adapt the attack geometry, 24 contact intervals and five projectile volume tables. The GU Khezu controller still handles target selection, action dispatch, movement and projectile logic. Expect some behaviors to differ from MH3U. The changes are private to Gigginox.
* audit3.py compares the original MH3U names, meshes, textures and sound samples against em004, em026 and em052. Regular and Baleful Gigginox share motion, decision and contact data in the Wii U archive. The build imports no Baleful-only sound and has no em052 resource link. Baleful is not added as a playable hunt.
* build.py runs archive checks, material and mesh checks, menu and quest simulations, and the v3 resource audit. Only a live Suyu hunt can confirm the engine dispatches the rage events, effects, attacks and hits correctly.

## Optional offline preview

Use Linux with a C++ compiler, ffmpeg with libx264, and the Open Sans TTF files. Set FONTDIR to the font directory if needed. From the build output, set GIGGI_V4, GIGGI_JHEN, GIGGI_ROM and GIGGI_WUA to the original four absolute input paths.

```sh
g++ -shared -fPIC -O2 "$SRC/inspector.cpp" -o inspector.so
python "$SRC/preview.py"
python "$SRC/floorcheck.py"
python "$SRC/roar.py"
python "$SRC/reel.py"
```

The MP4 shows five offline examples at 60 animation ticks per second. It renders the converted mesh and motion data with diffuse textures, selected sound cues, illustrative smoke and approximate prop placement. The two skin examples are selected manually. The reel omits the environment, live controller, projectiles and damage. The floor log reports vertical extrema in unscaled model units. Some sleep and laying poses can intersect the local ground plane.

## Credits

Built on the supplied Ashen / PreWater v4, Venom4 and Jhen v6 scripts and model converters. See UPSTREAM-CREDITS.md, LICENSE and ref/LICENSE for original project credits and GPL terms. All game assets are supplied separately by the user.
