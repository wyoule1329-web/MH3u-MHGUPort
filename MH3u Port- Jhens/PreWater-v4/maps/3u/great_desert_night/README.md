# Great Desert Night

**Festival on the Sea of Sand** · G4 · Quest **11161** · 35 minutes

[Hallowed Jhen Mohran](../../../monsters/3u/hallowed_jhen_mohran/notes/README.md) uses the night sky, lighting and sand effects in both phases. The ship and showdown retain the Great Desert minimaps. [Jhen Mohran](../../../monsters/3u/jhen_mohran/notes/README.md) and Dah’ren keep the daytime map.

| Night sky | Area 1 · Sandship | Area 2 · Showdown |
| :---: | :---: | :---: |
| <img src="../../../.github/icons/Great_Desert_Night.png" width="176" alt="Moon over the Great Desert"> | <img src="notes/ship.png" width="176" alt="Sandship map"> | <img src="notes/showdown.png" width="176" alt="Showdown map"> |

## Build and restore

The [stage builder](tools/build_great_desert_night.py) runs as part of the [Jhen build](../../../notes/prewater-jhen.md). The source archive contains the builder, [package definition](package.toml) and previews. Building or importing the cumulative V6 update creates the following four files locally.

```text
maps/3u/great_desert_night/romfs/nativeNX/arc/stage/m43d/
├── a00.arc
├── a01.arc
├── a02.arc
└── m43d.arc
```

To restore the local map folder from an existing V6 build, run these commands from the project root. The export checks file hashes and preserves local edits.

```sh
python maps/3u/great_desert_night/build.py export-map
python maps/3u/great_desert_night/build.py check
```

The game update reads the verified files under `dump/prewater/jhen-v6/Patch/`. Its quest selector redirects the stage from `m33d` to `m43d` for **11161** only. Keep both stage folders when installing.

[Effects and testing](notes/README.md) · [All MH3U maps](../README.md) · [Install in Suyu](../../../tools/prewater_src/jhen_g4/INSTALL.md)
