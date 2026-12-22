# NoSwim • Ivory Lagiacrus smithy update

## Install

Use the NoSwim build with the previous Smithy Weapons and Records update already installed. Close the game and back up the current mod folder. Extract NoSwim-Ivory-1-Weapons.zip and NoSwim-Ivory-2-Profiles.zip into the same folder that contains romfs and exefs. Merge folders and replace matching files. Restart the game. To revert, restore the backed-up mod folder.

## Changes

- The Ivory Dual Blades use model 030. The previous archive had internal names sou_l004 and sou_r004. Both model and material resources now use sou_l030 and sou_r030 under weapon/w11/sou030. The source pair has one opaque material per hand.
- Rebuilt 11 lines covering 23 weapon entries from the MH3U models and their own material assignments. The conversion preserves the original diffuse color blocks, routes gloss separately on solid surfaces and uses the source cutout thresholds. MHGU material programs handle shading. Lighting can differ between games.
- Neo Lagia Blitz and Blitzador Whitebolt now have a dedicated free Heavy Bowgun slot, 069. Normal Lagia Blitz keeps 125. No weapon IDs, stats, crafting recipes, upgrade costs or saved inventory entries change.
- Five Ivory motion profiles now match the corresponding MHGU Lagiacrus weapons. The existing profile loader also copies the Heavy Bowgun carry field and Gunlance parameters on these two profiles. The supplied subsdk1 requires the previous NoSwim Smithy release.

## Build from source

This is an addendum to the NoSwim source kit. Place IvoryFix alongside PreviewFix, WeaponFix and the other mod sources. Use the same extracted MHGU and MH3U inputs and build environment as PreviewFix, plus NoSwim-Smithy-1-Weapons.zip and NoSwim-Smithy-2-Records.zip at the project root. The source addendum contains no game files. The scripts use the source kit's release catalog, archives, stock file index, donor files and temporary directory /dev/shm. Run from the source root on Linux with Python assertions enabled.

```sh
export PYTHONPATH="$PWD/IvoryFix:$PWD/PreviewFix:$PWD/WeaponFix:$PWD/SandyFix:$PWD/Subspecies:$PWD/CartReturn:$PWD/Venom4/src:$PWD/scratch/wh:$PWD/scratch/vh4"
python IvoryFix/ivory_release.py
python IvoryFix/ivory_guide.py
```

The release script builds both ZIPs and reads them back. It checks the equipment data, texture and model bindings, and the weapon profile callback with two loads of every GU weapon class. It runs the previous record and quest regression checks. The guide displays the main models at rest with the packaged color maps.

## In-game checks

Alternate between an unrelated pair, Neo Twin Acrus and Neo Acrus Whitebolt. Both Ivory stages should show the same two distinct weapons regardless of the previous selection. Check both hands with the weapons drawn and sheathed. Compare Lagia Blitz with Neo Lagia Blitz, then cycle through the remaining Ivory previews. Check the Gunlance after drawing and stowing it. These in-game checks require a running copy of the game and have not been performed here.
