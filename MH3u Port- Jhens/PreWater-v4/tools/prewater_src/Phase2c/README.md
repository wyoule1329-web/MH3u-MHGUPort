# PreWater Phase 2c

This page describes a historical update. Use the [Phase 2e guide](../../../notes/prewater-v3.md) for the current installation and the combined rebuild.

This incremental update is for the working MH3u NoSwim V2 installation with Phase 2 and Phase 2b installed. It assumes that Green Nargacuga's overhead release, the Monster Log fixes and the Tower 3 camp changes from Phase 2b are already installed. It does not include a complete mod.

## Install

1. Close MHGU and back up your active mod outside the mods directory.
2. Extract all five numbered ZIPs into the same temporary directory. They merge into a single folder named `MHGU Definitive Edition-MH3u NoSwim`.
3. Merge its `exefs` and `romfs` into your active mod and replace the 14 matching files. Keep the existing IPS and other files. Use one active copy of the mod.
4. Restart the game. To roll back, restore all 14 files from your backup together. The manifest lists the expected SHA-256 digests before and after installation.

The five ZIPs work together. The first includes the shared code for Sand Barioth bonus rewards. The third and fourth contain complementary changes to Sandy Plains routes. The validation report, manifest and source archive are optional.

## What changed

- Green Nargacuga uses a separate green quill model and texture for flight and impact. Its fallback uses MHGU Nargacuga's original shot profiles with the original yaw, speed, elevation and offsets. I chose three shots for normal and tired states and five for enraged. A successful native launch suppresses the fallback. Lucent keeps its own aiming code.
- Steel Uragaan has three body carves and one severed-tail carve before skill bonuses.
- Sand Barioth's Cryo Sac entries now give S. Barioth Talon on the 17% body roll, Fur on the 10% shiny roll, and Cortex or Fur in the 21% and 10% bonus slots. Quantities, odds, tail rewards and regular Barioth are unchanged.
- Sandy Plains Area 9 has a new path around the ridge. Sand Barioth uses a tighter patrol in the open center. The common patrols, Nibelsnarf and Great Jaggi also use clearer approaches. The exits stay in place.
- Area 7 uses the original shallow water and bed geometry with separate water and footing flags from GU. The three surface layers now have gentle movement. Floor points use the lower ground where submerged.
- Sky brightness is reduced at camp and in Areas 1, 2, 3, 4, 8, 9 and 10. No new heat distortion or global terrain darkening is applied.

## Verification and live checks

The report covers archive checks, data comparisons, terrain sampling and ARM execution in Unicorn with simulated game services. This release has not been tested in a running game. In particular, the sky estimates do not simulate the full renderer and clear paths do not guarantee every combat decision.

- Check the Area 4 horizon against the bright screenshot. Walk in and out of the Area 7 pool to check foot height, ripples and splashes.
- Follow Sand Barioth from Area 9 toward both exits. Check body, shiny and bonus rewards.
- Watch a Green Nargacuga flick under normal and enraged conditions. Look for a single green spread at release.
- Carve Steel Uragaan without a skill that grants extra carves. Count the severed tail separately.

## Build from source

Use Python 3.12 with assertions enabled. Run the following commands from the extracted source directory. The last directory must be new.

```sh
python -m pip install -r requirements.txt
python rebuild.py /path/to/PreWater-v3 /path/to/Phase2b-mod-backup /path/to/gu/nativeNX /path/to/mh3u /path/to/new-output
```

The project root must include its tools and allocation files. The mod backup contains the merged exefs and romfs. Your GU reference root supplies `arc/enemy/em037_00.arc`, `arc/stage/m08d/a00.arc` and `loc/arc/stage/map_com/m08.arc`. The MH3U root supplies `arc/stage/m02/m02.arc`. Use the matching prior mod build. Input digests are checked before edits, and the output is written separately.

The source includes the needed prior test helpers and manifests. It contains no original game archives. Player Area 7 is archive slot 9 and player Area 9 is archive slot 7.
