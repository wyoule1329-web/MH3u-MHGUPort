# Great Baggi and Baggi

The PreWater copy includes 34 files in this package. See `[prewater.great_baggi]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Generated data in `gen/great_baggi.bin`.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/great_baggi/build.py --list
python monsters/3u/great_baggi/build.py check
```

## Small Baggi on Tundra

[Great Baggi](../module/em085_02.c) has a registry entry and quest routing in the executable. [Small Baggi](../module/ems034_00.c) uses the existing small Jaggi actor `0x1022` with four resources in Tundra's `m38.arc`. The texture, material, model and carve records belong to the Tundra package. Keep them there so Jaggi on other maps and [Wroggi](../../great_wroggi/module/ems034_13.c) retain their own resources.

The small Baggi source reconstructs the stage and encounter configuration from PreWater v2. It uses the host's existing behavior. The original build has no separate small Baggi AI module.

With Clang and LLD available, use the first command to compile both C files. The second requires the full private import, including the other Tundra hunts.

```sh
python monsters/3u/great_baggi/build.py em
python monsters/3u/great_baggi/build.py baggi
```

The [builder](../../../../tools/prewater_baggi.py) checks all 64 Baggi rows and both copies of each quest objective. It writes the map, nine quest archives and nine loose quest records under `module/out/prewater-baggi/romfs/nativeNX/`. It verifies the unmodified output against the imported files. The normal package command still uses the originals.

| Quest | Baggi areas | Baggi subquest |
| --- | --- | --- |
| 11156 | 2, 3, 5, 6, 9 | Slay 3 |
| 11157 | 3, 6, 9 | — |
| 11158 | 2, 3, 7, 9 | Slay 3 |
| 11159 | 5, 9 | — |
| 11198 | 1, 3, 5, 6, 7, 9 | — |
| 11295 | 5, 9 | — |
| 11296 | 3, 5, 9 | — |
| 11297 | 5, 9 | Slay 3 |
| 11298 | 6, 9 | — |

To try a different group size or kill target, edit the `count` or existing nonzero `subquest` value in the C profile. Each area mask selects the host's existing rows, starting at bit zero. The builder checks the masks before editing and preserves coordinates, respawn rules and other monsters. Run `python module/build.py prewater em --baggi --allow-edits` to write a test copy under `module/out/prewater-baggi-edited/`. Move an earlier test output aside before trying different values.

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [MH3U-Port/README.md](../../../../tools/prewater_src/MH3U-Port/README.md)
- [Subspecies/code9.py](../../../../tools/prewater_src/Subspecies/code9.py)
- [SandyFix/core.py](../../../../tools/prewater_src/SandyFix/core.py)

## Phase 2 series

[Phase 2](../../../../tools/prewater_src/Phase2/portraits.py) restores the Great Baggi portrait in both atlases. Small Baggi retains its separate Tundra profile.
