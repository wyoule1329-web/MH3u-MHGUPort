# NoSwim weapon materials and Lucent target camera

This source addendum belongs in the NoSwim source tree, alongside SandyFix. The two numbered ZIPs are the installable patches. With MHGU closed, back up your active mod and merge the two ZIPs into the directory that already contains romfs and exefs. They contain 27 weapon archives and one replacement subsdk1. The executable is specific to the NoSwim snapshot including Sandy Hunts V2. If you have other changes to subsdk1, merge the source changes before rebuilding.

## Build from the development workspace

Use the existing Python environment, game extracts and release archives described in the previous NoSwim source kit. The previous offline/release.json or the original source ZIP supplies the input manifest. Keep the input snapshot unchanged. The GU donor weapon archives under scratch/gu/nativeNX/arc/weapon are w07/101, w09/147 and w12/134. The MH3U weapon archives are under scratch/3u/arc/weapon/mod. This addendum contains no game data.

Run from the project root on Linux.

```sh
export PYTHONPATH="$PWD/WeaponFix:$PWD/SandyFix:$PWD/Subspecies:$PWD/CartReturn:$PWD/Venom4/src:$PWD/offline:$PWD/scratch/wh:$PWD/scratch/vh4"
python WeaponFix/make_update.py
```

If a numbered ZIP with different contents already exists, move it aside before rebuilding. The builder reopens both ZIPs, checks the packaged files, runs the ARM tests and produces an unlit preview. This is an addition to the earlier source kit. The old release manifest still describes the original input installation.

## What changed

- weapon_materials.py restores the source material slots, separates gloss and opacity, and preserves the original compressed color blocks. It retains the model paths, geometry and skinning. It uses native GU material programs with the original MH3U reflection textures.
- lucent_hud.py adds the Tower 3 quest 11369 to the target-camera dispatch. It selects sprite 233 from the existing atlas for Nargacuga sprite 31. Other quests and UI sprite groups retain the previous behavior.
- validate_weapons.py checks 54 equipment entries, all 27 imported weapon archives and the remaining 405 weapon archives for missing bindings. horn_check.py samples the shared Scaldrovone and Meltrovone model from four directions. check_hud.py runs the existing NoSwim tests and new icon cases.

## In-game checks still needed

Preview Scaldrovone and Meltrovone at the smithy, rotate them and inspect them drawn and sheathed on a quest. Check a bow, gunlance shield and bowgun at different distances. Confirm the target-camera picture on the Tower 3 Lucent hunt, then compare with normal and Green Nargacuga. The offline tests use simulated game services and cannot confirm live rendering.
