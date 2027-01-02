# Great Wroggi and Wroggi

The PreWater copy includes 34 files in this package. See `[prewater.great_wroggi]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

The large and small actors share the hunt and equipment workflow.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/great_wroggi/build.py --list
python monsters/3u/great_wroggi/build.py check
```

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Venom4/BUILD.md](../../../../tools/prewater_src/Venom4/BUILD.md)
- [Subspecies/code9.py](../../../../tools/prewater_src/Subspecies/code9.py)
- [PreviewFix/records.py](../../../../tools/prewater_src/PreviewFix/records.py)

## Phase 2 series

[Small Wroggi](../module/ems034_13.c) now routes through all 16 Coastal Volcano quests. The [quest builder](../../../../tools/prewater_src/Phase2/fix.py) updates the small-monster lists in seven languages.
