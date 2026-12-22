# Venom Hunts V2

## Installation

Close MHGU and back up your mod folder and save. Keep the same MH3U Port base used for Venom Hunts V1, including Lucent V5, Sandy Plains V8 and Coastal Volcano V7. This update includes all Venom Hunts V1 files. It relies on the rest of the existing installation.

Extract VenomHuntsV2.zip into the folder that contains `MHGU Definitive Edition-MH3uPort`. Merge the folders and replace the matching files. Check that the merged folder directly contains both `exefs` and `romfs`. For the smaller downloads, extract all four parts into that same location. Use a single copy of the mod.

## What to check in game

- G★1 **Fangs in the Fumaroles** starts the pack in Coastal Volcano Area 2. Check Great Wroggi while moving, spitting and enraged. Check that small Wroggi keep their coloring in direct sun. The large actor uses the original MH3U geometry on the Definitive Great Jaggi binds, with the extra controller joints for the spit attack. Both raptors now use an opaque GU body material with reduced highlights.
- G★2 **Plum in the Mist** starts Purple Ludroth in Misty Peaks Area 7. Check a long-range glob, repeated spit while charging, splash on impact, walking and rage. The seven projectile effect links use GU poison assets. The remaining monster-specific effect colors are violet. The underlying Royal Ludroth motion clips, sounds, and common environmental splashes remain in use. Poison buildup still depends on hits and hunter resistance.
- Check the quest pictures and Hunter’s Notes entries for both large targets. Both use icons from the Wii U sheet. The list is configured for 123 stock rows, 33 existing Definitive additions, G Crimson Fatalis, Great Wroggi, Wroggi, Purple Ludroth and Lucent Nargacuga. All eight Apex variants are excluded from the list. The update does not change Apex quests. The list is visible without completing all quests, and the patch does not set save unlock bits.
- Size records use existing data. Great Wroggi shares Great Baggi’s records, Purple Ludroth shares Royal Ludroth’s, and Lucent shares Nargacuga’s. Small Wroggi and fixed-size encounters have no separate crowns. A missing personal best can remain blank until a qualifying hunt. The update does not create independent save slots.
- Preview Wroggi X and Ludroth Z in the smithy for Blademaster and Gunner. The 40 appearance files include both male and female character models. The six weapon models cover two Long Swords, two Bows, one Sword & Shield and one Hammer. Each upgrade uses its line’s appearance. Models and skins come from the supplied MH3U archives. GU supplies material templates, weapon motions and helmet hair visibility. Cloth physics, dyes, trim and hair may differ from MH3U. V1 defense, recipes, item IDs and upgrades remain in use.

## Verification and rollback

The tools archive includes the offline validation logs and a static model inspection sheet. These checks use the packaged assets, simulated ARM calls and a fixture for GU's original Notes list. No live gameplay or save-file test was available.

To go back to a working V1 installation, restore the backup of the mod folder and save. Alternatively, while the game is closed, extract VenomHuntsV2-RestoreV1.zip over the merged V2 folder from the same parent directory. Remove only the 46 new equipment files listed in the tools archive under Venom2/build/V2-added-files.txt. The restore package assumes that you used the exact previous V1 base. It contains no save data.
