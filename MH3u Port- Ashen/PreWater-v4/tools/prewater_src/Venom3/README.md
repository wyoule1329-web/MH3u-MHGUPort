# Venom Hunts V3

## Install

Close MHGU and back up the merged mod folder and save. Choose one download.

* **Already running V2.** Extract `VenomHuntsV3-Update.zip` in the folder containing `MHGU Definitive Edition-MH3uPort`. Merge and replace the 23 matching files.
* **Installing all Venom Hunts content.** Extract `VenomHuntsV3.zip` the same way. It contains all 75 files from the Venom Hunts release, including the V2 additions. It requires the existing Definitive Edition MH3U Port base with Lucent V5, Sandy Plains V8 and Coastal Volcano V7.
* **If the full file fails to download.** Extract all four numbered V3 ZIPs to the same parent directory. Together they match the full Venom Hunts ZIP.

The merged mod folder should directly contain both `exefs` and `romfs`. Keep one active copy. No save changes are required. To undo the update on the original V2 installation, close the game and extract `VenomHuntsV3-RestoreV2.zip` to that same parent directory. A modified or newer installation should use its own backup instead.

## Changes and in-game checks

* In G★1 **Fangs in the Fumaroles**, target Great Wroggi in Coastal Volcano. Check its orange and purple camera icon and watch the tail from behind as it turns and spits. V3 restores the hip weights on the MH3U mesh while keeping the 34 Great Jaggi bind transforms, six extra control joints and all V2 motion files.
* In G★2 **Plum in the Mist**, target Purple Ludroth in Misty Peaks. Its camera icon should show the pink and purple mane. The regular Great Baggi and Royal Ludroth quests should still show their usual icons.
* Check Wroggi and Purple Ludroth crafting requirements. The twelve ported materials use the MH3U orange and purple palettes and matching GU icon types. V2 item IDs, recipes and defense stay the same.
* Inspect the Ludroth Z helm and chest, especially the crest and chest panels. All 20 appearance archives for male and female Blademaster and Gunner pieces use separate material slots. The static head attachment replaces unsupported physics on the affected helmet decorations. Those parts move with the head and have no independent sway. The closed male Helm Z hides hair to reduce clipping.

## Verification

The source kit includes a texture preview, an animation reference comparison and offline logs. The checks exercise the ARM module in emulation, with selected game services simulated. The comparison samples each eligible motion's reference pose. It does not cover every animation frame. Lighting, tint, hairstyle interaction, gameplay and save loading still need in-game confirmation. V2's Hunter’s Notes exclusions, shared monster records and quest routes remain in use.
