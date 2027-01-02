# Tundra terrain v15

This kit builds the v14 to v15 overlay for the supplied PreWater project.
The source package contains no game archives. Use Python 3.12 with assertions
enabled and a separate output directory. Tools marked 13 and 14 are retained
as dependencies. The v15 entry point is build15.py.

## Build and restore

Use a merged v14 folder containing romfs or a ZIP with one occurrence of
each v14 file. With separate inputs, use the v14 overlay ZIP as the first
path and the PreWater v4 base ZIP as the second. Each input archive is
checked against its expected v14 hash. The optional restore command needs
the original inputs. Run it before overwriting the active files.

```sh
python -m pip install -r requirements.txt
python build15.py v14 v14 out
python build15.py v14 v14 out --restore
```

## Verify and draw the guide

The final verification argument supplies the pre-transition v11 map for
the original entry locations. It can be the project Restore-Tundra-v11.zip,
the extracted map file or a matching mod folder. The guide uses Liberation
Sans installed under /usr/share/fonts/truetype/liberation on Linux.

```sh
python check15.py v14 v14 out/Tundra-Terrain-v14-to-v15.zip Restore-Tundra-v11.zip
python route15.py out/Tundra-Terrain-v14-to-v15.zip out/Area-7.png
```

## Implementation

- drop15.py follows the upper sheet of Area 7. It replaces inset solid
  barriers with a guarded rim and four spans of inward-facing GU ledges,
  using the 200-unit strip and 0x30000 interaction from map 28 area 3.
  It preserves the climb and rebuilds wall indices, bounds and grid.
- light15.py reduces peaks in vertex lighting and the stage light and bloom
  schedules. The strongest changes are in 1, 2 and 7. Camp, 3, 8 and 9 have
  lighter adjustments. Areas 4 to 6 retain the v14 lighting schedules.
  Area 7 uses alpha blending on the two b03 ice layers. Their existing
  reflection mask retains 24 percent of its original vertex opacity.
- terrain15.py joins compatible ground normals and colours, tapers raised
  blends at matching UV edges, separates overlapping layers and adds thin
  strips under exposed edges near the walkable floor. It projects the
  adjoining kouri material onto the blank 19-face Area 2 inlay. Original
  files for individual textures are unchanged.
- check15.py rebuilds and compares every archive. It reads indices, masks,
  the wall grid, untouched members and both connected levels. It samples
  three takeoff positions per edge section and three horizontal distances
  along parabolic arcs. The directional trigger is assumed passable during
  launch. The checks model available space without emulating game inputs,
  animation or rendering. The inherited tests cover all 28 exit directions.

See LICENSE and UPSTREAM-CREDITS.md for the project and parser credits.
