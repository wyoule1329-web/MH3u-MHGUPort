# Tundra exits v13

This source kit rebuilds the single-map update and checks it against the
converted floor and wall data. See Install.txt for the player instructions
and Verification.txt for results from the packaged map.

## Build from the v12 Tundra

Use Python 3.11 with assertions enabled. Run from this directory. Supply
the project's v12 patch, a merged mod root containing romfs, or its raw
m38.arc. The builder checks the input hash and writes to a separate folder.
Restore-Tundra-v12.zip is the same input as Tundra-Transitions-v11-to-v12.zip.

```sh
python -m pip install numpy scipy
python build13.py /path/to/Restore-Tundra-v12.zip out
python viewer13.py /path/to/Restore-Tundra-v12.zip out
```

The full check additionally uses the pre-alignment v11 Tundra from the v12
release to compare approach positions.

```sh
python check13.py /path/to/Restore-Tundra-v12.zip out/Tundra-Exits-v12-to-v13.zip /path/to/Restore-Tundra-v11.zip
```

## Scope and tests

The builder adjusts only X, Y, Z, radius and height on 28 player exits in
10 SIS resources. Other resources keep their exact compressed bytes. All
landings and headings remain at the v12 positions. Each passage uses its own
clearance limit. Matching the original trigger numerically was unreliable
on the converted terrain. In Area 1, the floor at the original crossing to
3 was above the trigger midpoint. The new crossing starts about 272 map
units closer to the return landing along the approach.

The verifier reads the packaged map, rebuilds it and compares contents. It
checks room connectivity twice on grids with 20 and 30 map unit spacing
and wall margins of 80 and 95. It excludes all exits when connecting the
interior, then enables one destination at a time. The route count includes
the camp start. Each direction has three terrain-following approach samples,
a walk from the landing along its facing and a path to the older approach.
Six more straight approaches cross the Area 1 opening to 3.

The checks use sampled walkable floor, wall clearance and several possible
trigger bounds. A 150-unit hunter and the half-height and half-radius limits
are conservative test assumptions. These tests do not execute game code.
The viewer shows a wall slice and a connected floor overlay for orientation.
The slice can omit walls at a different elevation. Runtime zoning, camera,
multiplayer and load times require a live hunt.

Code released under GPL v3 or later. See LICENSE and UPSTREAM-CREDITS.md
for the upstream tools including the SBC parser. No game assets are
embedded in this source kit.
