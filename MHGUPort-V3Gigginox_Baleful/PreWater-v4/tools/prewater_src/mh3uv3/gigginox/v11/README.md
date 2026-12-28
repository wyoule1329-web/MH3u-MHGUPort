# Gigginox G2 v11

An incremental update to The Creeping Venom on MHGU 1.4. Use Install.txt to install or roll back in Suyu. This kit contains the patch generator and offline tests. It needs files from the existing mod.

## Rebuild

Use Python 3.12 with assertions enabled and a new output directory. The release used Python 3.12.14 and zlib 1.3.2. From the extracted source kit, run the following commands with a path to the installed v10 mod folder.

```sh
python -m pip install -r requirements.txt
python build11.py --v10 /path/to/v10 --out release
```

Alternatively, use three earlier incremental ZIPs. The v10 update supplies the boss archive, v9 supplies the module and v5 supplies the small Giggi archive. These three files match the merged v10 installation.

```sh
python build11.py --v10 Gigginox-G2-v9-to-v10.zip --v9 Gigginox-G2-v8-to-v9.zip --v5 Gigginox-G2-v4-to-v5.zip --out release
```

The builder checks all three input hashes, makes the changes in memory and reopens the ZIP. It tests the packaged data before writing the update and upgrade.json. The two keys in that manifest are the only files to replace. The original v10 boss archive is required for the material layout and the delayed venom bomb.

## Rage and recovery

The existing quest and actor checks restrict the controller to Gigginox in quest 11162. The original MH3U textures remain in em003_12.arc. The seven visible body meshes use material 1 and the duplicate body uses material 0. The new controller keeps the dark material in slot 0. On rage entry it retains the normal material in slot 5, which the v10 model has no mesh references to, and binds dark to slot 1. The model owns these references. Restoring slot 1 after rage returns the normal skin. The damage controller receives the same state in both directions. Its hitzone data, head and neck hardening, softer tail and recovery code are unchanged.

The full layout can handle missing material tags or the host resetting the visible group during rage. A shorter table with valid tags uses the earlier two-slot exchange. If the model is unavailable the controller can only set visibility bits until it returns. No state is written to a save. The simulated v10 failure is one possible explanation for the report. No live trace was available.

## Tundra Giggi

The factor of 1.50 is an adjustment relative to v10. The update changes the small monster model, four motion banks and three contact resources in ems044_12.arc. The rig, animation translations, bounds and contact volumes scale together. The original vertex streams, action timing, controller travel, attack power, loot, AI, boss size and hatchling effect are preserved.

## Checks and limits

The tests execute both ARM callbacks in Unicorn with simulated game objects and game API calls. They cover material reference ownership, repeated transitions, host resets, model reloads, quest guards, objectives and effect requests. They also reconstruct both Giggi meshes at every animation sample and check the contact data. The tests do not run the game renderer or simulate a player fighting the monster. Confirm skin changes and contact in a fresh Suyu hunt.

The update scripts are licensed under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md.
