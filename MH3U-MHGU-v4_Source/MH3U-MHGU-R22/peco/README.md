**[R19 fixes regular Qurupeco appearing in Thunder Without Rain](R19.md)**. Apply the module and both enemy archives together over R18. The offline replay tests both hunt orders with the earlier monster still in memory.

**[R18 isolates both Qurupeco throats from Kut-Ku’s ear motion](R18.md)**. The two-file update goes over R17. The new comparison includes the game’s ear rotations on the final grounded death frame and the standing pose.

**[R17 fixes regular Qurupeco’s size and throat in Sandy Plains](R17.md)**. Use the complete patch after a map-only update. The optional offline checker identifies older files and verifies all 97 patch paths.

**[Sandy Plains R16](R16.md)** restores moving sand, haze, clouds and two gliding birds. The R15 update replaces twelve room archives. Both Qurupeco hunts retain their R15 files.

**[R15 restores the red MH3U throat sac while Crimson Qurupeco inflates it](R15.md)**. The update from R14 replaces only `exefs/subsdk1`.

**[R14 corrects Crimson’s neck and both Qurupecos’ equipment textures](R14.md)**. The update from R13 replaces 55 archives in `romfs`. The cumulative patch includes both G1 hunts.

**[R13 replaces Crimson’s lightning burst with short wing sparks](R13.md)** and keeps R12's Nargacuga encounter. See the R13 guide for the two-file update or a fresh install.

**[R12 changes the roaming monster to Nargacuga](R12.md)** in *Thunder Without Rain*. Use the R12 install guide for R11, R10 or clean MH3uV3. The regular Sandy Plains quest keeps Rathian.

**R11 adds [Crimson Qurupeco on Deserted Island](R11.md).** The new Hub G1 quest *Thunder Without Rain* includes Thunder wing strikes, Qurupeco Z armor and seven forgeable weapons. See the R11 guide for installation and test scope.

**R10 covers the regular Qurupeco hunt.** See [R10.md](R10.md) for the Area 4 fix, the other Sandy Plains exits and installation. It keeps [R9’s solo board icon, throat correction and climb](R9.md). The R10 map supersedes the R9 trigger positions.

Earlier releases cover [patrols, part breaks and calls](R8.md), [takeoffs](R7.md), [song and ground motions, hit reactions and quest size](R6.md), [flint strikes and bill alignment](R5.md), [bite, spit and flint effects](R4.md), [attack routines](R3.md) and [the initial motion corrections](R2.md). The remaining notes describe the first build.

# Qurupeco G1 test build

**MHGU 1.4 · Suyu · MH3uV3 through Hunts v18**

Open the G1 Hub board and look for **A Voice in the Sand**. Quest 11165 asks you to hunt one regular Qurupeco in the Sandy Plains. Look for Qurupeco in Area 6. The quest uses the same availability check as 11102 and follows 11106 in the full G1 list. In the simulated board this was position 14. Filters and progress can change the visible order.

This build has passed offline checks. The hunt still needs in-game testing. Use a separate test save. Crimson Qurupeco and the paused MHFU work are outside this build.

## Installation

1. Close the game and emulator. Back up the complete save including the Definitive side files and your current mod. Keep the pre-test save with its original mod.
2. In Suyu, open the game's mod directory. Extract **MHGU-V3-Qurupeco-G1.zip** there. The new folder should contain `exefs` and `romfs` directly.
3. Enable only the new merged version of this mod. Disable the previous V3 folder, separate Definitive installs and overlapping patches. Start MHGU with a test profile.
4. To roll back, close the emulator and restore the matching original mod and pre-test save. The new gear and item IDs are specific to this build.

