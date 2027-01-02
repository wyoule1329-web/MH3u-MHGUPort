# Tundra

## V3 monsters

| [<img src="../../../../.github/icons/Gigginox.png" width="80" alt="Gigginox">](../../../../monsters/3u/gigginox/notes/README.md) | [<img src="../../../../.github/icons/Giggi.png" width="80" alt="Giggi">](../../../../monsters/3u/giggi/notes/README.md) | [<img src="../../../../.github/icons/Baleful_Gigginox.png" width="80" alt="Baleful Gigginox">](../../../../monsters/3u/baleful_gigginox/notes/README.md) |
| :---: | :---: | :---: |
| [Gigginox](../../../../monsters/3u/gigginox/notes/README.md) | [Giggi](../../../../monsters/3u/giggi/notes/README.md) | [Baleful Gigginox](../../../../monsters/3u/baleful_gigginox/notes/README.md) |

[Quest list](../../../../notes/mh3uv3.md#quest-board) · [Giggi placements](../../../../tools/prewater_src/mh3uv3/hunts/v18/Verification.txt)

## PreWater base

The PreWater copy includes 150 files in this package. See `[prewater.tundra]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Generated data in `gen/tundra.bin`.
The existing runtime also reads shared equipment and motion data from `tundra.bin`. Keep those sections together.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python maps/3u/tundra/build.py --list
python maps/3u/tundra/build.py check
```

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [MH3U-Port/README.md](../../../../tools/prewater_src/MH3U-Port/README.md)
- [CartReturn/layout.py](../../../../tools/prewater_src/CartReturn/layout.py)
- [SandyFix/core.py](../../../../tools/prewater_src/SandyFix/core.py)
