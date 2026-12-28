# Gigginox

<img src="../../../../.github/icons/Gigginox.png" width="144" alt="Gigginox">

**The Creeping Venom** · Hub G2 · Quest 11162

Gigginox lays two kinds of sacs. Pink sacs hatch [Giggi](../../giggi/notes/README.md) that keep moving and fighting after the laying animation. Purple sacs burst after a delay and inflict venom. When Gigginox roars and darkens, the head and neck harden and the tail softens. The hitzones return to normal when rage ends.

| Resource | Assignment |
| --- | --- |
| Hunter’s Notes and record | 168 · `0x0C03` |
| Quest icon and atlas cell | 250 · 237 |
| Materials and armor | Items 3304–3310 · Gigginox X |

[Hunt and rewards](../../../../tools/prewater_src/mh3uv3/gigginox/v02/hunt.py) · [Hatching](../../../../tools/prewater_src/mh3uv3/gigginox/v16/README.md) · [Sweeps](../../../../tools/prewater_src/mh3uv3/baleful/v04/README.md) · [Armor](../../../../tools/prewater_src/mh3uv3/gigginox/v20/README.md)

The [quest selection update](../../../../tools/prewater_src/mh3uv3/baleful/v05/README.md) keeps this hunt separate from [Baleful Gigginox](../../baleful_gigginox/notes/README.md).

## V3 actor module

[`em003_12.c`](../module/em003_12.c) · Quest selection and the normal and enraged skin switch

Run `python monsters/3u/gigginox/build.py em` from the project root to compile and check this actor. See [all five module builds](../../../../notes/prewater-em.md#build-and-verify-mh3uv3) for the combined check.

## Source and verification

The actor uses `em003_12.arc`. See the [runtime source](../../../../tools/prewater_src/mh3uv3/gigginox/v02/hooks.py) and [V3 source stages](../../../../tools/prewater_src/mh3uv3/README.md). Run the following read-only checks from the folder containing `tools`. The second command needs the extracted V3 mod folder.

```sh
python monsters/3u/gigginox/build.py catalog
python monsters/3u/gigginox/build.py check "/path/to/MHGU Definitive Edition-MH3uV2.5"
```

[MH3U monsters](../../README.md) · [Tundra](../../../../maps/3u/tundra/notes/README.md) · [V3 installation](../../../../notes/mh3uv3.md)
