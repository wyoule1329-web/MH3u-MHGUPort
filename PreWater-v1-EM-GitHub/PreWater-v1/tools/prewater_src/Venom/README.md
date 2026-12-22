# Venom Hunts • MH3U Port

This update adds two Hub hunts to the working Coastal Volcano V7 installation. The quests use English text. The archive contains the changes for this update only.

## Install

1. Close the game and back up both your save and the working mod folder. This update adds item and gear IDs to the save when you acquire them.
2. Extract VenomHunts.zip into the directory that contains the existing `MHGU Definitive Edition-MH3uPort` folder. Merge that folder and replace the four files when prompted. The existing `exefs` and `romfs` folders should be directly inside the merged mod folder.
3. If using the smaller downloads, extract all four ZIPs to the same directory before starting the game. Together they contain exactly the same files as the main ZIP.
4. Use the same build on every participating system. Test solo first. This build was checked offline.

The base used here is Lucent V5 with Sandy Plains V8 and Coastal Volcano V7. Keep those earlier files installed. The shared item tables live in `mhgu_de/tundra.bin`, so that file is required even for these two locations.

## Quests

| Rank | Quest | Location | Objective | First sighting |
|---|---|---|---|---|
| G★1 | Fangs in the Fumaroles | Coastal Volcano | Hunt a Great Wroggi. Optional subquest to slay 2 Wroggi. | Area 2 with four Wroggi |
| G★2 | Plum in the Mist | Misty Peaks | Hunt a Purple Ludroth | Area 7 |

Great Wroggi uses MH3U's route choices for Areas 1, 2, 3, 4, 5 and 7. It feeds in 4 and rests in 7. Its patrol in Area 5 uses the clear path around the pillars. The timers use GU Volcano values. Purple Ludroth uses the native Misty Peaks Royal Ludroth route, starting position and small monster population. Both quests include Antidotes.

## Forge

The sets have five pieces in each class. Values below are starting defense **per piece**.

| Set | Blademaster | Gunner | Defense reference | Recipe keys |
|---|---:|---:|---|---|
| Wroggi X | 92 | 53 | Velociprey X | G.Wroggi Piel or G.Wroggi Brace+ |
| Ludroth Z | 102 | 61 | Ludroth X | Plum Spongy Piel, P.Ludroth Shard or P.Ludroth Talon |

| Hunt | Type | Forge | Upgrade |
|---|---|---|---|
| Great Wroggi | Long Sword | Nightshade's Bite | Belladonna's Bite |
| Great Wroggi | Bow | Dirty Revolver II | Spith & Venom |
| Purple Ludroth | Long Sword | Dispatcher Glaive | Asthenia Glaive |
| Purple Ludroth | Bow | Amir al Bahr | Batal al Bahr |
| Purple Ludroth | Sword & Shield | Harmethyst | Harmetristesse |
| Purple Ludroth | Hammer | Violet Venodroth | Dire Envenodroth |

Each hunt has six new materials in its reward pools. Carve the smaller Wroggi for Wroggi Scale+, Wroggi Fang and Wroggi Hide. Both melee weapon families deal poison. Bows use GU shot and coating templates. The recipes use GU balance and some existing supplies, including Meldspar Ore, Deadly Poison Sacs and Dash Extract.

## Adaptation and testing

Great Wroggi and Wroggi use converted MH3U meshes and skins. Great Wroggi keeps the 34 local bind transforms from Definitive's Great Jaggi, reordered with six controller helper bones for the existing Great Baggi motion and spit system. The spit uses GU poison glob and splash effects with poison hit records. Small Wroggi uses GU's Jaggi motions. Purple Ludroth uses the MH3U skin over the Royal Ludroth model and motions with poison attacks, including spit and pools. Ten damage zones come from the Wii U tables.

These are quest-specific versions. Native icons, audio, monster records, and some animations can still reflect their hosts. The equipment has new forge entries and uses existing GU equipment models. The original Great Baggi and Royal Ludroth quests retain their archives.

The offline checks cover ARC contents, material availability, recipes, mesh indices, skeleton transforms, projectile hit records, quest registration and area changes. No live playtest was available. The most useful in-game checks are a poison hit from a distance, the G1 subquest counter, capture rewards, Purple Ludroth's pools and severed tail, and both smithy upgrade paths. Check a normal Great Baggi quest after the new hunt to confirm sleep spit returns.

## Restore V7

Close the game. Restore both the previous mod folder and the matching pre-update save. If the previous mod folder is unavailable, use the restore archive in the tools ZIP to replace the four shared files and remove only the 23 new paths listed in `added-files.txt` from this update. The archive contains no save data. Do not load a save containing these new item IDs on an older version.
