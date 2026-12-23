<p align="center"><img src=".github/banner.png" width="560" alt="MHGU Definitive Edition"></p>

# MH3U PreWater v4

An independent MH3U port for MHGU built on [Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1). This project organizes the existing PreWater build into **4 maps**, **12 monster packages** and **49 quest bundles**. Baggi and Wroggi each share a package with their Great counterpart.

[Ashen Lao-Shan Lung and v4 setup](notes/prewater-v4.md) · [Phase 2e history](notes/prewater-v3.md) · [Package index](notes/prewater.md) · [Build tools](tools/prewater.py) · [Upstream project](UPSTREAM.md) · [Credits](CREDITS.md)

<img src=".github/icons/Ashen_Lao-Shan_Lung.png" width="72" align="left" alt="Ashen Lao-Shan Lung">

**New in v4** · [Ashen Lao-Shan Lung](monsters/gu/ashen_lao_shan_lung/notes/README.md) has a dedicated actor module, three weapon models and two Fortress quest bundles. The mod routes **11253** to Ashen. The archive also contains **11400**, which has no separate entry in the mod’s unlock table.

## Start here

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

## Work on a package

Use `--list` to see its steps. Run the script without arguments to restore missing files and verify the package. Logs go to `dump/build_logs/`. The module command checks or restores the PreWater core.

```sh
python monsters/3u/ivory_lagiacrus/build.py --list
python monsters/3u/ivory_lagiacrus/build.py
python maps/3u/coastal_volcano/build.py check
python module/build.py prewater
```

## Build the monster modules

Each PreWater monster package has a `module/` directory. The [EM source index](notes/prewater-em.md) links all 15 actors to their C files. Small Baggi uses the Tundra stage archive. The other 14 actors have executable sections.

Install Clang and LLD for these optional steps. The first command compiles one package. The second links all 97 sections and checks them against the v4 reference. Both work without game files.

```sh
python monsters/gu/ashen_lao_shan_lung/build.py em
python module/build.py prewater em --compile-only
```

After importing the private files, run `python module/build.py prewater em` to rebuild the sections in a separate copy of the verified executable. The result goes to `module/out/prewater-em/subsdk1`. The package command below continues to use the original install.

For the nine Tundra quests, run `python monsters/3u/great_baggi/build.py baggi` after the private import. This step checks [small Baggi](monsters/3u/great_baggi/notes/README.md) and writes a separate copy under `module/out/prewater-baggi/`.

## Package the mod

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
python tools/check_repo.py --all
```

The last command needs a Git checkout with a commit. For the original dump-based build, see [CONTRIBUTING.md](CONTRIBUTING.md) and use a separate checkout. The upstream release and installer commands are for the upstream project.

## Credits and license

Based on Scrimas and contributors' [MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition). See the [GPL license](LICENSE), [project credits](CREDITS.md) and [port tool acknowledgments](tools/prewater_src/THIRD_PARTY.md). The PNGs in [.github/icons](.github/icons) illustrate the source index. The GitHub copy excludes the install archives, executable and RomFS. Game artwork belongs to its respective owners.
