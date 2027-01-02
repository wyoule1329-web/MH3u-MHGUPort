<p align="center"><img src=".github/banner.png" width="560" alt="MHGU Definitive Edition"></p>

# MH3U for MHGU · R22

[Build and verify](notes/r22.md) · [Monster roster](monsters/3u/README.md) · [Maps](maps/3u/README.md) · [High Rank hunts](peco/R21.md) · [Armor and installation](peco/R22.md)

R22 builds on **MHGU 1.4 and MH3uV3** with Definitive Edition 6.0.1. This repository includes the V3 project and the source for the expansion through R22. The build reads your local game files and creates a single patch for a clean MH3uV3 installation.

| Monster | Hub G1 | Location and roamer | Equipment | Module |
| :---: | --- | --- | --- | --- |
| [<img src=".github/icons/Qurupeco.png" width="88" alt="Qurupeco"><br>Qurupeco](monsters/3u/qurupeco/notes/README.md) | A Voice in the Sand · 11165 | [Sandy Plains](maps/3u/sandy_plains/notes/README.md) · Rathian | X and S armor · 7 weapons | [em008_12](monsters/3u/qurupeco/module/em008_12.py) |
| [<img src=".github/icons/Crimson_Qurupeco.png" width="88" alt="Crimson Qurupeco"><br>Crimson Qurupeco](monsters/3u/crimson_qurupeco/notes/README.md) | Thunder Without Rain · 11166 | [Deserted Island](maps/3u/deserted_island/notes/README.md) · Nargacuga | Z and U armor · 7 weapons | [em008_13](monsters/3u/crimson_qurupeco/module/em008_13.py) |

Both birds have Monster List portraits, calls, breakable parts and independent hunt selection. Qurupeco strikes its flints for fire. Crimson sparks during the wing clap. Their High Rank hunts appear together after Kut-Ku at Village 7★ and Hub 4★.

- **Sandy Plains** has 39 exits, a climbable Area 7 ledge, two gliding birds, windblown sand and heat haze. [Explore the map changes](maps/3u/sandy_plains/notes/README.md).
- **High Rank** adds 12 Village and 12 Hub hunts, materials and armor for both classes. The [quest order](peco/R21.md) groups the hunts with related species. [R22 armor](peco/R22.md) uses MHGU defense and upgrade values and corrects helmet fit.
- **Verification** covers all 577 files in the [complete patch manifest](release/r22/manifest.json). Open the [offline checker](release/r22/Check-R22.html) locally to inspect an installed mod folder.

## Explore the source

Run these commands with Python 3.11 or newer. They use the standard library and require no game files.

```sh
python tools/release.py r22 catalog
python tools/release.py r22 quests
python tools/test_r22.py
```

For a playable build, follow the [R22 build guide](notes/r22.md). The source ZIP is for development. Keep local inputs in `sources/` and generated files in `out/`. [Credits](CREDITS.md) · [License](LICENSE)

---

## V3 base and earlier releases

The original V3 notes below cover the baseline required by R22. The V3 download alone ends before the Qurupeco expansion.

