# PreWater v4 · Ashen Lao-Shan Lung

## Identify the input

Use the private `MHGU Definitive Edition-MH3uV2.zip` containing **2,357,181,775 bytes**. Its root is `MHGU Definitive Edition-MH3uV2`. The [v3 archive](prewater-v3.md) has a root ending in ` - Copy`. The v4 SHA-256 is

```text
a3bf8e66b9fefa64fcfbf26c1df43d3c42a5d82621878a7a7bead0b1473e903c
```

Keep the private ZIP outside the checkout. The [importer](../tools/prewater.py) can also read a repacked archive with identical names, sizes and contents.

## Choose a source copy

- **Full source** — Extract `PreWater-v4-GitHub.zip` and work inside `PreWater-v4/`. Include the hidden `.github/` folder when copying files.
- **Update from v3** — Extract `PreWater-v4-GitHub-Update.zip` directly into a clean copy of the v3 source root, beside `README.md`. The update contains only added or changed source paths. No v3 files need deleting. Start with a source-only copy to avoid stale private outputs.
- **Git history** — Run `git clone PreWater-v4.bundle PreWater-v4` and enter the resulting directory. The bundle contains the local main branch and its ancestors. Replace the local bundle remote with your own repository when ready to publish.

All three contain the same tracked files. Keep the source checkout separate from the playable installation.

## Changes since Phase 2e

| Owner | Changes |
| --- | --- |
| [Ashen Lao-Shan Lung](../monsters/gu/ashen_lao_shan_lung/notes/README.md) | 24 new files including the actor, three weapon models and both ten-file Fortress bundles |
| Core | Updated module, IPS and two portrait sheets |
| [Tundra](../maps/3u/tundra/notes/README.md) | Updated `tundra.bin` |

All 5,489 earlier paths retain their owners. The [catalog](../tools/prewater.lock.json) now covers 5,513 files. The [v3 history](../tools/prewater_src/v3-prior.json) preserves the five earlier records and the new path list so earlier builds can reconstruct their own inputs in memory.

## Verification

Run these checks from the repository root. Python 3.11 or later suffices for the first two. Install Clang and LLD for the ARM build.

```sh
python tools/release.py prewater catalog
python tools/prewater_v4.py
python module/build.py prewater em --compile-only
```

After the [private import](../README.md#start-here), the following checks read the installed files and compare the linked sections with the verified executable.

```sh
python tools/release.py prewater check
python tools/prewater_v4.py --installed
python monsters/gu/ashen_lao_shan_lung/build.py check em
python module/build.py prewater em
```

For an independent comparison, run `python tools/prewater_v4.py --previous-core "/path/to/v3/exefs/subsdk1"`. The checker verifies the old digest and accounts for all 515 changed bytes after the executable header. The header contains updated integrity metadata. The [module builder](../tools/prewater_em.py) retains the supplied header and shared executable code. A complete build still requires the private input ZIP.

The static checks verify the module and installation data. In-game checks remain open for board visibility, unlock timing, normal Lao-Shan Lung hunts, Ashen records and weapon previews.
