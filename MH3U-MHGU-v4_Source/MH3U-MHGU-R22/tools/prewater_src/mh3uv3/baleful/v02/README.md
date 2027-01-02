# Baleful Gigginox v2

This update targets the private MHGU 1.4 Baleful G2 v1 build. It requires the
original v1 mod folder or v1 release ZIP. It has no dependency on a Wii U
archive at build time. The source kit contains no game archives.

## Build and verify

Use Python 3.11 or 3.12 with assertions enabled. In the unpacked source folder run

```sh
python -m pip install -r requirements.txt
python upgrade.py --v1 /path/to/Baleful-Gigginox-G2-v1-for-v20.zip
python verify.py /path/to/Baleful-Gigginox-G2-v1-for-v20.zip
```

The first argument to each script can also be the v1 folder containing romfs.
The builder checks all three input hashes before writing a ZIP in dist.
See Install.txt for installation. A mod that replaced either icon sheet after
v1 needs its other icon edits merged separately.

## Scope

- The two existing calm and rage albedos use mesh coverage for the head,
  belly and tail accents. Body, opacity and wounds are protected. Mesh pairs
  20/21, 3/4 and 12/13 retain the independent break handling from v1.
- The sac tile and 14 local electrical effects use yellow. The 24 particle
  references and shell manifest point to unique Baleful keys. Entry 399
  supplies both timed burst layers, 340 and 341. Particle alpha, neutral
  smoke, motion timing, collision and damage are unchanged.
- The attached Baleful portrait was traced from the inline image onto its
  42 by 42 pixel grid and checked against the MH3U portrait. The background
  is transparent. The existing icon selection uses atlas cell 36.
- verify.py checks the final ZIP and each affected particle record. The optional
  test_hunt.py uses the v1 source kit and its existing ARM test dependencies.
  Run it from that kit with a merged v1 and v2 Patch directory, with this
  source folder and the v1 source folder both on PYTHONPATH. See the v1
  kit for its prerequisite file layout. Simulations do not cover live Suyu
  lighting or particle compositing.

See LICENSE, ref/LICENSE and UPSTREAM-CREDITS.md for the upstream code.
