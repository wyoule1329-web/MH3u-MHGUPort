# Tundra transitions v12

The builder expects the active v11 map from the supplied PreWater mod and the user's US MH3U Wii U reference. All inputs are opened read-only. The archive hash guards against overwriting different map revisions. No source game archives are included in this kit.

## Rebuild

Extract the kit, use Python 3.11 or later with assertions on, then run the following in the kit folder. Choose a new output directory.

```sh
python -m pip install numpy zstandard
python build12.py "/path/to/merged-v11" "/path/to/MH3U_US.wua" "./out"
python verify12.py "./out" "/path/to/MH3U_US.wua"
python viewer.py "./out"
```

The first argument to build12.py may also be the previous m38.arc or a mod ZIP with one matching path. An extracted MH3G_Cafe_US.rpx from the matching build also works as reference, with the floor mesh comparison omitted. The WUA input enables the full check. Keep the output separate from the game. Install.txt explains installation and rollback.

## Reference and scope

The supplied Wii U US executable contains paired ten-area tables in the data section. build12.py checks the reference section hash and decodes both sets of big-endian 52-byte records, following the pointer for each source room up to its terminator. Both banks agree for all 28 directed connections. In the mod the Tundra uses map 38 with internal alias 03. The connection records in each SIS name the destination, while the arrival in that destination names the previous area. The builder requires one reciprocal entry for each direction.

All ten converted floor meshes have matching X and Z coordinates with MH3U map 04. Some Y values differ. The port convention is a spawn plane 5 units above the closest local floor. That convention is retained at each original horizontal landing. The exit cylinders use the complete reference position, radius and height. The extra camp arrival with source 255 is independent and unchanged.

A straight floor trace from the Area 5 landing toward 7 hit overlapping wall faces before the reference boundary. tunnel.py opens only a local channel through that approach, with two short lateral boundaries ending inside the cylinder. It keeps the single-part bounding volume, rebuilds polygon bounds and the cell index, and leaves ground, camera and projectile collision alone. No changes are made to AI, animations, stage aliases, quest logic, monster routing or other game files. Other archived resources retain their compressed payloads.

## Checks and limits

verify12.py compares every embedded file against the rollback and confirms only the ten area records and one wall resource change. It checks each exit against both reference banks and walks three sampled paths per exit, with walls sampled at 30, 80 and 150 units above the floor. It follows the open bend on 9 to 8. Separate checks follow each landing's heading, connect to the prior interior point, and verify arrival clearance from all active triggers. The 26 non-camp monster links have paired anchors, and Barioth retains its existing additional routes. The tests do not simulate real-time AI or the game engine.

Tundra-Positions.html, created by viewer.py, is an offline position viewer. The diagram uses a wall cross-section at a single height and local X/Z coordinates. The triangle points into the selected source room as it would when returning from the destination. The printed route report instead gives the landing gap in the destination. Area 0 denotes camp.

Code is licensed under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md. sbc.py and xfs.py come from the supplied Definitive Edition project. wua.py comes from the supplied port tooling. The software license does not cover game assets.
