# Tundra v16

Build the ten-room visual overlay from the supplied v15 terrain ZIP or a
merged v15 mod folder containing romfs. Use Python 3.12 with assertions
enabled. Run from this source folder and use a separate output directory.

```sh
python -m pip install -r requirements.txt
python build16.py Tundra-Terrain-v14-to-v15.zip out
python check16.py Tundra-Terrain-v14-to-v15.zip out/Tundra-Snow-and-Caves-v15-to-v16.zip
python build16.py Tundra-Terrain-v14-to-v15.zip out --restore
```

The last command optionally repacks the ten previous room files. The shared
map is checked as an input and excluded from both outputs. Keep your original
v15 archive. No game archives are provided in this source kit.

## Changes

- terrain16.py raises snow and ice vertex lighting with a midtone ramp and a
  soft cap. Areas 1, 2 and 7 get a small increase to the stage key light. Their
  bloom, actor lighting and Area 7 ice opacity stay at v15 values.
- In Area 5, 38 triangles previously had only a translucent coat over the
  background. Their footprint is now also part of the solid jimenA draw.
  It reuses the neighboring vertices at the joint and fits the local texture
  coordinates to the floor. The translucent coat stays above that surface.
  Stacked ice highlights near the pool and room bloom are reduced.
- Seven low-lying m00_msdDrift and m00_msdMist meshes in Areas 4–7 have both
  their visible flag and their vertex opacity cleared. Material tables,
  texture files, outdoor flakes and wind audio are preserved.

## Checks

The checker verifies SHA-256 inputs, compares compressed archive members,
checks scheduling and mesh data, and reconstructs the output from the original.
It independently locates the unsupported footprints and tests 266 points inside
them. The snow metric is the median of the brightest RGB channel on changed
vertices. It measures baked vertex colour, not luminance on a display.
The included test report is from offline file checks. It cannot measure Suyu
rendering. See LICENSE and UPSTREAM-CREDITS.md for parser credits.
