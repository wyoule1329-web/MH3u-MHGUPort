# Gigginox G2 v2 | The Creeping Venom

Source kit for the supplied PreWater v4 and Jhen G4 v6 mod. This kit includes no game archives, finished models or game executable. The two playable update ZIPs are separate. Build in a new directory with the original inputs. Use Python 3.11 or newer. All scripts run locally and require no network once dependencies are installed.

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

## Implementation

* hunt.py, title.py and hooks.py register regular Hub G2 quest 11162. It borrows the Tundra mapping of Thin Ice. The mod selects em003_12 for this quest and saves roster slot 168 under the private ID 0x0c03. The shared runtime class remains 003. The scene checks and the duplicate cell redirect are in hooks.py. icon.py copies the original em004 portrait from MH3U into both sheets in the existing color scheme.
* motion.py, phases.py, timing.py and wrists.py adapt 59 MH3U clips across 132 GU slots. The last column of motions.csv names the source clips in order. Each ID is bank × 100 + slot. Two retreat combos carry the airborne arc in the local root. The forward press uses a retimed world channel with its original endpoint. Both roar slots match the MH3U frame 106 cue.
* voice.py wraps 43 DSP streams from the player's MH3U em004 sound archive and adjusts selected animation cues. The coefficient tables and payloads are compared against MH3U. skin.py selects the purple body, changes the sac material and copies the 0.70 scale. This is a static palette.
* combat.py converts selected Wii U attack shapes and uses MH3U ground choice ratios to reweight ten GU branches. The association between actions and groups is approximate. GU keeps its native Khezu runtime class, targeting, state transitions, attack windows and projectile logic. Egg laying, Giggi spawning and automatic skin changes are absent.
* v2check.py reads back the packed resources. upgrade.py checks the two builds and emits a patch containing only the actor archive and both icon sheets. Use it from the build output directory with the paths to matching v1 and v2 ZIPs. It rejects any difference outside those paths.

```sh
python "$SRC/upgrade.py" "/path/to/Gigginox-G2-v1-for-Jhen-v6.zip" Gigginox-G2-v2-for-Jhen-v6.zip
```

* actor.py and fx.py convert the model and map hit volumes, part states, poison and effects. travel.py reads actual paired gates from m38 and restricts transitions to the five original rooms. drops.py assigns the private loot pools. gear.py and outfit.py add direct-forge entries, with no separate weapon upgrade chains. Game balance and prices are custom. New equipment descriptions and Notes use English for all language slots.
* checks.py and placement.py run the supplied mod code with simulated game services. validate.py, materialcheck.py and armorcheck.py test the resulting archives, tables, routes and models. None of these tests runs a live quest.
* Optional preview on Linux with a C++ compiler, after the main build. Run these from the build directory, replacing SRC with the absolute source directory and setting GIGGI_V4, GIGGI_JHEN, GIGGI_ROM and GIGGI_WUA to the original four absolute paths.

```sh
g++ -shared -fPIC -O2 "$SRC/inspector.cpp" -o inspector.so
python "$SRC/preview.py"
python "$SRC/floorcheck.py"
python "$SRC/roar.py"
python "$SRC/reel.py"
```

This writes PPM previews using the converted vertices, poses and diffuse maps. The armor views omit the player body. Each weapon category shows its main model. The render does not simulate GU lighting, cloth or effects.

floorcheck.py samples the actual skinned mesh. The log shows vertical extremes in unscaled model coordinates and their motion frames. Zero is the local ground plane. Some wing clipping remains, particularly in sleep transitions. The optional reel needs ffmpeg with libx264 and Open Sans TTF files. Set FONTDIR to their directory if needed. It uses selected voice samples and rendered model poses. It omits the map, projectiles, effects and live gameplay.

## Credits

Built on the supplied Ashen / PreWater v4, Venom4 and Jhen v6 scripts and model converters. See UPSTREAM-CREDITS.md, LICENSE and ref/LICENSE for original project credits and GPL terms. All game assets are supplied separately by the user.
