# Sand Barioth

The PreWater copy includes 37 files in this package. See `[prewater.sand_barioth]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Older model paths remain in the archive to preserve the source file set. The `retired` list records them separately from the active models.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/sand_barioth/build.py --list
python monsters/3u/sand_barioth/build.py check
```

## V2 changes

The [icon builder](../../../../tools/prewater_src/Pulse/icons.py) updates both icon sheets. The [index portrait](../../../../.github/icons/Sand_Barioth.png) uses the V2 HD slot. [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Subspecies/make9.py](../../../../tools/prewater_src/Subspecies/make9.py)
- [SandyFix/arrange.py](../../../../tools/prewater_src/SandyFix/arrange.py)

## Phase 2 series

The [effect builder](../../../../tools/prewater_src/Phase2e/sand2e.py) replaces snow reactions on both tornado hits, filters the vortex layers and assigns dry effects to takeoff and landing. Phase 2c removes Cryo Sacs and 2d repairs the hind legs.
