# NoSwim smithy and Hunter’s Notes update

## Playing

Use both numbered ZIPs together, on top of NoSwim with the weapon texture and Lucent HUD update. Back up your current character save, its Definitive companion data and your active mod. Close the game. Merge the ZIP contents into the active folder that contains romfs and exefs, allowing replacement. The six older out-of-range files can stay in place. This installation leaves them unused.

To revert, restore the previous mod folder. Keep the save and its companion data together if you also restore your backup. No save editor or manual conversion is needed.

## Weapon changes

- Eleven Lucent lines now load their own MH3U models. The normal Hidden weapons keep their original models.
- Gigant Launcher, Virnar Heavy Rifle, Virnar Gazer, Scaldrovone, Horn of Taurus and Diamond Frost now use valid slots along with their upgrades.
- The patch changes 30 model references. Weapon IDs, forge and upgrade records, stats, prices and inventory references remain intact. The new slots use the model profiles of existing compatible weapons. Both downloads are needed for the gunlance and Hunting Horn profile fields.

## Monster records

The Notes IDs for Lucent and Green Nargacuga, Steel Uragaan, Sand Barioth, Rust Duramboros, Purple Ludroth, Great Wroggi and Wroggi identify separate per-character records. The seven large monsters have size records. Small Wroggi have a count. The patch distinguishes these hunts by quest ID and monster. Extend TARGETS in records.py when adding more quests.

The existing Definitive character store handles creation, validation and persistence. Prior shared hunts cannot be reliably assigned to an individual subspecies. Earlier totals stay on their original entries. Separate entries start at zero and sizes appear after a qualifying hunt. The existing size-to-centimeter conversion and crown thresholds are retained.

## Building

This folder is a source addendum to the NoSwim source kit and WeaponFix. Place it alongside SandyFix, Subspecies and WeaponFix. Use the existing build environment and release archives, including NoSwim-1-Weapon-Textures.zip and NoSwim-2-Lucent-Icon.zip. Keep the original release catalog and the GU file index in sources/3.index.json. The MH3U files can be supplied as extracted archives under scratch/3u or read through the existing scratch/wua helper and local game archive. The model numbers are listed in weapon_sources.py. The corresponding GU donor models are in scratch/gu/nativeNX/arc/weapon. No game data is included here.

Run from the source root on Linux.

```sh
export PYTHONPATH="$PWD/PreviewFix:$PWD/WeaponFix:$PWD/SandyFix:$PWD/Subspecies:$PWD/CartReturn:$PWD/Venom4/src:$PWD/scratch/wh:$PWD/scratch/vh4"
python PreviewFix/release_preview.py
python PreviewFix/model_sheet.py
```

The builder checks the serialized files, emulates the actual ARM callbacks and reruns NoSwim regression tests. The model sheet uses the primary component of each weapon in its rest pose. These checks cannot confirm the live smithy, quest completion or a console save reload.

## Live verification

1. At the smithy, alternate between Hidden Blade, Eclipse Blade and a different Great Sword. Check the six corrected gun and horn lines against the model sheet. If a preview is still wrong, note the selected name and the previous selection.
2. Note existing Nargacuga counts. Complete a Lucent quest, then a Green Nargacuga hunt. Check that regular Nargacuga retains its original total and the two new entries have separate results.
3. Save, reload and check the two records again. Verify an ordinary hunt still advances only the normal entry.
