# Green Nargacuga

The PreWater copy includes 40 files in this package. See `[prewater.green_nargacuga]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Older model paths remain in the archive to preserve the source file set. The `retired` list records them separately from the active models.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/green_nargacuga/build.py --list
python monsters/3u/green_nargacuga/build.py check
```

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Subspecies/README.md](../../../../tools/prewater_src/Subspecies/README.md)
- [Subspecies/build6.py](../../../../tools/prewater_src/Subspecies/build6.py)
- [PreviewFix/records.py](../../../../tools/prewater_src/PreviewFix/records.py)

## Phase 2 series

The [standing flick](../module/em037_12.c) uses the selected target for the fallback volley in quest 11294. The [projectile tests](../../../../tools/prewater_src/Phase2e/checkshots.py) cover normal and enraged fans, duplicate suppression and non-flick actions.
