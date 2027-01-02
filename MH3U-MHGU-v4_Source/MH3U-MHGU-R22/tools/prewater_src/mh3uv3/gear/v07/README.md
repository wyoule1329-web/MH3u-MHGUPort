# Glacial Agnaktor and Lucent Nargacuga gear v7

This kit rebuilds the incremental overlay on top of the merged Baleful v6 mod.
Game data is supplied locally by the user. The kit contains no ROMs or models.
The scripts use Python 3.10+ with assertions enabled. Run from this directory.
DejaVu Sans regular and bold are used for the optional preview.

## Build and check

Set these variables to your own copies of the inputs. PREWATER is the PreWater v4 mod ZIP. BALEFUL is the Baleful v1 overlay for Gigginox v20. Its tundra.bin is unchanged in v2 through v6. GU_ROM contains the MHGU 1.4 loc/arc/resident.arc. GIGGI_WUA is the Wii U MH3U archive used by the project. A ZIP of the merged v6 romfs can also be used for both PREWATER and BALEFUL if its root is romfs. Inputs are read only.

```sh
python -m pip install numpy scipy zstandard pillow
export PREWATER="/path/to/v4.zip"
export BALEFUL="/path/to/Baleful-Gigginox-G2-v1-for-v20.zip"
export GU_ROM="/path/to/rom.zip"
export GIGGI_WUA="/path/to/u.wua"
python build7.py
python verify7.py
python preview7.py
```

Outputs are in dist. Install only the patch ZIP after verification. The build checks the two input file hashes and rejects other revisions. The verifier checks the model slots against the game and mod tables, each table edit, file paths, source weapon geometry and UVs, material references, high-resolution color maps and three test poses. It compares the English MH3U names to the matched model numbers in the local data. These are file checks. They do not run MHGU.

## Scope

* Dual Blades entries 163 and 164 use slot 032. Both MOD and MRL directory names for the left and right hands had suffix 013. Only those four strings change. Both hand models match MH3U pair 036. No compressed asset payload changes.
* Lucent series 1398 and 1399 now use slots 569 and 570. The two 16-bit slot fields are at byte 11 of the respective 127-byte armor records. Only the low byte of each changes. Native slots 533 and 534 and all item IDs remain intact.
* Each Lucent model uses the corresponding MH3U 143 or 144 mesh, UVs and color map. The converter rebuilds joint palettes, edge geometry, material blocks and the mip chain for GU. The source alpha tests are retained only for the intended cutouts. Helmet ornament bones follow the head. Head visibility uses the existing GU hair masks.
* The optional equipment preview uses direct triangle projection with simplified lighting and neutral backing at the player skin surfaces. It omits faces, hair, outlines and the live dye system.

Adapted from the project's earlier conversion helpers and MHGU Definitive Edition. See LICENSE and UPSTREAM-CREDITS.md for the underlying tools. The license for the tools does not confer rights to game assets.
