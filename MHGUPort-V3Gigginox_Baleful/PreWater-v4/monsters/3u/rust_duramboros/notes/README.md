# Rust Duramboros

The PreWater copy includes 36 files in this package. See `[prewater.rust_duramboros]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Older model paths remain in the archive to preserve the source file set. The `retired` list records them separately from the active models.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/rust_duramboros/build.py --list
python monsters/3u/rust_duramboros/build.py check
```

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Subspecies/make9.py](../../../../tools/prewater_src/Subspecies/make9.py)
- [SandyFix/toefit.py](../../../../tools/prewater_src/SandyFix/toefit.py)

## Phase 2 series

[Phase 2d rewards](../../../../tools/prewater_src/Phase2d/hunts.py) restrict Rust and Green materials while retaining Duram Sacrum and Narga Medulla for the respective hunts.
