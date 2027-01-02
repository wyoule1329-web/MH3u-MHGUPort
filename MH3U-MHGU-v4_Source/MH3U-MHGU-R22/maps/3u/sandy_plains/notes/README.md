# Sandy Plains

## R22 changes

[A Voice in the Sand](../../../../monsters/3u/qurupeco/notes/README.md) and *Noisy Neighbor* use V3's redirect from quest map 5 to stage 40. The build updates the shared travel archive and all 12 daytime rooms, including camp.

| Change | Location | Source |
| --- | --- | --- |
| Habitat | Qurupeco starts in Area 6. Rathian roams from Area 3. | [Routes](../tools/monster_routes.py) · [Calls and patrols](../../../../peco/habitat_r8.py) |
| Ledge | Climb the wall in Area 7 to enter Area 11. The lower path stays in Area 7. | [Collision and climb strips](../tools/climb_and_exits.py) |
| 39 exits | Area 4 connects both ways with 1, 3, 5, 6 and 8. | [Trigger adjustments](../../../../peco/revision10.py) · [Travel tests](../../../../peco/test_r10.py) |
| 59 material animations | Two birds over Area 1, dust, clouds, mist, wind, heat shimmer in 8–10 and falling sand in 11 | [Scenery](../tools/scenery.py) · [Room checks](../../../../peco/test_r16.py) |

Run `python maps/3u/sandy_plains/build.py r22 check` for the R22 inventory. See [R16](../../../../peco/R16.md) for the optional shimmer settings and [R22](../../../../notes/r22.md) for the full build.

## Original V3 package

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
