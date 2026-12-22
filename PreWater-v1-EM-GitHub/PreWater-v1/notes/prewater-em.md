# PreWater v1 monster modules

The C filename matches the actor's archive stem. Each package declares the same stem in `package.toml` under `code`. Great Wroggi also declares `companion_code` for the small Wroggi. The catalog checks these filenames against the existing `actors` assignments in [allocations.toml](../allocations.toml).

| Actor | Source | What the source controls |
| --- | --- | --- |
| Glacial Agnaktor | [em049_01.c](../monsters/3u/glacial_agnaktor/module/em049_01.c) | Registry entry |
| Great Baggi | [em085_02.c](../monsters/3u/great_baggi/module/em085_02.c) | Registry entry and quest routing |
| Great Wroggi | [em085_13.c](../monsters/3u/great_wroggi/module/em085_13.c) | Quest routing and hunt records |
| Wroggi | [ems034_13.c](../monsters/3u/great_wroggi/module/ems034_13.c) | Small monster routing and hunt records |
| Green Nargacuga | [em037_12.c](../monsters/3u/green_nargacuga/module/em037_12.c) | Routing, hunt records and projectile references |
| Ivory Lagiacrus | [em046_01.c](../monsters/3u/ivory_lagiacrus/module/em046_01.c) | Registry entry |
| Jade Barroth | [em044_01.c](../monsters/3u/jade_barroth/module/em044_01.c) | Registry entry |
| Lucent Nargacuga | [em037_02.c](../monsters/3u/lucent_nargacuga/module/em037_02.c) | Quest routing and hunt records |
| Purple Ludroth | [em047_13.c](../monsters/3u/purple_ludroth/module/em047_13.c) | Quest routing and hunt records |
| Rust Duramboros | [em055_12.c](../monsters/3u/rust_duramboros/module/em055_12.c) | Routing, hunt records and projectile references |
| Sand Barioth | [em042_12.c](../monsters/3u/sand_barioth/module/em042_12.c) | Routing, hunt records and projectile references |
| Steel Uragaan | [em045_12.c](../monsters/3u/steel_uragaan/module/em045_12.c) | Routing, hunt records and projectile references |
| Uroktor | [ems040_13.c](../maps/3u/coastal_volcano/module/ems040_13.c) | Coastal Volcano archive selection |

## Building and verifying

Run these commands at the project root with Python 3.11 or newer. Put `clang` and `ld.lld` on your PATH. The reference check was tested on Linux using LLVM 19.

```sh
python tools/release.py prewater catalog
python monsters/3u/great_wroggi/build.py em
python maps/3u/coastal_volcano/build.py em
python module/build.py prewater em --compile-only
```

A package's `em` step compiles its sources in a temporary directory. The final command links all the packages together. It checks section placement, size and a SHA-256 fingerprint of the linked sections without using any game files.

After the [private import](../README.md#start-here), run the following to compare directly with the shipped executable.

```sh
python tools/release.py prewater check
python module/build.py prewater em
```

The builder verifies `module/out/prewater/exefs/subsdk1`, keeps its four relocated name pointers and compares all 36 sections. It writes the result to `module/out/prewater-em/subsdk1`. An unmodified build must reproduce the entire file byte for byte.

## Changing one actor

Use the table above to find the source. Keep Great Baggi and Great Wroggi separate. The quest selects which actor to load. Lucent uses a different ID in Hunter's Notes from the one in its archive filename.

Run the package's `em` step first. For an intentional change, review the differences reported by the normal build, then choose a fresh output path.

```sh
python module/build.py prewater em --allow-edits --output module/out/test-01/subsdk1
```

The builder rejects overlapping sections, size changes, unexpected input versions and attempts to overwrite a different file. The separate result stays outside the standard release ZIP. Test it in a separate local mod copy. Keep all game data and build outputs out of Git.

## Scope

These sources reconstruct the actor records and routing instructions used by PreWater v1 on Definitive 6.0.1. The [builder](../tools/prewater_em.py) uses [shared record definitions](../module/prewater_em.h), generated IDs and fixed ARMv7 section addresses. Earlier port scripts are preserved in [tools/prewater_src](../tools/prewater_src/README.md).

The installation did not contain all the original C sources. Shared runtime code and other executable sections still come from the verified PreWater v1 binary. The package folders hold their own local models, textures and data after import. The GitHub copy contains source and metadata only.
