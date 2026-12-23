# Sandy Plains

The PreWater copy includes 268 files in this package. See `[prewater.sandy_plains]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Folder 41 holds two more area files used by the Sandy Plains build. Folder 40 holds the main stage.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python maps/3u/sandy_plains/build.py --list
python maps/3u/sandy_plains/build.py check
```

## V2 changes

The [map builder](../../../../tools/prewater_src/Passage/build_update.py) handles the Area 3 mud and approach points. [Route coordinates](../../../../tools/prewater_src/Passage/routes.json) use internal area numbers. The displayed Areas 10 and 11 are internal 8 and 10. [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Sandy-Plains-v8/src/BUILD.md](../../../../tools/prewater_src/Sandy-Plains-v8/src/BUILD.md)
- [SandyFix/swim.py](../../../../tools/prewater_src/SandyFix/swim.py)
- [SandyFix/arrange.py](../../../../tools/prewater_src/SandyFix/arrange.py)

## Phase 2 series

[Phase 2c](../../../../tools/prewater_src/Phase2c/plains.py) updates Area 7 water and Area 9 movement. [Phase 2d](../../../../tools/prewater_src/Phase2d/plains4.py) updates outdoor lighting and gives three Area 4 props removable collision.
