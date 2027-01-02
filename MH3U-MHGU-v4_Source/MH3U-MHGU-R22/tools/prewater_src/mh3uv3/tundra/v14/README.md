# Tundra terrain v14

This kit builds a five-file update from the merged v13 mod. The game and input
archives are separate. The command line accepts a mod root with romfs or a ZIP
with one matching path per file. Supply the v13 ZIP for the first argument and
the project PreWater v4 ZIP for the second if working from separate archives.

## Rebuild

Use Python 3.12 without optimization. A folder called out will receive the ZIPs.
The optional restore command packs only the original files checked against the
known v13 hashes. Run it while the v13 inputs are still available.

```sh
python -m pip install -r requirements.txt
python build14.py MOD_V13 MOD_V13 out --restore
python build14.py MOD_V13 MOD_V13 out
python check14.py MOD_V13 MOD_V13 out/Tundra-Terrain-v13-to-v14.zip Restore-Tundra-v11.zip
python route14.py out/Tundra-Terrain-v13-to-v14.zip out/Area-7.png
```

The exit checks use Restore-Tundra-v11.zip from the v12 release as an additional
set of reference points. The route illustration uses Liberation Sans from the
Linux liberation font directory. Its optional font path can be changed in
route14.py. The build itself does not use the font.

## Changes

* climb14.py takes the original MH3U vertical surface in Area 7 and gives it
  the contact, side and upper edge attributes from the working Tundra camp.
  It joins the short blocking strips to the sides, then recalculates the
  hunter wall geometry index and polygon bounds. The unchanged upper floor
  overlaps part of the lower approach in plan view, so the verifier samples
  each level separately. There is no new monster route.
* surface14.py matches the material opacity at terrain joins, carries shading
  across compatible UV seams, and gives ground blends small vertical offsets.
  Original vertex opacity controls the local fade. In Area 8 the existing
  texture alpha defines the footprint of the bones. The builder clips each
  marking to its own triangles, interpolates UVs, colours and normals, extends
  the valid edge colours through the transparent padding and rebuilds mips.
* check14.py compares the shipped archive to a rebuild and checks untouched
  compressed members. It verifies climb contact and facing, two grids at each
  height, five approach and landing lanes, material and geometry data, and
  the retained v13 exit checks. Grid checks model the two levels and the wall
  separately. They cannot exercise the actual game animation or GPU renderer.
* build13.py supplies the retained map readers for the exit tests. Use
  build14.py as the entry point for this release.

See LICENSE and UPSTREAM-CREDITS.md for the project licensing and upstream
parsers. The source ZIP contains no game archives.
