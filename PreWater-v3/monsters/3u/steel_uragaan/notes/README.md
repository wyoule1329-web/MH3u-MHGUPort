# Steel Uragaan

The PreWater copy includes 38 files in this package. See `[prewater.steel_uragaan]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Older model paths remain in the archive to preserve the source file set. The `retired` list records them separately from the active models.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/steel_uragaan/build.py --list
python monsters/3u/steel_uragaan/build.py check
```

## V2 changes

See [the rock effect builder](../../../../tools/prewater_src/Frost/rock.py) and [projectile checks](../../../../tools/prewater_src/Frost/test.py). The 97 damaging projectile slots use Stench. Two slots deal no damage. [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Subspecies/README.md](../../../../tools/prewater_src/Subspecies/README.md)
- [Subspecies/build6.py](../../../../tools/prewater_src/Subspecies/build6.py)
- [WeaponFix/README.md](../../../../tools/prewater_src/WeaponFix/README.md)

## Phase 2 series

[Phase 2c](../../../../tools/prewater_src/Phase2c/package2c.py) sets the body carve count to three and retains the separate tail carve. The Coastal Volcano hunt includes small Wroggi.
