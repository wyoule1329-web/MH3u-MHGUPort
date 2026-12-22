# Sandy Plains V7

This build uses the original Lucent V5 and Sandy Plains V6 ZIPs as inputs. Extract this kit under your working directory. Use Python 3.12 with assertions enabled. The kit includes scripts and check logs. Game assets and the base mod are external inputs.

## Inputs

Prepare the following paths under the working directory using the supplied game files. Paths on Linux are case sensitive.

- `scratch/3u.elf` holds the USA Wii U executable as a decompressed ELF with .rodata at file offset 0xde4360 and .data at 0xeee360. The tables in fields.py and gather.py are specific to this build.
- `scratch/3u` corresponds to nativeCafe. Include `arc/stage/m02/m02.arc`, all 12 `arc/stage/m02/m02aNN.arc`, `arc/ID/map/ID_map_06.arc`, `arc/ID/ID_res_eng.arc`, `quest/btl/q_11603.quest_btl`, `quest/us/q_11603.quest`, `pop/m002_000000_c_pop.pop`, `pop/m002_000004_f_pop.pop` and `pop/m002_000004_r_pop.pop`.
- Under `scratch/gu/nativeNX`, include MHGU's `eng/arc/resident_eng.arc` and the native `arc/stage/m05d/a01.arc`, `a06.arc`, and `a07.arc` lighting donors in that folder.
- For the hunts, also include the Cafe enemy archives under `scratch/3u/arc/enemy` for em001, em006, em008, em012, em047, em058, em062 and em064. Under `scratch/gu/nativeNX`, provide `loc/arc/resident.arc`, the GU quests q0011204, q0011231, q0011403 and q0011405 under loc/arc/quest with .arc extensions, and em032_00.arc, em044_00.arc and em056_00.arc under arc/enemy.
- The SHA-256 of the base ZIP must be `3b8d22fe7f1abe9a4af14b1308f08350c8da015a9da2692aae92a21eae4aa11f`. The overlay changes two shared files and adds 265 files to the Lucent base. Its module patch accepts only the expected v5 module hash.

- The original SandyPlainsV6.zip has SHA-256 `93bfb30f628361f2d5a262141f65723dcfed3d389fca0fc52e62a25b26284653`.

## Build and verify

```bash
python -m pip install -r src/requirements.txt
python src/prepare.py
python src/v7.py MH3U-Port-Lucent-v5.zip SandyPlainsV6.zip build
python src/verify.py MH3U-Port-Lucent-v5.zip build
python src/v7check.py build/SandyPlainsV7.zip SandyPlainsV6.zip
python src/movecheck.py build/SandyPlainsV7.zip MH3U-Port-Lucent-v5.zip
python src/publish.py build
```

## Installation

Close the game. Back up the existing mod. Merge the single mod folder in SandyPlainsV7.zip into the existing installation of the Lucent V5 base with Sandy Plains V6 and allow overwrites. Alternatively extract all four numbered ZIPs into the same location. Restore the backup to return to V6. The generated restore ZIP reverts the two shared files to the Lucent V5 versions and disables all Sandy Plains quests.

## Changes and checks

- markers.py places the eleven area highlights on the full map in seven languages. The zoomed view keeps its previous settings.
- hills.py replaces twelve static pieces in Area 8 with four independent breakable objects. These use GU break controllers and a downward motion when broken. Each group has its own collision sections. The checks cover the sixteen intact and broken combinations.
- patrol8.py moves six idle patrols around the intact hills. The V6 departure logic and stay timers are unchanged.
- surface.py joins nearby terrain vertices, splits mismatched edges and closes exposed seams. A sand surface beneath Area 10 follows the MH3U floor collision mesh. It adds visual coverage without changing the walkable floor.
- Daytime land fog uses the MH3U colours for each room with ranges and density adapted to GU. Animated distortion stays disabled, including in Areas 8 through 10.

The checks folder includes build output, data checks, simulated movement checks and SHA-256 digests for the game ZIPs. The ARM simulations use mocked game services. Confirm the ring with a tracked monster, check monster impacts on the Area 8 hills, follow an idle patrol and inspect Area 10 at low camera angles in a live hunt. No in-game testing was performed.

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The included mod.py, sbc.py, tex.py, xfs.py, waypoint.py and arcpack.py come from [Definitive Edition 6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. Its stage conversion, quest and alias tools informed this work. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools use the included GPLv3 license. Game materials remain the property of their respective owners.

guigame.py adapts the GUI functions from Definitive Edition’s mapui4u2gu.py. gusdl.py is based on its sdl.py.
