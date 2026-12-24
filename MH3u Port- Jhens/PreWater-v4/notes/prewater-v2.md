# Historical PreWater v2

Use [the v4 guide](prewater-v4.md) for the current import. The earlier archive used the same ZIP name and a root ending in `NoSwim`. Its SHA-256 was `6cccf6296fadc0618ca0a41e2bf3a0331e5bb5fc348d1128ec74586be501bd38`. The V2 checker reconstructs that catalog in memory from the [historical entries](../tools/prewater_src/v2-prior.json).

## Where to edit

| Order | Update | Main sources | Files touched |
| --- | --- | --- | ---: |
| 1 | Passage | [Monster movement and Sandy Plains mud](../tools/prewater_src/Passage/build_update.py), [route coordinates](../tools/prewater_src/Passage/routes.json), [hunt list](../tools/prewater_src/Passage/Hunts.csv) | 4 |
| 2 | Lucent | [HR 13, rewards, carves and Tower 3](../tools/prewater_src/Moon/overlay.py), [sharp tail and poison](../tools/prewater_src/Moon/plugin.py) | 7 |
| 3 | Pillars and Quills | [Pillars and breakable rocks](../tools/prewater_src/Pulse/maps.py), [quill requests](../tools/prewater_src/Pulse/volley.py), [beam motion](../tools/prewater_src/Pulse/glacier.py), [Sand Barioth icon](../tools/prewater_src/Pulse/icons.py) | 6 |
| 4 | Frost and Quills | [Lucent profiles and aim](../tools/prewater_src/Frost/fans.py), [Glacial beam](../tools/prewater_src/Frost/beam.py), [Steel rock effects](../tools/prewater_src/Frost/rock.py) | 4 |

Some paths change more than once. For example, every update includes the executable. The [Lucent C module](../monsters/3u/lucent_nargacuga/module/em037_02.c) combines the final combat hooks. The [actor index](prewater-em.md) lists all 14 C files, including small Baggi.

## Verify source without game files

Run these checks from the repository root. The first two need Python 3.11 or newer. The last command also needs Clang and LLD.

```sh
python tools/release.py prewater catalog
python tools/prewater_v2.py
python module/build.py prewater em --compile-only
```

The middle command follows each update's before and after hashes through to the [V2 catalog entries](../tools/prewater_src/v2-prior.json). The last one checks 62 linked sections. After importing the V2 ZIP, remove `--compile-only` to check those sections against the complete local executable.

## Recreate the four updates from earlier inputs

Skip this section when you have the finished V2 ZIP. This optional workflow rebuilds the changed files for development. It requires a separate v1 private archive, the English MHGU resident archive and the Wii U Steel Uragaan and Glacial Agnaktor archives. Use a Python 3.12 virtual environment. Supply the four paths in the order below and choose a new output directory.

```sh
python -m pip install -r tools/prewater_src/Frost/requirements.txt
python tools/prewater_v2.py rebuild "/path/to/PreWater-v1-EM-Private.zip" "/path/to/resident_eng.arc" "/path/to/em055.arc" "/path/to/em057.arc" dump/v2-audit
```

[The historical loader](../tools/prewater_src/prewater_v1.py) restores the 14 earlier catalog entries in memory. The current on-disk lock stays intact. The builder runs Passage, Moon, Pulse and Frost in order. Each step reads the preceding updates and writes into its own folder. It verifies the contents of each update ZIP against that step's manifest. To recheck those outputs later, run `python tools/prewater_v2.py verify dump/v2-audit`.

The individual scripts and their original release instructions describe their own point in the sequence. The [older NoSwim documentation](../tools/prewater_src/README.md) covers an earlier snapshot. Keep all input archives and generated files local. The historical rebuild covers the changed paths only. Reconstructing the rest of the installation requires the private assets and shared executable.

## Verification scope

The build compares file contents independently of ZIP compression and timestamps. The combat tests use simulated game services. Rendering, collision and status effects still need an in-game check after any new edits. The [Frost checklist](../tools/prewater_src/Frost/README.md#what-to-check-in-play) covers the three most recent monster changes.
