# Baleful Gigginox

<img src="../../../../.github/icons/Baleful_Gigginox.png" width="144" alt="Baleful Gigginox">

**Static in the Tundra** · Hub G2 · Quest 11163

Baleful Gigginox lays charged sacs that release a delayed yellow electric blast. Both laying moves use electricity. Only [Gigginox](../../gigginox/notes/README.md) hatches [Giggi](../../giggi/notes/README.md). Baleful turns red in rage and keeps its green markings on intact parts.

| Resource | Assignment |
| --- | --- |
| Hunter’s Notes and record | 169 · `0x0D03` |
| Quest icon and atlas cell | 251 · 232 |
| Materials and armor | Items 3311–3315 · Gigginox Z |

[Hunt and rewards](../../../../tools/prewater_src/mh3uv3/baleful/v01/hunt.py) · [Effects and portrait](../../../../tools/prewater_src/mh3uv3/baleful/v02/README.md) · [Sweeps](../../../../tools/prewater_src/mh3uv3/baleful/v04/README.md) · [Quest selection](../../../../tools/prewater_src/mh3uv3/baleful/v05/README.md) · [Armor](../../../../tools/prewater_src/mh3uv3/baleful/v06/README.md)

## V3 actor module

[`em003_13.c`](../module/em003_13.c) · Electric sac timing and hitzone selection

Run `python monsters/3u/baleful_gigginox/build.py em` from the project root to compile and check this actor. See [all five module builds](../../../../notes/prewater-em.md#build-and-verify-mh3uv3) for the combined check.

## Source and verification

The actor uses `em003_13.arc`. See the [runtime source](../../../../tools/prewater_src/mh3uv3/baleful/v01/runtime_bale.py) and [V3 source stages](../../../../tools/prewater_src/mh3uv3/README.md). Run the following read-only checks from the folder containing `tools`. The second command needs the extracted V3 mod folder.

```sh
python monsters/3u/baleful_gigginox/build.py catalog
python monsters/3u/baleful_gigginox/build.py check "/path/to/MHGU Definitive Edition-MH3uV2.5"
```

[MH3U monsters](../../README.md) · [Tundra](../../../../maps/3u/tundra/notes/README.md) · [V3 installation](../../../../notes/mh3uv3.md)
