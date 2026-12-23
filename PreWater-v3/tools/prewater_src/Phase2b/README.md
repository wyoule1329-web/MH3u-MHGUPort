# PreWater Phase 2b

This page describes a historical update. Use the [Phase 2e guide](../../../notes/prewater-v3.md) for the current installation and the combined rebuild.

This update expects the working NoSwim V2 mod with Phase 2 already installed. Close MHGU, back up the active mod, then merge both numbered ZIPs into its parent directory. Replace the three matching files. If you renamed the mod, merge the included exefs and romfs folders inside your active folder instead. Keep the existing IPS. To roll back, restore those same three files from the backup.

## Changes

- The Monster Log now uses the quest ID through the results update. The code checks both a raw monster icon and the lookup that produced it. The affected registry cell is restored after each results update. The tests cover 40 size-bearing entries plus the remaining actor registrations. The original icon atlases from Phase 2 are required.
- Green Nargacuga uses five private quill profiles for a missing release. A successful native launch suppresses the extra volley. The code uses Green's damage data and separate motion tracking. The worn tail scales now cover the previously empty part of the texture used by mesh group 16.
- Tower 3 uses the MH3U exit center at x 966, z 1741 after coordinate conversion. The original lower trigger is beyond a wall in this port. Its activation edge now falls at z 911 along the centerline, 386 units farther along the approach. The cart and camp arrival now run across open ground. This changes the shared quest start position too. Other camps are unchanged.

## Validation

The supplied results are offline tests. They use the actual mod code with simulated game services. The terrain tests compare collision, visible geometry, exit and interaction distances. No game or emulator session is included. To confirm live behavior, trigger a new smallest or largest record, watch a Green Nargacuga overhead flick and check its first tail break before severing. On Tower 3, walk down the middle of the ramp, then faint and watch the complete ride and landing.

## Rebuilding

Use Python 3.12 and this PreWater-v3 source tree, V2 mod archive, Phase 2 update, and your own GU Nargacuga archive. The output directory must be new. Run these commands from the extracted source directory.

```sh
python -m pip install -r requirements.txt
python rebuild.py "/path/to/PreWater-v3" "/path/to/V2.zip" "/path/to/PreWater-Phase2.zip" "/path/to/em037_00.arc" "./release" --extra
```

The optional --extra switch also builds one combined install ZIP and a restore ZIP. The adjacent Phase2 folder contains the manifest, helper code and regression checks. No original game assets are bundled with the source.
