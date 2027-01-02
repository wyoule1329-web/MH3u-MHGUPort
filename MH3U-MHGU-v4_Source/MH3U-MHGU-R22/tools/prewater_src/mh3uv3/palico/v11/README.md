# Palico monster materials and Green Nargacuga rewards v11

This is an incremental update for the merged v10 PreWater MHGU 1.4 mod. The builder consumes the unchanged v9 runtime retained by v10, each modded monster archive referenced by loot.json, the v10 Green Nargacuga quest and your clean MHGU 1.4 result.arc. Inputs are read only. Keep this source kit outside the installed mod.

## Rebuild

Use Python 3.10+ with assertions enabled. From this directory run the following commands, substituting your local paths.

```sh
python -m pip install keystone-engine==0.9.2 unicorn==2.1.4
python patch11.py "/path/to/merged-v10" "/path/to/clean/romfs/nativeNX/loc/arc/result.arc"
python verify11.py "dist/Palico-Monster-Materials-v10-to-v11.zip" "/path/to/merged-v10"
```

The module, quest, result archive and source loot payloads have version checks. The supplied v10 has no separate result.arc. A different existing override needs a manual merge. The install ZIP contains exactly three files. Use Install.txt for deployment and rollback.

## How the update works

* The original results archive has 979 entries. The builder retains every directory record and payload. It puts 86 extra loot tables in unused directory space with the new compressed data at the end of the archive. This includes 17 private keys for quests that reuse a host resource name. The resource hook checks type, quest ID, original key and successful lookup before substituting a loaded resource. On a miss the previous runtime handles the request.
* The result handler uses the current quest context or the existing cached result context. For the two buddy lists it applies the mappings in loot.json before and after the existing update. This covers the + shortcut and lists populated during that frame. Only item IDs change. Counts, empty slots, the primary list, field pouch and appraisal list are left alone. Repeating a pass gives the same IDs.
* The 58 groups in rules cover 133 unique quest IDs. Some quests have multiple monsters. Where the mod marks a shared host assignment as ambiguous, the matching monster relies on its own loot resource. The fallback avoids converting legitimate base-monster items on those hunts. If the game has already merged indistinguishable base drops there, that source cannot be recovered from the item ID.
* Mappings follow the port's available materials for the relevant rank. Some donor parts lack a direct equivalent. For example, the Green hunt uses G.Narga Dapples for the host's fur and lash. The Great Jaggi G1 results table uses the functional Hide+ and Claw+ pool in place of a placeholder. Some items are deliberately shared. Normal Nargacuga keeps its original table and Lucent retains its Moonshard.
* Green Nargacuga quest 11294 now uses item 1135 for the last single-shard slot in each of its two reward pools (4% and 3%). The runtime restores its two 4% bonus slots at the same positions as the host's G-rank table. The private Green result table restores the 2% and 1% rare slots. The item conversion leaves 1135 alone on Green. No field monster archives are installed.
* New runtime code and data occupy reserved space in the existing module. Branches at 0x7ac and 0x177190 chain to the previous handlers. The two embedded bonus IDs and text digest also change. No save or gear layouts change.

## Tests

verify11.py checks ZIP and module integrity, the deterministic build of the runtime when given v10, new archive entries, Green mantle chances and the actual ARM result callback under Unicorn. Native GU UI, resource manager and item box calls are simulated. The page assignments follow the mod's result selector and the game's message order. These checks cannot confirm live resource lifetime, game-side reward generation or which list a particular move fills. Verification.txt also records separate integration checks against the original project files.

## Credits

This kit contains the new v11 source and data definitions. See UPSTREAM-CREDITS.md and LICENSE for the underlying MHGU Definitive Edition mod. The code in this kit is distributed under GPL-3.0-or-later. The license does not cover game data. Supply the prior mod and game files separately.