**Small patch option.** If you already have the original `MHGU Definitive Edition-MH3uV3.zip`, extract a fresh copy. The internal folder still says MH3uV2.5. Extract `Qurupeco-G1-V3-patch.zip` inside that folder to merge the two directories. Allow four replacements. Rename the merged folder so it is easy to identify. Use this method or the full ZIP once. The patch will overwrite other edits to the module, IPS, result archive and extended tables. It depends on the exact V3 build and is incompatible with plain 6.0.1, the Empress overlay and the Lunastra test build.

## What to look for

- The quest board and Monster List use the regular Qurupeco portrait from the MH3U Wii U sheet. The SD and HD sizes are 72 and 144 pixels. Quest text covers the seven GU language slots. The five Western localizations use the MH3U gear and Notes text. The Chinese slots use English fallback for gear and Notes. The new scrap entry uses English throughout.
- The monster uses the supplied regular MH3U model, all 45 joints, its color map, normal map, separate specular data, and original animation tracks. The conversion maps 87 distinct source clips to 120 GU slots. The throat and tail change shape through the animated rig. The alternate luminous sac pass is disabled. The beak and both wing flints have intact and damaged geometry. The two flints break together under the host's second part event.
- Quest rewards can supply Qurupeco Shard, Lustrous Feather, Alluring Beak, Quality Flint and Peco Fellwing. The new equipment yields Qurupeco Scrap+. The build includes carving and broken-part rewards.
- Qurupeco X includes five Blademaster and five Gunner pieces with both male and female models. The test balance uses rarity 8, 100 or 60 base defense per piece, and upgrades through level 7. Helmet ornaments are rigidly attached.
- The seven direct-forge weapons are Qurupeco Chopper, Peco Igniter, Pecopious Gun, Qurupexspander, Peco Teepee+, Famished Peco and Qurupeco Honker. These represent seven classes, including the two shields and the bow's arrow. They use custom G1 stats and recipes, with GU weapon mechanics. The full MH3U upgrade trees are outside this build.

## Combat limits

GU loads a private variant of the Yian Kut-Ku class for this quest. Regular Kut-Ku keeps its own archive. The adapter reads 36 weighted decisions from the MH3U command table and maps them into 102 decisions across nine GU selectors. The weights come from MH3U. Matching each action to a GU command is an approximation. GU still controls distance checks, movement, attack handlers, event timing, projectiles, effects and sound. The port includes eight source hitzones, 25 body shapes and five converted attack collision groups.

The call and throat movement are animated. **Calls do not summon other monsters or grant song buffs or healing in this build.** GU still handles projectile status and flint effects. Exact resistance down, explosion timing, hit alignment and attack parity have not been established. The Hunter's Notes describe the original MH3U species. The offline renders show the converted data with inspection lighting. They do not prove in-game shader behavior.

## Offline verification

The packaged body color map and 27 gear color maps match the decoded Wii U textures at full resolution. All 91 model material bindings resolved. The 12 original Sandy Plains area archives are unchanged. The map check resolved 889 materials across 50 stage models and decoded 437 textures. The motion reader sampled the first, middle and last poses of all 120 slots. The ARM tests used synthetic game objects and save images. The full ZIP passed 5,722 byte comparisons.

## In-game checks still needed

1. Confirm the title, portrait and target on the board. Load the quest, find the monster in Area 6, and inspect both sides, the back, flints, eye, sac and tail during calls. Check for black, transparent or stretched regions.
2. Watch for wandering, stuck flight, sliding feet and damage before contact. Break the beak and flints. Verify transitions and returns across areas 2, 3, 4, 6, 7, 8 and 9.
3. Finish one kill and one capture on the test profile. Check the result screen, carves, breaks, quest clear, Monster List entry and hunt tally. Compare ordinary Kut-Ku and the existing Sandy Plains hunts for regressions.
4. Forge and preview both sets and each class. Check hair, headgear, dyes, weapon transformations and upgrades. Save, restart and load on the same test build. Keep a copy of the log if anything fails.

See `build.json` for file digests, motion slots and decision weights, and `Verification.txt` for offline test results.
