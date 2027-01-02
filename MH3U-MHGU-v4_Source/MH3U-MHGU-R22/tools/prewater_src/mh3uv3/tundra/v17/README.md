# Tundra v17

This kit rebuilds the scenery patch from the supplied v16 Tundra room
archives. Use Python 3.12 with assertions enabled. Run in this directory.
The input can also be a merged v16 mod directory containing romfs. Keep
an unmodified backup of v16. The builder checks the three input hashes.

```sh
python -m pip install -r requirements.txt
python build17.py Tundra-Snow-and-Caves-v15-to-v16.zip out
python check17.py Tundra-Snow-and-Caves-v15-to-v16.zip out/Tundra-Scenery-v16-to-v17.zip
python build17.py Tundra-Snow-and-Caves-v15-to-v16.zip out --restore
```

The optional final command packages the three unmodified v16 rooms for
rollback. The installer ZIP and rollback ZIP contain only the three rooms.
The separate source kit includes no game archives. See LICENSE and
UPSTREAM-CREDITS.md for the inherited tools.

## Changes in scenery17.py

- Area 5 uses one new triangle in the opaque ground mesh, reusing the three
  existing floor vertices under the last face of the neighboring overlay.
  On the other side of the cave, the ground coating moves slightly away
  from the vertical rock. The pale glaze fades out locally by the ribs.
- Area 7 collapses the middle index of an isolated three-index ice cap
  between degenerate strip connectors. The other faces remain in order.
- Area 8 reuses the local pine cutout material for nine opaque tree batches.
  The inner sky layers are scaled about their common center to keep the
  haze and cloud fade on the camera side of the sky dome. Only the affected
  mesh bounds expand. The texture coordinates and color tracks stay intact.

## Verification

check17.py compares the archive members, model buffers and triangle order,
checks support under the two neighboring floor overlays, measures separation
at the wall, and casts rays through all three sky surfaces. It checks that
the archive has exactly three expected paths. The verification file records
the results of a build and a separate extraction and rollback test.

The comparison image uses a local model renderer. The Area 7 pair isolates
the ice pass against a plain background to show the single triangle in the
reported view. In-game lighting, visibility, fog and animation require Suyu.