**[Download the complete V3 build](https://drive.google.com/file/d/1MjyApnnk9ml4JcevEsm8C4Z_0Vb5T4O_/view?usp=drive_link)** · [Installation and changes](notes/mh3uv3.md) · [V3 source](tools/prewater_src/mh3uv3/README.md)

Hunt Gigginox and Baleful Gigginox in the Tundra, find Giggi in the caves, and forge the X and Z equipment sets. V3 includes the G4 Jhen sieges and all changes through Hunts v18. The playable ZIP still extracts to a folder ending in `MH3uV2.5`.

## Tundra monsters

| [<img src=".github/icons/Gigginox.png" width="96" alt="Gigginox">](monsters/3u/gigginox/notes/README.md) | [<img src=".github/icons/Giggi.png" width="96" alt="Giggi">](monsters/3u/giggi/notes/README.md) | [<img src=".github/icons/Baleful_Gigginox.png" width="96" alt="Baleful Gigginox">](monsters/3u/baleful_gigginox/notes/README.md) |
| :---: | :---: | :---: |
| [Gigginox](monsters/3u/gigginox/notes/README.md) | [Giggi](monsters/3u/giggi/notes/README.md) | [Baleful Gigginox](monsters/3u/baleful_gigginox/notes/README.md) |

[All MH3U monsters](monsters/3u/README.md) · [Monster modules](notes/prewater-em.md)

| Hub | Quest | Target |
| --- | --- | --- |
| G2 | The Creeping Venom | Gigginox |
| G2 | Static in the Tundra | Baleful Gigginox |
| G3 | White Squall | Ivory Lagiacrus |

Use the [V3 guide](notes/mh3uv3.md) to check the download. The build instructions below describe the earlier source packages that V3 builds on.

## PreWater v4 · Jhen Mohran G4 V6

An independent MH3U port for MHGU built on [Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1). The Jhen G4 build includes **[5 MH3U map packages](maps/3u/README.md)**, **14 monster packages** and **51 quest bundles**. The original Ashen v4 build is also available.

## G4 sieges

| [<img src=".github/icons/Jhen_Mohran.png" alt="Jhen Mohran" width="100">](monsters/3u/jhen_mohran/notes/README.md) | [<img src=".github/icons/Hallowed_Jhen_Mohran.png" alt="Hallowed Jhen Mohran" width="100">](monsters/3u/hallowed_jhen_mohran/notes/README.md) | [<img src="maps/3u/great_desert_night/notes/Great_Desert_Night.png" alt="Great Desert Night" width="100">](maps/3u/great_desert_night/README.md) |
| :---: | :---: | :---: |
| [Jhen Mohran](monsters/3u/jhen_mohran/notes/README.md) | [Hallowed Jhen Mohran](monsters/3u/hallowed_jhen_mohran/notes/README.md) | [Great Desert Night](maps/3u/great_desert_night/README.md) |

| G4 quest | Hunt | Setting |
| --- | --- | --- |
| 11160 · Rumble in the Great Desert | [Jhen Mohran](monsters/3u/jhen_mohran/notes/README.md) | Day, 35 minutes |
| 11161 · Festival on the Sea of Sand | [Hallowed Jhen Mohran](monsters/3u/hallowed_jhen_mohran/notes/README.md) | [Great Desert Night](maps/3u/great_desert_night/README.md), 35 minutes |

The two sieges have separate hunt counts, materials and Hunter’s Notes entries. They add 20 armor pieces and 10 weapons. V6 includes the footing, smithy, result screen, Tower 3, Lucent rarity and nighttime sand fixes. It keeps the original portraits and excludes both later icon revisions.

**[Build or import Jhen G4](notes/prewater-jhen.md)** · [Install in Suyu](tools/prewater_src/jhen_g4/INSTALL.md) · [Source and tests](tools/prewater_src/jhen_g4/README.md)

Check the combined catalog from this folder with Python 3.11 or newer. No private inputs are needed for this command.

```sh
python tools/release.py prewater jhen catalog
```

The [night map builder](maps/3u/great_desert_night/tools/build_great_desert_night.py) runs with the two sieges. A Jhen build or import writes all four night archives to the local map package and the installable update. Use the `prewater jhen` commands for the new sieges. The original `prewater` commands below keep the Ashen base available independently.

## Ashen base

[Ashen Lao-Shan Lung and v4 setup](notes/prewater-v4.md) · [Phase 2e history](notes/prewater-v3.md) · [Package index](notes/prewater.md) · [Build tools](tools/prewater.py) · [Upstream project](UPSTREAM.md) · [Credits](CREDITS.md)

<img src=".github/icons/Ashen_Lao-Shan_Lung.png" width="72" align="left" alt="Ashen Lao-Shan Lung">

**New in v4** · [Ashen Lao-Shan Lung](monsters/gu/ashen_lao_shan_lung/notes/README.md) has a dedicated actor module, three weapon models and two Fortress quest bundles. The mod routes **11253** to Ashen. The archive also contains **11400**, which has no separate entry in the mod’s unlock table.

## Import the original v4 base

Use Python 3.11 or later on Linux or Windows. Run the commands from this directory. Use `python3` if that is your Python command.

Keep `MHGU Definitive Edition-MH3uV2.zip` outside the checkout. In a clean source directory, import it once using its local path. The v4 input contains **Ashen Lao-Shan Lung** under the root `MHGU Definitive Edition-MH3uV2`. The filename is shared with earlier builds. Check the [input checksum](notes/prewater-v4.md#identify-the-input) first.

Keep earlier imports and local edits in their own directory. Use a clean v4 source directory for this import.

```sh
python tools/release.py prewater build "MHGU Definitive Edition-MH3uV2.zip"
```

After import, verify the local installation at any time.

```sh
python tools/release.py prewater check
```

The check covers 5,513 files. The build restores missing files without overwriting local edits. It uses the executable and converted game files from the supplied ZIP. The [v3 guide](notes/prewater-v3.md) links to the editable maps, monster effects and quill code. The installed archive alone cannot regenerate the entire custom executable from source.

## Work on a base package

Use `--list` to see its steps. Run the script without arguments to restore missing files and verify the package. Logs go to `dump/build_logs/`. The module command checks or restores the PreWater core.

```sh
python monsters/3u/ivory_lagiacrus/build.py --list
python monsters/3u/ivory_lagiacrus/build.py
python maps/3u/coastal_volcano/build.py check
python module/build.py prewater
```

## Build the monster modules

[Gigginox, Giggi, Baleful Gigginox and both Jhen modules](notes/prewater-em.md#mh3uv3-actor-modules) compile against the combined V3 release. Verify all five with Clang and LLD using the following command.

```sh
python module/build.py prewater em --mh3uv3 --compile-only
```

### Original PreWater v4 modules

Each original PreWater v4 monster package has a `module/` directory. The [EM source index](notes/prewater-em.md) links all 15 actors to their C files. Small Baggi uses the Tundra stage archive. The other 14 actors have executable sections.

Install Clang and LLD for these optional steps. The first command compiles one package. The second links all 97 sections and checks them against the v4 reference. Both work without game files.

```sh
python monsters/gu/ashen_lao_shan_lung/build.py em
python module/build.py prewater em --compile-only
```

After importing the private files, run `python module/build.py prewater em` to rebuild the sections in a separate copy of the verified executable. The result goes to `module/out/prewater-em/subsdk1`. The package command below continues to use the original install.

For the nine Tundra quests, run `python monsters/3u/great_baggi/build.py baggi` after the private import. This step checks [small Baggi](monsters/3u/great_baggi/notes/README.md) and writes a separate copy under `module/out/prewater-baggi/`.

## Package the original v4 mod

```sh
python tools/release.py prewater package --split
```

This writes independent ZIPs to `dump/release/prewater/`. Extract all parts into the same location. Omit `--split` for one large ZIP. Both options preserve the supplied folder name ending in `MH3uV2` and verify each exported file. Choose a fresh destination for another build.

Keep a backup of the active mod and save. Use the manual installation method. The old installer receipt describes stock 6.0.1. An upstream repair can revert custom files. See [package boundaries and editing](notes/prewater.md).

## GitHub workflow

Use the source copy for GitHub. Keep the private input ZIP, any earlier input archives, `dump/`, `romfs/`, `gen/` and `module/out/` local. Inspect `git status` and stage specific source paths. The existing GitHub Actions workflow checks the repository, IDs, Python and C. The PreWater catalog check verifies every quest bundle without requiring game files.

```sh
python tools/alloc.py
python tools/release.py prewater catalog
python tools/prewater_v2.py
python tools/prewater_v3.py
python tools/prewater_v4.py
python tools/release.py prewater jhen catalog
python tools/test_prewater_jhen.py
python tools/check_repo.py --all
```

The last command needs a Git checkout with a commit. For the original dump-based build, see [CONTRIBUTING.md](CONTRIBUTING.md) and use a separate checkout. The upstream release and installer commands are for the upstream project.

## Credits and license

Based on Scrimas and contributors' [MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition). See the [GPL license](LICENSE), [project credits](CREDITS.md) and [port tool acknowledgments](tools/prewater_src/THIRD_PARTY.md). The PNGs in [.github/icons](.github/icons) illustrate the source index. The GitHub copy excludes the install archives, executable and RomFS. Game artwork belongs to its respective owners.
