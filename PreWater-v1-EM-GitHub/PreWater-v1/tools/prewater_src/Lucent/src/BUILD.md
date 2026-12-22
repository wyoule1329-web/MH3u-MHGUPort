# Rebuild and checks

Tested with Python 3.12. Use a clean virtual environment and install the pinned dependencies from `requirements.txt`. Keep assertions enabled. Run the commands from the directory containing these scripts.

The first argument is the verified `MH3U-Port-fixed.zip`. The original MH3uPort module SHA-256 must be `e96ce568316a04ebabff09486ba2f2eb2f050abc4cc8db1b1fae8bfda35a78e3`. The runtime changes are specific to this compiled revision. The two input directories below are extracted from the user's MHGU RomFS and MH3U Wii U content archives.

| Input directory | Required relative paths |
|---|---|
| nativeNX | `arc/enemy/em037_00.arc`, `loc/arc/quest/q0011216.arc` |
| nativeCafe | `arc/enemy/em061.arc`, `arc/stage/m25/m25a01.arc`, `arc/ID/ID_com_eng.arc`, `quest/us/q_11824.quest` |

```sh
python -m pip install -r requirements.txt
python build.py "MH3U-Port-fixed.zip" nativeNX nativeCafe out
python test_runtime.py "MH3U-Port-fixed.zip"
python verify.py out
python package.py "MH3U-Port-fixed.zip" out
```

The scripts write the overlay, the rollback archive, a file manifest, the full mod ZIP and checksums. The full packager copies compressed ZIP32 entries from these two exact inputs and checks every uncompressed result. Use a fresh output directory. The source data and full game archives are excluded from the tools ZIP.

## Design and evidence

The IPS remains unchanged. The module extends the existing quest appender after its last row. The G4 check mirrors quest 11405. A separate award check accounts for the difference between the numeric ID's G3 range and the G4 record. Stage selection uses the same descriptor as quest 11153, then resolves the environment arcs to folder m39d. The underlying monster remains GU ID 37. The quest-specific ARC retains the internal names expected by that ID. Its board byte 237 selects cell 37 of the extra icon sheet. The monster list in the Wii U data maps em059, em060 and em061 to tiles 53, 54 and 55. The last tile supplies the icon. The new name entries use questMessage 130 and monsterName 288.

The supplied project contains a compiled custom module. This kit contains the source for the added code and conversion steps. It does not contain the source for that entire older module. Its binary remains an input. `runtime.py` checks the module digest, the overwritten instructions and unused output regions. `test_runtime.py` runs selected ARM paths with Unicorn and simulated game objects. It substitutes game memory allocation, logging, presence checks, the vanilla quest gate and original frame handlers. These tests cannot establish actual scene loading, drawing, combat, progression or save behavior. See README.md for the playtest.

## Attribution

The original mod is MHGU Definitive Edition by Scrimas and contributors. Its credits and license remain in the mod. The included `tex.py` and `arcpack.py` come from [MHGU Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. The project documentation and C module informed the quest, icon and stage integration. The included `addrlib.py` comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools are provided under GPLv3 with the included LICENSE. Input game materials remain the property of their respective owners.
