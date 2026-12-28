# Gigginox G2 v4

This kit builds the five-file update to The Creeping Venom (11162) on the existing v3 mod. See Install.txt for Suyu installation and gameplay limits. The game archives and the v3 mod are separate inputs.

## Rebuild

Use Python 3.11 or 3.12 with assertions enabled. The reference run used Linux and Python 3.12. Run these commands from the extracted kit. Choose a new output folder.

```sh
python -m pip install -r requirements.txt
python build.py --v3 "/path/Gigginox-G2-v3-for-Jhen-v6.zip" \
  --wua "/path/MH3U.wua" --zamite "/path/romfs.zip" --out build-v4
```

The v3 input can also be an installed directory containing both exefs and romfs. The earlier one-file v2-to-v3 patch lacks three required files. The four v3 hashes are in inputs.json. The WUA input supplies MH3U Wii U data under nativeCafe. For the host, use the supplied MHGU ROMFS ZIP or the extracted romfs/nativeNX/arc/enemy/ems044_00.arc. The builder checks the host hash. It writes the upgrade ZIP, its hashes, the conversion table and the validation log under the output directory.

To make the optional offline preview, use Open Sans Bold and Semibold TTF files in /usr/share/fonts/truetype/open-sans or set FONTDIR to their directory.

```sh
SRC="$PWD"
export GIGGI_WUA="/path/MH3U.wua"
cd build-v4
g++ -shared -fPIC -O2 "$SRC/inspector.cpp" -o inspector.so
python "$SRC/gallery.py"
```

## Implementation

- match.py redirects the small monster archive and name only for 11162. It reuses one area 5 group and both area 6 groups within the existing six-species limit. It appends name 301 to seven text tables. The normal Zamite archive stays untouched.
- gi4.py converts the supplied MH3U em026 rig, mesh, texture, motion and sound data into ems044_12.arc. It adapts the contact volumes and carve tables to the new actor. See reference/giggi.csv for the 67 action slots.
- finish4.py builds the pale skin and two separate damage maps for skin and ruptured glands. The head, belly and tail use their own mesh regions with the damage pair. The native Angry_Start, Angry_Repeat and Angry_End tracks tint the material and restore the neutral color.
- clutch4.py puts the two sac models and three animated larvae on five extra bones. Bank 2 slot 3 uses aimed spit with release at tick 170. Slot 12 lays the clutch without poison contacts. Slots 28 and 37 use stationary poison bursts at ticks 130 and 114. Sac animation cannot create independent enemies. The quest provides the live Giggi separately.
- checkmatch.py simulates the routing changes. newreview.py checks the packed archives, samples the transforms and verifies the split between clutch, bomb and spit. reference/ contains the run outputs. The separate v3 regression suite was run on the merged release using the prior project workspace.
- gallery.py renders selected states directly from the two converted archives using inspector.cpp. The poses, damage state and rage tint are selected for comparison. The gallery cannot confirm transitions or event dispatch in the running game.

See LICENSE, ref/LICENSE and UPSTREAM-CREDITS.md for the upstream notices.
