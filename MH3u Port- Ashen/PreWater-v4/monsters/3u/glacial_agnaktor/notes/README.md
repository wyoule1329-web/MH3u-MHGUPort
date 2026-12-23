# Glacial Agnaktor

The PreWater copy includes 60 files in this package. See `[prewater.glacial_agnaktor]` in [allocations.toml](../../../../allocations.toml) for the resource and quest IDs.

Generated data in `gen/glacial_agnaktor.bin`.

Run from the repository root after the [initial import](../../../../README.md).

```sh
python monsters/3u/glacial_agnaktor/build.py --list
python monsters/3u/glacial_agnaktor/build.py check
```

## V2 changes

See [beam motion tracks](../../../../tools/prewater_src/Pulse/glacier.py) and [beam meshes, textures and emitters](../../../../tools/prewater_src/Frost/beam.py). The normal import includes both revisions of the work in the final enemy archive. [Rebuild guide](../../../../notes/prewater-v2.md)

## Earlier project sources

These files document the development process. Some steps need older builds or local dumps. The current import uses the finished files in the PreWater archive.

- [MH3U-Port/README.md](../../../../tools/prewater_src/MH3U-Port/README.md)
