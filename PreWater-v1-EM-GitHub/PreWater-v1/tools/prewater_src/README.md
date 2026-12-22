# MH3U → MHGU · NoSwim source

This archive contains the port's editable Python code, embedded ARM assembly, the C++ archive helper, data tables, historical build stages, tests and an offline runner. Use the numbered mod downloads to play. Keep this source folder separate from the game installation.

## Start here

From this directory with Python 3.12, check the original source snapshot before editing. Both commands below use the standard library only. The second takes your local copy of the linked ZIP.

```sh
python sourcekit.py check
python sourcekit.py release "/path/to/MHGU Definitive Edition-MH3u NoSwim.zip"
```

To edit the latest fixes, start in [SandyFix](SandyFix). For an earlier feature, use the corresponding row below. The versioned folders are snapshots. Some scripts reuse earlier modules by filename, so keep the layout intact.

| Feature | Where to start |
| --- | --- |
| Original project, Crown of Frost quest link | [MH3U-Port](MH3U-Port/README.md) |
| Lucent Nargacuga and Tower 3 | [Lucent V4](Lucent-v4/src/BUILD.md) and [V5](Lucent-v5/src/BUILD.md) |
| Sandy Plains terrain, object placement, gathering, monster routes | [Sandy Plains V8](Sandy-Plains-v8/src/BUILD.md), especially `fields.py`, `tour.py` and `huntroutes.py` |
| Coastal Volcano, lava, quests and breakable terrain | [Coastal Volcano V7](Coastal-Volcano-v7/src/BUILD.md) |
| Wroggi, Great Wroggi, Purple Ludroth, armor and Hunter's Notes | [Venom V4](Venom4/BUILD.md) and `Venom4/src` |
| Fainting, carts and camp returns | [CartReturn](CartReturn/README.md) |
| Steel Uragaan and Green Nargacuga | [Subspecies](Subspecies/README.md), especially `actors6.py`, `hunts6.py`, `fix7.py` and `runtime8.py` |
| Rust Duramboros, Sand Barioth and Great Baggi separation | `Subspecies/actors9.py`, `rig9.py`, `hunts9.py`, `armor9.py`, `forge9.py` and `code9.py` |
| Quest order, Baggi smithy filter, G2 tour and Wroggi spawns | [arrange.py](SandyFix/arrange.py) and [core.py](SandyFix/core.py) |
| Delex and Rust foot placement | [swim.py](SandyFix/swim.py) and [sole.py](SandyFix/sole.py) |
| V2 tests and packaging | `SandyFix/tests.py`, `verifyfix.py`, `regression.py` and `release.py` |

## Rebuild the last three update ZIPs

[INPUTS.md](INPUTS.md) lists the **20 prior mod ZIPs and 11 extracted game archives** used by this build. Supply those locally. The finished NoSwim ZIP alone cannot replace the earlier inputs. The reference environment used Linux and CPython 3.12.14. Run these commands from the folder containing this README.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sourcekit.py inputs
python sourcekit.py replay
python sourcekit.py build output-v2
```

- `inputs` checks paths, sizes and SHA-256 digests. It does not download anything.
- `replay` builds and tests the update in memory and checks all three original ZIP digests. ZIP compression can differ between zlib versions.
- `build` runs the same tests and writes to a new directory. It reports different digests after source edits. The runner leaves the installed mod alone. Keep assertions enabled. If you change the intended behavior, update its tests too.
- The archives use the original top-level folder name `MHGU Definitive Edition-MH3uPort`. The uploaded folder is named `MHGU Definitive Edition-MH3u NoSwim`. When applying a locally built patch to NoSwim, merge the contents of the inner mod folder into your backup copy of NoSwim. Avoid installing two active copies.

The runner targets the final update. Earlier releases have individual build instructions and different inputs. Several experimental scripts in `scratch` run on import, fetch files or write intermediate results. Inspect those before running them. The offline runner puts `offline/group.py` and `offline/eq.py` first on the import path to use the supplied quest ordering and local extracts. The original import code remains in place. The numeric order cache is serialized as JSON, with the original Python table's insertion order.

## Coverage and provenance

[RELEASE.md](RELEASE.md) describes the NoSwim comparison, including four earlier quest records. [THIRD_PARTY.md](THIRD_PARTY.md) lists external tools and credits. The stock game, the compiled mod, pre-existing Definitive binaries, game models, textures and private download configuration are external to this source archive. Some original features, including earlier Tundra work, were already present in the supplied starting project. This package contains the port changes and the development files available here.

The original development session kept two scratch files with names that are inconvenient for a source handoff. The incomplete indented fragment `scratch/cv3/finish.py` is preserved as `finish.py.fragment`. The standalone `scratch/cv/aux.py` is called `auxiliary.py` for Windows compatibility. The original source text is unchanged.

## Version control

[Add this source to GitHub](GITHUB.md) with GitHub Desktop or Git. The included `.gitignore` filters common game assets, archives, local credentials and outputs.
