# Lucent Nargacuga

The PreWater copy includes 22 files in this package. See `[prewater.lucent_nargacuga]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/lucent_nargacuga/build.py --list
python monsters/3u/lucent_nargacuga/build.py check
```

## V2 changes

Quest 11369, *The Invisible Predator*, is G4 with HR 13 required. See [quest rewards and carves](../../../../tools/prewater_src/Moon/overlay.py), [the combat module](../module/em037_02.c) and [quill profiles and aiming](../../../../tools/prewater_src/Frost/fans.py). [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [Lucent-v5/src/BUILD.md](../../../../tools/prewater_src/Lucent-v5/src/BUILD.md)
- [WeaponFix/README.md](../../../../tools/prewater_src/WeaponFix/README.md)
- [PreviewFix/preview_models.py](../../../../tools/prewater_src/PreviewFix/preview_models.py)
