# PreWater Phase 2e

This page describes a historical update. Use the [Phase 2e guide](../../../notes/prewater-v3.md) for the current installation and the combined rebuild.

This two-file update is for MHGU Definitive Edition–MH3u NoSwim with Phase 2d installed. Both numbered ZIPs are needed for the full update. The source ZIP is optional.

## Install

1. Close MHGU. Back up the active mod outside the mods directory.
2. Extract both numbered ZIPs into the same temporary directory. They share a top-level folder named `MHGU Definitive Edition-MH3u NoSwim`.
3. Merge that folder into the existing one, replacing only `exefs/subsdk1` and `romfs/nativeNX/arc/enemy/em042_12.arc`. Keep the existing IPS and the rest of your install. Restart MHGU.

For rollback, restore the two matching files from your Phase 2d backup. The manifest gives the input and output SHA-256 hashes.

## Changes

- Part 1 updates Green Nargacuga's release logic. It uses the green actor and textures already installed in Phase 2d. The standing overhead flick, action 7/1, retains its release window from frame 73 up to frame 90. The additional release on 12 other actions is gone. A successful native launch takes priority. When the native launch fails or is missing, the fallback samples the selected hunter or an explicit point once at release, then centres a fan from the tail tip. It uses the existing tail direction if the target is unavailable or invalid. The fan has three shots normally and five in rage, with 20° between rays. The fallback retains the working Phase 2d launch profiles and height correction. Lucent keeps its separate logic.
- Part 2 updates Sand Barioth. The moving projectile and lingering hazard now use ordinary physical reaction 1 in both lookup paths. Phase 2d had cleared the ice flags but retained reaction 21. Damage, hit timing and hit volumes are unchanged. Both tornado bursts use warm grit and dust, and the field and flight retain their funnels. The attack animation list now routes common ground contacts through private dust effects, including mirrored takeoffs and landings. The normal Barioth archive, idle and walking timelines, map lighting and rewards are unchanged.

## Checks

The build compares normal MHGU command entries and projectile assets, executes the mod's ARM code with simulated game services, and checks Sand Barioth's particle lists, active models, textures, status fields, animation events, archive order and ZIP readback. This does not reproduce live MHGU rendering, camera or engine physics. The fallback aim approximates normal Nargacuga and needs an in-game comparison.

For a live check, dodge through a complete tornado and watch the last puff. Take a direct hit and a lingering hit separately to check for the Snowman icon. Watch both left and right jumps and landings. Against Green, move sideways during the windup and change direction after release. Look for a single green fan during the standing flick and none during slams or spins.

## Rebuild

Use Python 3.12 with assertions enabled. The input mod is a separate Phase 2d backup containing exefs and romfs. The PreWater-v3 project supplies the build tools. The GU reference directory contains arc/enemy/em037_00.arc. Choose a new output directory.

```sh
python -m pip install -r requirements.txt
python rebuild.py /path/to/PreWater-v3 /path/to/Phase2d-backup /path/to/gu/nativeNX /path/to/new-output
```

The builder reads the supplied inputs and writes both install ZIPs, Manifest.json and Validation.txt to the new directory. The source bundle contains patch scripts, prior verification helpers and manifests. It includes no game archives.
