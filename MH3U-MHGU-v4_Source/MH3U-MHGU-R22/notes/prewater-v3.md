# Historical PreWater v3 · Phase 2e

Use [the v4 guide](prewater-v4.md) for the current import.

## Identify the input

The Phase 2e ZIP and its predecessor have the same download name. Use the folder inside the ZIP to choose the right source tree.

| Source snapshot | Folder in the private ZIP | Latest update |
| --- | --- | --- |
| PreWater v3 | `MHGU Definitive Edition-MH3uV2 - Copy` | Phase 2e |
| [PreWater v2](prewater-v2.md) | `MHGU Definitive Edition-MH3u NoSwim` | Frost and Quills |

The Phase 2e ZIP contains 2,340,251,781 bytes. Its SHA-256 is `f2aea52d1ab93aaf536636d2bccc574502944120cfb5c0c375e461170c2e429b`. Keep the ZIP outside your checkout. Use the v3 source checkout for a direct import of that ZIP. The importer accepts a repacked ZIP if the folder layout, file lengths and individual checksums match.

## What changed

All 5,489 installation paths keep their package assignments. After comparing relative paths under the two folder names, 134 files changed. Coastal Volcano owns 105, Sandy Plains 11, Steel Uragaan nine, the core three, Green Nargacuga and Rust Duramboros two each, and Tower 3 and Sand Barioth one each. All 47 quest bundle IDs remain in place.

| Stage | Files written | Source and scope |
| --- | ---: | --- |
| [Phase 2](../tools/prewater_src/Phase2/README.md) | 117 | [Camp cameras and small Wroggi](../tools/prewater_src/Phase2/fix.py) across 16 Coastal Volcano quests, [Great Baggi portraits](../tools/prewater_src/Phase2/portraits.py) and result icons |
| [2b](../tools/prewater_src/Phase2b/README.md) | 3 | [Monster Log and Green's initial release logic](../tools/prewater_src/Phase2b/module2b.py), [damage texture](../tools/prewater_src/Phase2b/green.py) and [Tower 3 camp](../tools/prewater_src/Phase2b/camp.py) |
| [2c](../tools/prewater_src/Phase2c/README.md) | 14 | [Area 7 water and Area 9 routes](../tools/prewater_src/Phase2c/plains.py), [Steel carves](../tools/prewater_src/Phase2c/package2c.py), [Sand rewards](../tools/prewater_src/Phase2c/combat.py) and the first sky pass |
| [2d](../tools/prewater_src/Phase2d/README.md) | 16 | [Sandy Plains light and breakables](../tools/prewater_src/Phase2d/plains4.py), [hind legs and effects](../tools/prewater_src/Phase2d/barioth.py), [Green quills and Rust and Green rewards](../tools/prewater_src/Phase2d/hunts.py) |
| [2e](../tools/prewater_src/Phase2e/README.md) | 2 | [Standing flick and target selection](../tools/prewater_src/Phase2e/green2e.py), [tornado hit reactions, takeoff and landing particles](../tools/prewater_src/Phase2e/sand2e.py) |

Some stages write the same path. The [sequence checker](../tools/prewater_v3.py) follows all 152 writes in order. It reconstructs the old catalog from [134 historical records](../tools/prewater_src/v2-prior.json) without modifying the [current catalog](../tools/prewater.lock.json).

## Check the source without game files

Run these commands from the repository root. The last command requires Clang, LLD and the module dependencies. It verifies the linked ARM sections for the checked-out version. The v3 checkout has 72 sections and v4 has 97. See [the EM index](prewater-em.md) for small Baggi and the other actor modules.

```sh
python tools/prewater_v2.py
python tools/prewater_v3.py
python module/build.py prewater em --compile-only
```

## Optional historical rebuild

Skip this section for a normal import. To regenerate the five updates, supply the older Frost-era V2 installation ZIP, the GU nativeNX directory and the MH3U directory containing arc/. Use Python 3.12 with assertions enabled and a fresh folder under dump/.

```sh
python -m pip install -r tools/prewater_src/Phase2e/requirements.txt
python tools/prewater_v3.py rebuild "/path/to/Frost-era-V2.zip" "/path/to/gu/nativeNX" "/path/to/mh3u" dump/phase-audit
python tools/prewater_v3.py verify dump/phase-audit
```

Each builder reads the most recent verified version of each file. Historical patch ZIPs preserve their original NoSwim folder. To export the current installation with the uploaded folder name, use the [normal packaging command](../README.md#package-the-mod). Keep private builds and reference assets out of Git.

The supplied executable contains shared code beyond the linked actor sections. The build preserves those bytes from the input. Offline checks cover archive contents, section identity and simulated game services. Rendering and live combat still require in-game testing after edits.
