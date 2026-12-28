# Gigginox G2 v6

Build the one-file upgrade using a released v5 archive. See Install.txt for use in Suyu. No game files are bundled with these sources.

## Rebuild

Run in the extracted source directory. The reference build used Python 3.12 on Linux. Supply either the v4-to-v5 update ZIP or the installed v5 mod folder. The builder checks the boss archive hash and writes to a new directory.

```sh
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python build6.py --v5 /path/Gigginox-G2-v4-to-v5.zip --out release
```

To also draw the optional preview, compile the included software renderer first, set FONTDIR to the folder containing OpenSans-Bold.ttf and OpenSans-Semibold.ttf if needed, and add --preview to the Python invocation. This renderer performs a texture and depth check. The game supplies lighting, camera, interpolation, terrain, effects and AI.

```sh
g++ -O2 -std=c++17 -fPIC -shared inspector.cpp -o inspector.so
```

## Implementation

- brood6.py decodes the four existing MH3U-derived shape groups in the local boss archive. It puts the sac and larva triangles into two of the live four-weight skin ranges used in both calm and enraged states. The back attachment follows the posed original group 16 surface. The bomb has a broader, level base. The earlier effect-only model is hidden to prevent an extra copy if its emitter runs.
- Four translation anchors per object define a tetrahedron. Per-vertex weights locate each vertex in that tetrahedron. The anchors coincide in unrelated animations. This lets the animation collapse each object without a zero scale, a separate material, or a frame-specific effect request.
- The two back-laying motions use bank 2 slot 12 and bank 4 slot 1. Venom bomb contact at frames 130 and 114 stays in bank 2 slots 28 and 37. These are animation time units, independent of the emulator's display frame rate.
- The first three mip levels use a free 192 by 192 area beginning at (640, 816). The builder checks UV coverage first. check6.py then reads the rebuilt archive, compares v5 resources, tests every changed pose and checks the other clips.
- The larvae emerging from the sac are part of the mesh. This release does not create independent or destructible actors. Native venom attacks and the area's existing small monsters keep their separate gameplay logic. The preview does not predict live controller timing.

See LICENSE and UPSTREAM-CREDITS.md for tool credits and terms.
