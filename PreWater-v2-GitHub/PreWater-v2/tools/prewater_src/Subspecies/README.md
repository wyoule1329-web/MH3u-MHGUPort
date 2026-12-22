# Steel Uragaan and Green Nargacuga

## Update an existing Camp Returns V5 installation

1. Close MHGU. Back up the current mod folder and save before updating. This patch assumes the existing port with Lucent V5, Sandy Plains V8, Coastal Volcano V7, Venom Hunts V4 and Camp Returns V5.
2. Extract all four numbered ZIPs into the folder that contains `MHGU Definitive Edition-MH3uPort`. Merge folders and replace matching files. The four archives contain different files and all four are required. Avoid creating a second mod folder inside the first.
3. Check that the mod's `romfs/nativeNX/arc/enemy` folder now contains both `em045_12.arc` and `em037_12.arc`. The other downloads supply the quests, icons, equipment, mod data and matching executable patches.

Keep the backup. To go back, close the game and restore the entire pre-update mod folder and matching save together. Loading a save containing the new gear or materials under the older build could leave unknown item IDs.

## Hunting board

| Rank | Quest | Location | What to watch for |
|---|---|---|---|
| G2 | A Shadow in the Leaves | Deserted Island | Green Nargacuga uses its subspecies attack choices. Watch for the second tail slam and high-stun quills. |
| G3 | A Stench of Steel | Coastal Volcano | Steel Uragaan starts in Area 6. Gas and exploding rocks carry Stench. Pack Deodorant and Cool Drinks. |

Both quests are single-target, 50-minute hunts with three faints. The new hunters' notes use separate names and icons. Size and hunt records share the corresponding regular species' counters. No new save fields were added. The regular hunts and Lucent quest keep their previous resources.

## Smithy

Gather the new materials from G-rank carves, quest rewards, breaks and captures. Shared rare drops include Uragaan Pallium and Nargacuga Mantle. The new sets have five pieces each in both Blademaster and Gunner versions.

| Set | Starting defense per piece | Full set skill points |
|---|---:|---|
| Uragaan Z, Blademaster | 126 | Artillery +15, Biology +10, Guard +10, Fencing +10 |
| Uragaan Z, Gunner | 75 | Artillery +15, Biology +10, Recoil +10, KO +10 |
| Nargacuga Z, Blademaster | 100 | Evasion +15, FastCharge +10, Stam Recov +10, Constitution −10 |
| Nargacuga Z, Gunner | 60 | Evasion +15, FastCharge +10, Stam Recov +10, Constitution −10 |

| Monster | Weapon | Forge | Upgrade |
|---|---|---|---|
| Steel Uragaan | Hammer | Uragantic Hammer | Uragantuan Hammer |
| Steel Uragaan | Heavy Bowgun | Gigant Launcher | Gigant Cannon |
| Steel Uragaan | Long Sword | Chrome Mazurka | Chrome Waltz |
| Steel Uragaan | Bow | Chrome Corda II | Steel Daedalops |
| Steel Uragaan | Hunting Horn | Scaldrovone | Meltrovone |
| Green Nargacuga | Hammer | Virnar Breaker | Midnight Aeternum |
| Green Nargacuga | Heavy Bowgun | Virnar Heavy Rifle | Sinister Midnight |
| Green Nargacuga | Light Bowgun | Virnar Gazer | Squallhawk |
| Green Nargacuga | Gunlance | Virnar Gunlance | End of Night |
| Green Nargacuga | Long Sword | Virnar Saber | Depths of Midnight |
| Green Nargacuga | Bow | Virnar Bow | Midnight Farflight |
| Green Nargacuga | Dual Blades | Virnar Slicers | Midnight Blackwings |

## Port details and verification

The monsters use MHGU skeletons, animations, native break geometry and quest-specific archives with the Wii U body textures. Normal and alternate hitzones come from MH3U. Steel’s attack selector matches the MH3U Steel branch. Green’s attack choices use the retained subspecies branches in the GU command table. The new effects and damage parameters use GU mechanics. Gear uses the MH3U models and names with GU defense tiers, weapon balance, shot profiles, shelling and song data. Swimming has no GU equivalent. The new quest and journal prose is English. The module allocates another 64 KiB for equipment and text.

Offline checks covered the four archives, file conflicts, old item rows, MH3U material colors, model and texture references, equipment bindings, ranks, reward groups, board and target icons, Hunter's Notes and movement data. The mod routines were exercised in an ARM emulator with stand-ins for game services. The preview uses the packaged assets in static poses. Actual gameplay, attack timing, status application, lighting and crafting still need a live playtest.
