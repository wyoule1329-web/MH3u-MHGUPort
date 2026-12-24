# Coastal Volcano

The PreWater copy includes 245 files in this package. See `[prewater.coastal_volcano]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

This package also owns the local Uroktor resources.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python maps/3u/coastal_volcano/build.py --list
python maps/3u/coastal_volcano/build.py check
```

## V2 changes

See [the transition builder](../../../../tools/prewater_src/Passage/build_update.py) and [Area 5 rock collision](../../../../tools/prewater_src/Pulse/maps.py). The V2 map includes both changes. [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Coastal-Volcano-v7/src/BUILD.md](../../../../tools/prewater_src/Coastal-Volcano-v7/src/BUILD.md)
- [Venom4/src/coast.py](../../../../tools/prewater_src/Venom4/src/coast.py)
- [CartReturn/layout.py](../../../../tools/prewater_src/CartReturn/layout.py)

## Phase 2 series

The [Phase 2 builder](../../../../tools/prewater_src/Phase2/fix.py) removes the fixed camp camera and applies the Wroggi changes across all 16 quests.
