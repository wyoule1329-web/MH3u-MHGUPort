# Save selection gear v9

**Source checkout** — Build `preview.bin` with `sh compile.sh` before running the Python builder. The compiled file stays local.

This patch applies to the exact PreWater MHGU 1.4 runtime shipped with the Gigginox/Baleful v5 quest fix. The v6, v7 and v8 updates contain RomFS data only. The source kit includes the C source for the ARM preview code, a deterministic patch builder and offline tests. Supply your own prior mod. No game executable or player save is included.

## Build

Use Python 3.10 or newer with assertions enabled. The input can be the merged v8 mod directory, its subsdk1 file or the earlier Gigginox-and-Baleful-v4-to-v5.zip. The builder checks the exact SHA-256 before writing a separate ZIP to dist. It never edits the input.

```sh
python build9.py "/path/to/merged-v8"
python -m pip install "unicorn>=2.0,<3"
python verify9.py "/path/to/merged-v8"
```

To reproduce preview.bin from source run `sh compile.sh` in this directory using Debian clang-19, ld.lld-19 (19.1.7) and readelf. The builder pins the resulting digest and the four entry addresses. A different toolchain can move functions. Verify the map and update the builder when changing the compiled source.

## What changed

The PreWater save splitter keeps a compatible equipment snapshot in each slot and records the originals separately. The menu consumes that snapshot before the normal merge. See the PreWater project files module/savefile.c, module/modsave.c and notes/equip-box.md.

The patch calls the installed runtime's read handler first. It then looks for matching, validated equipment records in the existing cache for each used slot. Only the visual hunter copies at 0x110 + 44 times the piece index and the corresponding class byte at 0x240 are eligible. A 36-byte copy keeps the stored appearance and dye fields. Only added IDs in the v8 armor and weapon ranges qualify. The selected equipment-pair file can supply a weapon stored beyond entry 1999. A matching character link, sequence and replacement bytes are required for the pair. Older main generations are valid when unchanged gear skipped a side-file rewrite. A newer generation, damaged cache, mismatched link or different current entry is skipped.

A dedicated page of zero-filled module memory keeps the original and displayed versions separately for each character. The normal pack and parse callbacks receive their original header fields. The write callback first puts back all matching untouched preview fields, including unselected slots. No external file operations, save format changes, new data files or new IPS hooks are introduced. Normal loading, migration, saving and backup operations stay with the existing handlers. The v8 module's read-only data, initialized writable data and existing state addresses stay in place.

## Test scope

verify9.py executes the released ARM routines with synthetic memory and an in-memory filesystem. It stubs the platform I/O, logging clock, heap and live equipment and item box access. The mod's splitter, record parsers, cache and merge code run in the emulator. The test compares v8 and v9 memory and simulated disk results. It does not render a hunter or run Suyu. Only matching saved records can be shown. Prowler previews and other mod versions are outside scope.

The test fixtures use the supplied project's modsave.py. The filesystem shim is adapted from its tools/test_savefile.py. See LICENSE and UPSTREAM-CREDITS.md.
