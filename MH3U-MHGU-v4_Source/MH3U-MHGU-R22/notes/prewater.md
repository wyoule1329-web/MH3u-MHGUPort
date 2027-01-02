# MH3U package index

[Current V3 release and installation](mh3uv3.md) · [V3 source and checks](../tools/prewater_src/mh3uv3/README.md)

[All five MH3U map packages](../maps/3u/README.md) · [Jhen G4 additions](#jhen-g4-v6-additions)

## V3 Tundra additions

| [<img src="../.github/icons/Gigginox.png" width="100" alt="Gigginox">](../monsters/3u/gigginox/notes/README.md) | [<img src="../.github/icons/Giggi.png" width="100" alt="Giggi">](../monsters/3u/giggi/notes/README.md) | [<img src="../.github/icons/Baleful_Gigginox.png" width="100" alt="Baleful Gigginox">](../monsters/3u/baleful_gigginox/notes/README.md) |
| :---: | :---: | :---: |
| [Gigginox](../monsters/3u/gigginox/notes/README.md) | [Giggi](../monsters/3u/giggi/notes/README.md) | [Baleful Gigginox](../monsters/3u/baleful_gigginox/notes/README.md) |

[Monster packages](../monsters/3u/README.md) · [Actor sources](prewater-em.md) · [Tundra](../maps/3u/tundra/notes/README.md)

The two G2 hunts add quest bundles 11162 and 11163. Giggi has a separate small monster archive and appears in seven hunts. V3 brings the combined port to **17 monster packages and 53 quest bundles**, including the Ashen and Jhen packages.

## Ashen v4

The [v4 import](prewater-v4.md) preserves all v3 assignments, updates five files and adds 24. The resulting tree has 5,513 paths. It assigns 4,339 paths from the original Definitive manifest to their packages, accounts for 1,173 additional port files and stores the original install receipt with the core. The 49 quest bundles each contain an ARC, an EXT, a QDL and seven localized GMDs.

| Package | Quest IDs | Local files |
|---|---|---:|
| [Tundra](../maps/3u/tundra/notes/README.md) | 11157, 11159, 11198, 11296, 11297, 11298 | 150 |
| [Tower 3](../maps/3u/tower_3/notes/README.md) | Hosted by Lucent Nargacuga | 25 |
| [Sandy Plains](../maps/3u/sandy_plains/notes/README.md) | 11199, 11278, 11279, 11280, 11281, 11282, 11283, 11284, 11285, 11286, 11287, 11288, 11289, 11290, 11291, 11292 | 268 |
| [Coastal Volcano](../maps/3u/coastal_volcano/notes/README.md) | 11197, 11263, 11264, 11265, 11266, 11267, 11268, 11269, 11270, 11271, 11272, 11273, 11274, 11275 | 245 |
| [Great Baggi and Baggi](../monsters/3u/great_baggi/notes/README.md) | 11156 | 34 |
| [Jade Barroth](../monsters/3u/jade_barroth/notes/README.md) | 11158 | 62 |
| [Glacial Agnaktor](../monsters/3u/glacial_agnaktor/notes/README.md) | 11295 | 60 |
| [Ivory Lagiacrus](../monsters/3u/ivory_lagiacrus/notes/README.md) | 11299 | 63 |
| [Lucent Nargacuga](../monsters/3u/lucent_nargacuga/notes/README.md) | 11369 | 22 |
| [Great Wroggi and Wroggi](../monsters/3u/great_wroggi/notes/README.md) | 11276 | 34 |
| [Purple Ludroth](../monsters/3u/purple_ludroth/notes/README.md) | 11277 | 35 |
| [Steel Uragaan](../monsters/3u/steel_uragaan/notes/README.md) | 11293 | 38 |
| [Green Nargacuga](../monsters/3u/green_nargacuga/notes/README.md) | 11294 | 40 |
| [Rust Duramboros](../monsters/3u/rust_duramboros/notes/README.md) | 11251 | 36 |
| [Sand Barioth](../monsters/3u/sand_barioth/notes/README.md) | 11252 | 37 |
| [Ashen Lao-Shan Lung](../monsters/gu/ashen_lao_shan_lung/notes/README.md) | 11253 and 11400 (archived) | 24 |

## Jhen G4 V6 additions

| [<img src="../.github/icons/Jhen_Mohran.png" alt="Jhen Mohran" width="100">](../monsters/3u/jhen_mohran/notes/README.md) | [<img src="../.github/icons/Hallowed_Jhen_Mohran.png" alt="Hallowed Jhen Mohran" width="100">](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | [<img src="../maps/3u/great_desert_night/notes/Great_Desert_Night.png" alt="Great Desert Night" width="100">](../maps/3u/great_desert_night/README.md) |
| :---: | :---: | :---: |
| [Jhen Mohran](../monsters/3u/jhen_mohran/notes/README.md) | [Hallowed Jhen Mohran](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | [Great Desert Night](../maps/3u/great_desert_night/README.md) |

Use the [Jhen commands](prewater-jhen.md) to build both sieges on the base catalog. Their 75 new paths and nine shared updates bring the total to 5,588. The original owners keep their shared paths. Both Ashen quest bundles remain unchanged.

| Package | Quest | New paths |
| --- | --- | ---: |
| [Jhen Mohran](../monsters/3u/jhen_mohran/notes/README.md) | 11160 | 38 |
| [Hallowed Jhen Mohran](../monsters/3u/hallowed_jhen_mohran/notes/README.md) | 11161 | 33 |
| [Great Desert Night](../maps/3u/great_desert_night/README.md) | Used by 11161 | 4 |

## How the copy relates to Definitive

The package layout follows [Definitive v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254). The custom module already handles the imported actors and quests. The PreWater section in [allocations.toml](../allocations.toml) records those existing assignments separately from the upstream registry. The profile field in each imported package keeps the default Definitive build from allocating them twice. The 1.0.0 package version identifies this import layout.

The imported data files remain under the owning package's `gen/`. The remaining assets live under its `romfs/nativeNX/`. The archived executable, IPS, metadata and shared resources are grouped under `module/out/prewater/`. Keep the data files, icons and executable from one version together.

Five files differ from the stock installer receipt. They are the IPS, `subsdk1`, `delex.bin` and both `micon` textures. The receipt is retained to reproduce the supplied installation. Use the local SHA-256 checks below to verify this project. Running an upstream repair can undo the port.

## Reproducibility

- The input ZIP `MHGU Definitive Edition-MH3uV2.zip` has SHA-256 `a3bf8e66b9fefa64fcfbf26c1df43d3c42a5d82621878a7a7bead0b1473e903c`.
- [The lock file](../tools/prewater.lock.json) records the original folder name and each owner's install path, size and SHA-256. It contains no asset payloads.
- The archive is an installed build. Rebuilding its complete modified executable from C alone would need source that was absent from the archive. The import preserves its executable and IPS. The base C code remains available for work on Definitive itself.
- [Earlier port scripts](../tools/prewater_src/README.md) come from the matching NoSwim project source archives in the development workspace. Their relative paths are preserved, including the [texture](../tools/prewater_src/WeaponFix/README.md), [smithy](../tools/prewater_src/PreviewFix/README.md) and [Ivory](../tools/prewater_src/IvoryFix/README.md) updates. Some historical scripts assume specific inputs or run code at import time. They are separate from the PreWater release command.
- [Upstream architecture](../ARCHITECTURE.md) and [contributor instructions](../CONTRIBUTING.md) describe the full dump-based workflow. Use a separate checkout for a stock build because both workflows use the same package output folders.

## Editing and verification

The build command restores missing files. It refuses to overwrite modified files. Move a changed file aside before restoring it. Per-package commands use [tools/steps.py](../tools/steps.py) and log under `dump/build_logs/<package>/`. To restore a single package from a different location, set `PREWATER_ZIP` to the path of your local ZIP.

Use `python tools/release.py prewater package dump/release/edited --allow-edits` to package reviewed replacements at existing paths. The command lists changes and checks the exported bytes against the local files. New paths need an explicit catalog update. Unlisted files never enter the release. Always choose a fresh destination.

The GitHub workflow runs the upstream source checks and the PreWater catalog check. A console or emulator is still needed for playtesting. The release commands here only produce local files.
