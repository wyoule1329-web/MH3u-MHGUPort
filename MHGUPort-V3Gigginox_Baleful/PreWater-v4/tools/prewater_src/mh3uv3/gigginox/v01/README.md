# Gigginox G2 | The Creeping Venom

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
* motion.py and timing.py map 68 distinct source actions into 132 existing host slots. The motion report covers all six banks. The number in the last column is the MH3U bank times 100 plus the source slot. The bake uses the MH3U skeleton, pose tracks and loop phases. The host keeps movement, combat events, attack choice, sound cues and projectile behavior. This is an adaptation. It does not implement the full MH3U AI, egg laying, Giggi spawns or the dark enrage skin change.
* actor.py and fx.py convert the model and map hit volumes, part states, poison and effects. travel.py reads actual paired gates from m38 and restricts transitions to the five original rooms. drops.py assigns the private loot pools. gear.py and outfit.py add direct-forge entries, with no separate weapon upgrade chains. Game balance and prices are custom. New equipment descriptions and Notes use English for all language slots.
* checks.py and placement.py run the supplied mod code with simulated game services. validate.py, materialcheck.py and armorcheck.py test the resulting archives, tables, routes and models. None of these tests runs a live quest.
* Optional preview on Linux with a C++ compiler, after the main build. Run these from the build directory, replacing SRC with the absolute source directory and setting GIGGI_V4, GIGGI_JHEN, GIGGI_ROM and GIGGI_WUA to the original four absolute paths.

```sh
g++ -shared -fPIC -O2 "$SRC/inspector.cpp" -o inspector.so
python "$SRC/preview.py"
```

This writes PPM previews using the converted vertices, poses and diffuse maps. The armor views omit the player body. Each weapon category shows its main model. The render does not simulate GU lighting, cloth or effects.

## Credits

Built on the supplied Ashen / PreWater v4, Venom4 and Jhen v6 scripts and model converters. See UPSTREAM-CREDITS.md, LICENSE and ref/LICENSE for original project credits and GPL terms. All game assets are supplied separately by the user.
