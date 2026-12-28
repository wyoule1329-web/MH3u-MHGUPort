# Jhen Mohran G4 V6 on PreWater v4

This source adds two Great Desert sieges to the [Ashen base](prewater-v4.md). V6 is the Jhen revision. PreWater v4 remains the input for its build and all earlier tools.

| [<img src="../.github/icons/Jhen_Mohran.png" alt="Jhen Mohran" width="100">](../monsters/3u/jhen_mohran/notes/README.md) | [<img src="../.github/icons/Hallowed_Jhen_Mohran.png" alt="Hallowed Jhen Mohran" width="100">](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | [<img src="../maps/3u/great_desert_night/notes/Great_Desert_Night.png" alt="Great Desert Night" width="100">](../maps/3u/great_desert_night/README.md) |
| :---: | :---: | :---: |
| [Jhen Mohran](../monsters/3u/jhen_mohran/notes/README.md) | [Hallowed Jhen Mohran](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | [Great Desert Night](../maps/3u/great_desert_night/README.md) |

| Quest | Target | Conditions | Archive |
| --- | --- | --- | --- |
| 11160 · Rumble in the Great Desert | [Jhen Mohran](../monsters/3u/jhen_mohran/notes/README.md) | G4, daytime, 35 minutes | `em092_12` |
| 11161 · Festival on the Sea of Sand | [Hallowed Jhen Mohran](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | G4, [nighttime](../maps/3u/great_desert_night/notes/README.md), 35 minutes | `em092_13` |

Both quests use Dah’ren’s siege mechanics. Each has its own gear, materials, Hunter’s Notes entry and hunt count. The two hunts add 20 armor pieces and 10 weapons. The build includes the back collision, quest result, Tower 3 sky, Lucent weapon rarity and nighttime sand fixes. The original in-game Jhen portraits remain. The V7 and V8 artwork changes are excluded.

## Siege modules in MH3uV3

The combined V3 release includes [`em092_12.c`](../monsters/3u/jhen_mohran/module/em092_12.c) for Jhen and [`em092_13.c`](../monsters/3u/hallowed_jhen_mohran/module/em092_13.c) for Hallowed Jhen. Use the [V3 module commands](prewater-em.md#build-and-verify-mh3uv3) to verify these against the final release. The commands below rebuild the earlier V6 siege update.

## Source check

Run these commands from the folder containing the project README. Python 3.11 or newer can check the catalog without any game files.

```sh
python tools/release.py prewater catalog
python tools/release.py prewater jhen catalog
```

The first command checks the original 5,513 paths and 49 quest bundles. The second checks the Jhen additions and the shared files against that baseline. The resulting mod has 5,588 paths and 51 PreWater quest bundles. Both Ashen bundles retain their original files, including the archived 11400 bundle.

## Build or import

Choose one method. Both produce the same 84 files in `dump/prewater/jhen-v6/Patch/`. The scripts check all file hashes before accepting the output. If a previous build exists, check it first and move its `jhen-v6` folder aside before rebuilding.

### Build from the three local archives

Use the [original PreWater v4 ZIP](prewater-v4.md#identify-the-input), the MHGU RomFS ZIP and the US MH3U Wii U WUA. The RomFS ZIP must contain paths under `romfs/nativeNX/`. A reduced copy can contain the two archives `loc/arc/village/common.arc` and `loc/arc/resident.arc` plus the 1,849 headers under `loc/quest/questData/`.

Use an activated Python environment. The build runs offline tests with assertions enabled. Local files stay outside the source folders. Replace the example file paths with your own.

```sh
python -m pip install -r tools/prewater_src/jhen_g4/requirements.txt
python tools/release.py prewater jhen build "/path/to/MHGU Definitive Edition-MH3uV2.zip" --romfs "/path/to/rom.zip" --wua "/path/to/u.wua"
```

If the original v4 import already recorded its ZIP path, the first argument after `build` is optional. The build uses the original compiled v4 module as a starting point. The regular PreWater EM compiler still targets that original module.

### Import a previously built V6 update

Use the cumulative V6 ZIP with its `Patch/` folder. The importer copies only the expected files and checks each against the source manifest. It never executes code from the ZIP. A small V5 updater alone lacks the other 81 files.

```sh
python tools/release.py prewater jhen import "/path/to/Jhen-G4-v6-Update.zip"
```

## Find the map and portraits

The [Great Desert Night package](../maps/3u/great_desert_night/README.md) supplies the ship and showdown for quest **11161**. A build or import also writes a local copy of its four archives to `maps/3u/great_desert_night/romfs/nativeNX/arc/stage/m43d/`. To restore that folder from an existing V6 build, run the following command from the repository root.

```sh
python maps/3u/great_desert_night/build.py export-map
```

The GitHub [Jhen](../.github/icons/Jhen_Mohran.png) and [Hallowed Jhen](../.github/icons/Hallowed_Jhen_Mohran.png) portraits are exact copies of the HD cells. In the game, both portraits live in the shared `mhgu_de/micon_hd.tex` and `mhgu_de/micon_sd.tex` sheets. The cumulative update contains both sheets and all four night archives. The three-file V5 update assumes they are already installed.

## Check and package

```sh
python tools/release.py prewater jhen check
python tools/release.py prewater jhen package
```

The default output is `dump/release/prewater-jhen-v6/`. It contains the cumulative `Jhen-G4-v6-Update.zip`, the three-file `Jhen-G4-v5-to-v6.zip` and checksums. The small update changes only the module, Hallowed archive and Delex archive. It leaves all icons in place. See the [installation and rollback instructions](../tools/prewater_src/jhen_g4/INSTALL.md).

### Optional complete mod

First restore the original PreWater tree with its usual command if it is missing. Then choose `--full` for one archive or `--split` for independent parts. This checks the original import and the new overlay separately and merges them only during export. Existing outputs are protected. To use a different output directory, supply it immediately after `package`.

```sh
python tools/release.py prewater build "/path/to/MHGU Definitive Edition-MH3uV2.zip"
python tools/release.py prewater jhen package --split
```

Extract every part to the same location. Enable only the combined copy of the mod. Keep the original private ZIP, generated files and personal saves outside Git.

## How the changes fit together

- The [original v4 lock](../tools/prewater.lock.json) and its historical version checks stay intact. The [V6 manifest](../tools/prewater_src/jhen_g4/expected.json) adds 75 paths and updates nine shared paths. Those nine retain their existing owners.
- The new `prewater_jhen` sections in [allocations.toml](../allocations.toml) track the two quests, two monster archives, equipment slots, record IDs and four new night stage archives. Each package exposes the same coordinated build because both hunts share one executable and equipment tables.
- The [build tools](../tools/prewater_src/jhen_g4/README.md) check board order, all eight existing Dah’ren hunts, separate tallies, smithy entries, 87 starting poses per monster and day/night effect selection. The [controller](../tools/prewater_jhen.py) keeps those outputs separate from the stock packages and the v4 import.
- Earlier pooled slays stay on the original count. Use a live game to check final particle blending, visual alignment and multiplayer behavior.
