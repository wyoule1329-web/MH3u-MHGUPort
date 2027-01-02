# Giggi

<img src="../../../../.github/icons/Giggi.png" width="144" alt="Giggi">

**Small monster** · Tundra · Carve reward **Monster Essence**

[Gigginox](../../gigginox/notes/README.md) can hatch Giggi during The Creeping Venom. Hatchlings stay active between moves. The Tundra also uses Giggi in the former Zamite locations.

| Quest | Giggi placements |
| --- | --- |
| 11162 · The Creeping Venom | 18 entries including hatch reserves |
| 11156 | Area 4 |
| 11157 | Areas 4 and 5 |
| 11158 | Areas 4 and 8 |
| 11198 | Areas 4 and 6 |
| 11297 and 11298 | Area 4 |

The six other quests share 23 spawn records. A record can represent a group. Giggi has its own documentation portrait from the MH3U monster sheet. The quest board uses the hunt target’s icon.

[Small monster model](../../../../tools/prewater_src/mh3uv3/gigginox/v04/gi4.py) · [Carves](../../../../tools/prewater_src/mh3uv3/gigginox/v14/README.md#carves) · [Hatch behavior](../../../../tools/prewater_src/mh3uv3/gigginox/v16/README.md) · [Spawn checks](../../../../tools/prewater_src/mh3uv3/hunts/v18/Verification.txt)

## V3 actor module

[`ems044_12.c`](../module/ems044_12.c) · Tundra placement, hatch reserves and AI activation

Run `python monsters/3u/giggi/build.py em` from the project root to compile and check this actor. See [all five module builds](../../../../notes/prewater-em.md#build-and-verify-mh3uv3) for the combined check.

## Source and verification

The actor uses `ems044_12.arc`. See the [runtime source](../../../../tools/prewater_src/mh3uv3/gigginox/v16/upgrade16.py) and [V3 source stages](../../../../tools/prewater_src/mh3uv3/README.md). Run the following read-only checks from the folder containing `tools`. The second command needs the extracted V3 mod folder.

```sh
python monsters/3u/giggi/build.py catalog
python monsters/3u/giggi/build.py check "/path/to/MHGU Definitive Edition-MH3uV2.5"
```

[MH3U monsters](../../README.md) · [Tundra](../../../../maps/3u/tundra/notes/README.md) · [V3 installation](../../../../notes/mh3uv3.md)
