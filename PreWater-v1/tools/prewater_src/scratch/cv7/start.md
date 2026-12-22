# Coastal Volcano V7

## Updating from Coastal Volcano V6

1. Close MHGU and back up your mod folder.
2. Extract `CoastalVolcanoV7-Patch.zip` into the folder containing `MHGU Definitive Edition-MH3uPort`. Merge folders and replace the three files when prompted.
3. Start a fresh quest. Volvidon in **The Rolling Furnace** and Brachydios in **A Short Fuse** both start in Area 5.

To return from V7 to V6, extract the included `RestoreCoastalV6.zip` the same way. Only use it over this version. The tools and guide belong outside the mod folder.

For earlier Coastal Volcano versions, extract the full `CoastalVolcanoV7.zip` over your existing project with Lucent V5 and Sandy Plains V8. The four numbered ZIPs together install the same files as the full ZIP. Extract all four to the same destination before starting the game.

## Area 5

The two rock formations use the six MH3U meshes in their original positions. Each formation has its own break controller and wall collision. The three pieces in one formation disappear together. Both use the MHGU Dunes pillar break animation and the same break value of 100 used for the Sandy Plains mounds. This is an adaptation of the GU behavior. The exact damage required in a live hunt remains unconfirmed.

Volvidon, Uragaan, Agnaktor, Brachydios, Stygian Zinogre, Deviljho and Savage Deviljho now use patrols that clear both formations while they stand. The route stays clear even after a formation falls. The destination choices, timer settings, starting locations, gathering tables, small monster spawns and hunter transitions are unchanged.

## Checking a hunt

Watch the monster travel around the pillars before engaging it. Draw an attack toward one formation. Walk across the cleared spot, check that the other formation still blocks movement, then repeat for the other one. Leave and return to Area 5. The offline field guide has switches to see the four expected end states.

The packaged data passed checks on 47 patrol legs, 59 two-way links, four exit approaches and all four combinations of intact and cleared collision. Checks also covered 174 directed moves and 213 timer values across all 13 hunts. The updated room retains all six rock meshes and 71 static meshes. Installing the three V7 files over V6 and applying the rollback each reproduced the target installation byte for byte.

These tests use the packaged data, simplified rendering and simulated mod handlers. They cannot confirm live impacts, animation timing, pursuit behavior, multiplayer synchronization or how the game retains a broken formation after re-entry.

