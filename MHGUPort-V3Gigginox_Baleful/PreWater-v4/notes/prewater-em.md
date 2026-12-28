# Monster modules

## MH3uV3 actor modules

| Icon | Monster | ARM source | Coverage |
| :---: | --- | --- | --- |
| [<img src="../.github/icons/Gigginox.png" width="56" alt="Gigginox">](../monsters/3u/gigginox/notes/README.md) | [Gigginox](../monsters/3u/gigginox/notes/README.md) | [`em003_12.c`](../monsters/3u/gigginox/module/em003_12.c) | Quest selection and the normal and enraged skin switch |
| [<img src="../.github/icons/Giggi.png" width="56" alt="Giggi">](../monsters/3u/giggi/notes/README.md) | [Giggi](../monsters/3u/giggi/notes/README.md) | [`ems044_12.c`](../monsters/3u/giggi/module/ems044_12.c) | Tundra placement, hatch reserves and AI activation |
| [<img src="../.github/icons/Baleful_Gigginox.png" width="56" alt="Baleful Gigginox">](../monsters/3u/baleful_gigginox/notes/README.md) | [Baleful Gigginox](../monsters/3u/baleful_gigginox/notes/README.md) | [`em003_13.c`](../monsters/3u/baleful_gigginox/module/em003_13.c) | Electric sac timing and hitzone selection |
| [<img src="../.github/icons/Jhen_Mohran.png" width="56" alt="Jhen Mohran">](../monsters/3u/jhen_mohran/notes/README.md) | [Jhen Mohran](../monsters/3u/jhen_mohran/notes/README.md) | [`em092_12.c`](../monsters/3u/jhen_mohran/module/em092_12.c) | Siege routing, deck selection and name lookup |
| [<img src="../.github/icons/Hallowed_Jhen_Mohran.png" width="56" alt="Hallowed Jhen Mohran">](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | [Hallowed Jhen Mohran](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | [`em092_13.c`](../monsters/3u/hallowed_jhen_mohran/module/em092_13.c) | Night stage selection and siege result portraits |

The five modules cover 57 sections in the combined MH3uV3 release through Hunts v18. Each large monster owns its quest board, unlock, hunt counter, Hunter’s Notes and result icon records. The Tundra hunts share one quest resolver. Both siege quests use the same combat host. The [Jhen build](prewater-jhen.md) and [V3 source stages](../tools/prewater_src/mh3uv3/README.md) contain the other runtime and asset changes.

### Build and verify MH3uV3

Use Python 3.11 or later with Clang and LLD on your PATH. The reference build uses LLVM 19. Run these commands from the folder containing `module` and `tools`. Each package command compiles and links one actor. The final command checks all five together. These commands work without game files.

```sh
python monsters/3u/gigginox/build.py em
python monsters/3u/giggi/build.py em
python monsters/3u/baleful_gigginox/build.py em
python monsters/3u/jhen_mohran/build.py em
python monsters/3u/hallowed_jhen_mohran/build.py em
python module/build.py prewater em --mh3uv3 --compile-only
```

The [V3 linker](../tools/prewater_mh3uv3_em.py) checks section lengths, overlap and each actor’s SHA-256 fingerprint. Its addresses reflect the final V3 quest board. The original PreWater v4 build keeps its own layout.

To compare the linked sections directly with an extracted [V3 download](mh3uv3.md), supply the original V3 core. This command is read-only.

```sh
python module/build.py prewater em --mh3uv3 --input "/path/to/MHGU Definitive Edition-MH3uV2.5/exefs/subsdk1"
```

To write a separate copy, append `--output module/out/mh3uv3-em/subsdk1` with a new destination. For intentional edits, add `--allow-edits`. The builder checks the original V3 core, replaces only the selected sections and updates the affected segment checksums. It refuses to overwrite an existing file.

## PreWater v4 monster modules

Each package declares its main actor in `package.toml` under `code`. The Baggi and Wroggi packages use `companion_code` for their small monsters. The catalog checks the C filenames against `actors` and `stage_actors` in [allocations.toml](../allocations.toml).

| Icon | Actor | Source | What the source controls |
| --- | --- | --- | --- |
| <img src="../.github/icons/Ashen_Lao-Shan_Lung.png" width="48" alt=""> | Ashen Lao-Shan Lung | [em012_01.c](../monsters/gu/ashen_lao_shan_lung/module/em012_01.c) | Fortress quest, actor selection, records and portraits |
| <img src="../.github/icons/Glacial_Agnaktor.png" width="48" alt=""> | Glacial Agnaktor | [em049_01.c](../monsters/3u/glacial_agnaktor/module/em049_01.c) | Registry entry |
| <img src="../.github/icons/Great_Baggi.png" width="48" alt=""> | Great Baggi | [em085_02.c](../monsters/3u/great_baggi/module/em085_02.c) | Registry entry and quest routing |
| <img src="../.github/icons/Baggi.png" width="48" alt=""> | Baggi | [ems034_00.c](../monsters/3u/great_baggi/module/ems034_00.c) | [Tundra resources, spawn rows and subquests](../monsters/3u/great_baggi/notes/README.md) |
| <img src="../.github/icons/Great_Wroggi.png" width="48" alt=""> | Great Wroggi | [em085_13.c](../monsters/3u/great_wroggi/module/em085_13.c) | Quest routing and hunt records |
| <img src="../.github/icons/Wroggi.png" width="48" alt=""> | Wroggi | [ems034_13.c](../monsters/3u/great_wroggi/module/ems034_13.c) | Small monster routing and hunt records |
| <img src="../.github/icons/Green_Nargacuga.png" width="48" alt=""> | Green Nargacuga | [em037_12.c](../monsters/3u/green_nargacuga/module/em037_12.c) | Routing, hunt records and projectile references |
| <img src="../.github/icons/Ivory_Lagiacrus.png" width="48" alt=""> | Ivory Lagiacrus | [em046_01.c](../monsters/3u/ivory_lagiacrus/module/em046_01.c) | Registry entry |
| <img src="../.github/icons/Jade_Barroth.png" width="48" alt=""> | Jade Barroth | [em044_01.c](../monsters/3u/jade_barroth/module/em044_01.c) | Registry entry |
| <img src="../.github/icons/Lucent_Nargacuga.png" width="48" alt=""> | Lucent Nargacuga | [em037_02.c](../monsters/3u/lucent_nargacuga/module/em037_02.c) | Quest routing, hunt records, sharpen state, spin hitboxes and aimed quills |
| <img src="../.github/icons/Purple_Ludroth.png" width="48" alt=""> | Purple Ludroth | [em047_13.c](../monsters/3u/purple_ludroth/module/em047_13.c) | Quest routing and hunt records |
| <img src="../.github/icons/Rust_Duramboros.png" width="48" alt=""> | Rust Duramboros | [em055_12.c](../monsters/3u/rust_duramboros/module/em055_12.c) | Routing, hunt records and projectile references |
| <img src="../.github/icons/Sand_Barioth.png" width="48" alt=""> | Sand Barioth | [em042_12.c](../monsters/3u/sand_barioth/module/em042_12.c) | Routing, hunt records and projectile references |
| <img src="../.github/icons/Steel_Uragaan.png" width="48" alt=""> | Steel Uragaan | [em045_12.c](../monsters/3u/steel_uragaan/module/em045_12.c) | Routing, hunt records and projectile references |
| Stock | Uroktor | [ems040_13.c](../maps/3u/coastal_volcano/module/ems040_13.c) | Coastal Volcano archive selection |

The PreWater v4 table uses 14 PNGs in [the icons folder](../.github/icons). Twelve come from the working PreWater icons. Baggi and Great Baggi use the two distinct MH3U portraits, and Phase 2 restores Great Baggi in the game’s HD and SD atlases. Uroktor keeps its stock icon. These images only affect the repository.

## Building and verifying

Run these commands at the project root with Python 3.11 or newer. Put `clang` and `ld.lld` on your PATH. The reference check was tested on Linux using LLVM 19.

```sh
python tools/release.py prewater catalog
python monsters/3u/great_wroggi/build.py em
python maps/3u/coastal_volcano/build.py em
python module/build.py prewater em --compile-only
```

A package's `em` step compiles its sources in a temporary directory. The final command links the Tundra profile separately from the executable sections. It checks section placement, size and a SHA-256 fingerprint of the linked sections without using any game files.

After the [private import](../README.md#start-here), run the following to compare directly with the shipped executable.

```sh
python tools/release.py prewater check
python module/build.py prewater em
```

The builder verifies `module/out/prewater/exefs/subsdk1`, keeps its four relocated name pointers and compares all 97 sections. It writes the result to `module/out/prewater-em/subsdk1`. An unmodified build must reproduce the entire file byte for byte.

## Ashen Lao-Shan Lung

The [v4 module](../monsters/gu/ashen_lao_shan_lung/module/em012_01.c) adds 25 sections to the existing 72. The final tally and Notes terminators now follow Ashen. See the [v4 checks](prewater-v4.md#verification) to compare against a separate copy of the Phase 2e executable.

## Phase 2e routing

The [Green module](../monsters/3u/green_nargacuga/module/em037_12.c) contributes seven more sections. It listens for a successful native release before taking the fallback path. That fallback is limited to action 7/1 and samples the target at release. Three shared branches in the Lucent file call Green’s helpers.

The [small Wroggi module](../monsters/3u/great_wroggi/module/ems034_13.c) adds three routing sections. The active tally table starts at `0x176c00` and ends with the Wroggi rows, the Ashen row and a zero record. The retired copy remains untouched. [Phase 2 builders](prewater-v3.md) supply the shared UI and map changes.

## Lucent in V2

The [Lucent module](../monsters/3u/lucent_nargacuga/module/em037_02.c) adds 26 ARM sections to the original 36. The motion hook calls the selector at `0x176000`. The older selector at `0x178e40` remains in the binary for layout fidelity. The native return hook records a successful launch so the fallback can skip that release.

The source for the matching 24 projectile profiles is [Frost/fans.py](../tools/prewater_src/Frost/fans.py). See the [V2 guide](prewater-v2.md) for the historical rebuild and verification commands.

## Changing one actor

Use the table above to find the source. Keep Great Baggi and Great Wroggi separate. The quest selects which actor to load. Lucent uses a different ID in Hunter's Notes from the one in its archive filename.

Run the package's `em` step first. For an intentional change, review the differences reported by the normal build, then choose a fresh output path.

```sh
python module/build.py prewater em --allow-edits --output module/out/test-01/subsdk1
```

The builder rejects overlapping sections, size changes, unexpected input versions and attempts to overwrite a different file. The separate result stays outside the standard release ZIP. Test it in a separate local mod copy. Keep all game data and build outputs out of Git.

## Scope

These sources reconstruct the actor records and routing instructions used by PreWater v4 on Definitive 6.0.1. The [builder](../tools/prewater_em.py) uses [shared record definitions](../module/prewater_em.h), generated IDs and fixed ARMv7 section addresses. Earlier port scripts are preserved in [tools/prewater_src](../tools/prewater_src/README.md).

The installation did not contain all the original C sources. Shared runtime code and other executable sections still come from the verified PreWater v4 binary. The package folders hold their own local models, textures and data after import. The GitHub copy contains source, metadata and documentation artwork.
