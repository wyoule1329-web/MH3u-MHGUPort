# Rebuild and checks

Tested with Python 3.12. Use a clean virtual environment and install the pinned dependencies from `requirements.txt`. Keep assertions enabled. Run the commands from the directory containing these scripts.

The first argument is the verified `MH3U-Port-fixed.zip`. The original MH3uPort module SHA-256 must be `e96ce568316a04ebabff09486ba2f2eb2f050abc4cc8db1b1fae8bfda35a78e3`. The runtime changes are specific to this compiled revision. The two input directories below are extracted from the user's MHGU RomFS and MH3U Wii U content archives.

| Input directory | Required relative paths |
|---|---|
| nativeNX | `arc/enemy/em037_00.arc`, `loc/arc/quest/q0011216.arc` |
| nativeCafe | `arc/enemy/em061.arc`, `arc/ID/map/ID_map_21.arc`, `arc/stage/m25/m25.arc`, `arc/stage/m25/m25a01.arc`, `arc/ID/ID_com_eng.arc`, `quest/us/q_11824.quest` |

```sh
python -m pip install -r requirements.txt
python build.py "MH3U-Port-fixed.zip" nativeNX nativeCafe out
python test_runtime.py "MH3U-Port-fixed.zip"
python verify.py out
python package.py "MH3U-Port-fixed.zip" out
```

To make the three-file rollback and incremental download, run `python release.py previous-build out`. The previous build folder must contain the working v1 `Lucent-overlay.zip` and `MH3U-Port-Lucent.zip`.

The scripts write the overlay, the rollback archive, a file manifest, the full mod ZIP and checksums. The full packager copies compressed ZIP32 entries from these two exact inputs and checks every uncompressed result. Use a fresh output directory. The source data and full game archives are excluded from the tools ZIP.

## Design and evidence

The IPS remains unchanged. The module extends the existing quest appender after its last row. The G4 check mirrors quest 11405. A separate award check accounts for the difference between the numeric ID's G3 range and the G4 record. Stage selection uses the same descriptor as quest 11153, then resolves the environment arcs to folder m39d. The underlying monster remains GU ID 37. The quest-specific ARC retains the internal names expected by that ID. Its board byte 237 selects cell 37 of the extra icon sheet. The monster list in the Wii U data maps em059, em060 and em061 to tiles 53, 54 and 55. The last tile supplies the icon. The new name entries use questMessage 130 and monsterName 288.

The supplied project contains a compiled custom module. This kit contains the source for the added code and conversion steps. It does not contain the source for that entire older module. Its binary remains an input. `runtime.py` checks the module digest, the overwritten instructions and unused output regions. `test_runtime.py` runs selected ARM paths with Unicorn and simulated game objects. It substitutes game memory allocation, logging, presence checks, the vanilla quest gate and original frame handlers. These tests cannot establish actual scene loading, drawing, combat, progression or save behavior. See README.md for the playtest.

## v2 conversion notes

The original Wii U Tower at night is m25. Its internal model is m13a01n, the collision paths use m13a01d and the UI bank is ID_map_21. The converter maps Café big-endian triangle lists to GU 24-byte stage vertices and restarted triangle strips. It translates the playfield by (-10000, -0.611889, -9600) and keeps distances unchanged for vertices within 8,000 units. Scenery farther away is fitted to the GU background radius. The original GU material templates are used for the two render passes. GU fog replaces the luminance fog planes. The permanent collision part is rebuilt from the Wii U polygons with new bounds and grids. Shells use the same surfaces. The host's destructible parts stay in the original collision trees.

The quest-specific path hook selects folder 39 for stage kinds 49, 54, 55, 56 and 58. The UI scale is 1.25 with zero offset in the arena. The other Tower quests keep folder 34. Both spawns and the arena perimeter are tested on the decoded output. The local renderer is for visual inspection and does not reproduce the Switch lighting or GPU materials.

The command converter pins the GU input hash in build.py. For the Nargacuga table, the GU variant selector 0x92 has branches that match the original 3U species 61 choice under 0x46. The matcher is restricted to this table. Selector 0 enters the Lucent route through 22 and 23, then 24–26. Their weighted subcalls are checked in order against em061 before the build continues. Group 8 uses the Wii U choice block with the GU prelude. The live enemy ID is still 37. GU-only action definitions are left intact.

The Wii U USA executable has action dispatch tables at 0x024e6b68 and 0x024eede4. The movement handlers at 0x024e53d8 and 0x024e6448 and attack handler at 0x024ea0c8 can call the species-61-only timer setter at 0x024e30f0. The first handler skips the cloak when its mode is 1. The constructor sets a 15-tick lead, a 100-tick window and a 5/6 multiplier. The update at 0x024f2a80 uses 20 and 15 tick opacity ramps. This implementation approximates the fade with a whole-model mask at tick 25 of a 100-tick window, shortened to 83 when enraged. The age advances once per frame, and the repeated parts pass reapplies the mask. Reactions, loss of alert, zero HP and quest changes clear it. The transition is discrete. MHGU particle effects and native attack implementations have not been tested on hardware.

## Attribution

The original mod is MHGU Definitive Edition by Scrimas and contributors. Its credits and license remain in the mod. The included `emc.py`, `mod.py`, `sbc.py`, `tex.py` and `arcpack.py` come from [MHGU Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. The project documentation and C module informed the quest, icon and stage integration. The included `addrlib.py` comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools are provided under GPLv3 with the included LICENSE. Input game materials remain the property of their respective owners.
