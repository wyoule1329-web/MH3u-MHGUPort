# Gigginox G2 v7

This source kit rebuilds the v6 to v7 overlay locally. It requires the original MH3U Wii U WUA and an existing v6 installation or both prior update ZIPs. The kit contains no game archives. Installation instructions are in Install.txt.

## Build

Use a new output directory and Python 3.12 with assertions enabled. Run in the extracted source folder.

```sh
python -m pip install -r requirements.txt
python build7.py --wua /path/MH3U.wua --v6 /path/installed-v6 --out release
```

The v5-to-v6 ZIP included only the boss archive. When building without an installed mod, supply the v4-to-v5 ZIP as the source of the module.

```sh
python build7.py --wua /path/MH3U.wua --v6 /path/Gigginox-G2-v5-to-v6.zip --v5 /path/Gigginox-G2-v4-to-v5.zip --out release
```

For the optional offline preview, compile the bundled software rasterizer with the following command, then add --preview to the build. Set FONTDIR to the folder containing OpenSans-Semibold.ttf and OpenSans-Bold.ttf if needed.

```sh
g++ -std=c++17 -O2 -fPIC -shared inspector.cpp -o inspector.so
```

## Skin data

The normal and rage sources come from the regular em004 archive. The builder verifies both inputs against the source hashes and transfers the original compressed color blocks across all eleven mip levels, keeping the Switch gloss channel. The mapped body pixels are checked against both MH3U textures. The purple glands and the separate sac and larva tile retain their earlier colors. The remaining 669 resources in em003_12.arc stay byte-identical.

## Runtime

The v6 state check occurred before the monster and engine applied their part visibility settings. A later reset of those settings can leave the normal skin selected. The v7 module retains the early logic and adds a final check in the existing PreWater end-of-parts handler after those settings. The previous frenzy and other monster paths are preserved. In quest 11162 with the base or private boss ID, only the two skin bits change. Level 1 selects the dark group. All other levels select normal. The swap is immediate and does not alter rage buildup, duration or damage.

verify7.py executes the packaged module's late callback with mocked game state, including a simulated reset to normal before each frame. It also checks texture and resource preservation. The scenario illustrates a plausible cause of the v6 symptom. Confirming the live game path, timing and lighting requires Suyu. The supplied preview uses an unlit software renderer.

See LICENSE and UPSTREAM-CREDITS.md for terms and upstream authors.
