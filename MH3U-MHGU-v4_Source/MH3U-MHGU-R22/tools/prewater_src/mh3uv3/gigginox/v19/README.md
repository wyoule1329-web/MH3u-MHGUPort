# Gigginox G2 v19

This kit rebuilds the one-file MHGU 1.4 update for The Creeping Venom. The supplied v18 installation is the intended base. See Install.txt for installation and rollback.

## Rebuild

Use Python 3.10 or later with assertions enabled. Both scripts use the standard library. The release used Python 3.12.14 and zlib 1.3.2. Choose a new output directory.

```sh
python build19.py --base /path/to/working-v18 --out release
python test19.py --v18 /path/to/working-v18 --release release
```

The builder also accepts the original em003_12.arc or the v16-to-v17 ZIP as input. The v17 update supplied the archive that remained in v18. The v17-to-v18 ZIP only contains the runtime module. Every build verifies the original archive by SHA-256. The optional second command also checks the installed quest, small monster and module. Neither script modifies the input.

## What changed

Archive entry 649 is the ARCS list used by the shell resources. Each record contains a path CRC and type. The texture, material and model for the brood effect were renamed during v3. Records 49 through 51 still identified the donor assets. Repointing them preserves their types and uses the paths of the existing Gigginox resources. The delayed venom effect added in v10 has two cues in the PEL file. Its EFL record now precedes that file in the list. The list grows from 427 to 428 entries.

The builder recompresses only the list, updates the entry lengths and adjusts subsequent offsets. It verifies the 671 other compressed streams against the input. It checks every key and scans for nested path strings. The string scan covers the recognized path formats in these archives. It cannot detect every possible name constructed by the game.

The update makes no changes to quest logic, monster behavior, load timers, effects themselves, equipment, save data or the shared Tundra. The long wait was reported on Suyu. The file checks cannot measure how much time the loader spent on the invalid references or establish that they were the only cause.
