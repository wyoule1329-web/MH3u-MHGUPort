# Hunts v18

Incremental mod for MHGU 1.4 over the full merged Tundra v17 release.
Keep this kit outside the game directory. See Install.txt for installation
of the ready-to-use ZIP and Verification.txt for coverage and limitations.

## Build and test

Use Python 3.10 or later with assertions enabled and an empty output directory.
The merge path must have exefs and romfs directly under it. The builder
checks the digest of each input before writing a new archive.

```sh
python -m pip install keystone-engine==0.9.2 unicorn==2.1.4
python patch18.py /path/to/v17 out
python check18.py /path/to/v17 out/Hunts-v17-to-v18.zip
```

The optional board test also takes the original GU directory that contains
questData_*.ext and the existing project's quest_group.dat.

```sh
python board_check.py /path/to/base/questData /path/to/v17 /path/to/quest_group.dat out/Hunts-v17-to-v18.zip
```

For the smaller distribution archive, use the optional compression step.
Both ZIPs extract to identical files.

```sh
python -m pip install zopfli==0.2.3.post1
python compact.py out/Hunts-v17-to-v18.zip distribution.zip
```

## Implementation

* White Squall keeps ID 11299. Change the two copies of header byte 18
  and the runtime board anchor at 0x183cc8. The rank display and sort
  order are tested together.
* Preserve the host small-monster registry and resolve resource 0x102c to
  the existing ems044_12 in the eleven specified hunts. The size path for
  ambient Giggi reuses the live-actor scale writer. Only 11162 enters
  the bounded reserve logic.
* For Green, curMotion and the layer-zero frame identify the two flicks.
  The short release window tolerates skipped frames and retries missing
  rays only. A successful post sets one bit. Each clip fixes its spread
  when it releases. The ordinary family-00 profiles supply the origin,
  angles and speeds. The synchronous owner allows only its timed fan through
  the Green primary request hook. Unscheduled requests use the engine's
  out-of-range row return after sentinel processing. Family 01 and the
  other quests keep their prior paths. Native game calls are simulated in
  the tests, including the documented 412-row boundary.
* Module addresses in patch18.py are relative to the uncompressed NSO text
  segment. The patch assumes the precise v17 inputs and project layout.

This kit contains the v18 modifications under GPL-3.0-or-later. See LICENSE
and UPSTREAM-CREDITS.md for the underlying mod. Supply your own previous
mod and game files. The license does not cover game data.
