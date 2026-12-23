# Tower 3

The PreWater copy includes 25 files in this package. See `[prewater.tower_3]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python maps/3u/tower_3/build.py --list
python maps/3u/tower_3/build.py check
```

## V2 changes

The Tower 3 label is stored in the shared Tundra table. See [the Lucent update](../../../../tools/prewater_src/Moon/README.md) and [the pillar collision builder](../../../../tools/prewater_src/Pulse/maps.py). [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Lucent-v5/src/BUILD.md](../../../../tools/prewater_src/Lucent-v5/src/BUILD.md)
- [CartReturn/layout.py](../../../../tools/prewater_src/CartReturn/layout.py)

## Phase 2 series

The [camp builder](../../../../tools/prewater_src/Phase2b/camp.py) moves the departure trigger and adjusts the cart path to clear the wall and supply boxes.
