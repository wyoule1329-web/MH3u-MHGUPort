# Gigginox G2 v12

This source kit builds the incremental skin update for The Creeping Venom on the existing MHGU 1.4 mod. See Install.txt for installation and rollback. The kit contains the scripts and tests. It requires the project's v11 inputs.

## Build

Run Python 3.12 with assertions enabled from this directory. The packaged release used Python 3.12.14 and zlib 1.3.2. Supply a v11 directory containing exefs and romfs and choose a fresh output directory.

```sh
python -m pip install -r requirements.txt
python build12.py --v11 /path/to/installed-v11 --out release
```

Alternatively, use the two earlier incremental ZIPs. The v11 ZIP supplies the module. The v10 ZIP supplies the boss archive that v11 left unchanged.

```sh
python build12.py --v11 Gigginox-G2-v10-to-v11.zip --v10 Gigginox-G2-v9-to-v10.zip --out release
```

The builder checks the v11 file hashes, assembles the controller, rebuilds the material data and verifies the final ZIP in memory. It writes the tested update and the before and after SHA-256 values in upgrade.json. Keep the v11 small monster file.

## How it works

The earlier m03 material had five clips with white color values at every key. The v11 skin change depended on changing material references. This release restores the two-way material exchange used in v8 and adds an independent path for the renderer to sample the alternate texture on m03 itself. Only Gigginox in quest 11162 is targeted.

The two original skin maps have unique resource names to avoid sharing their texture keys with Khezu. The image payloads stay byte-identical. The five existing clips keep their names, durations and loop settings. Their new tAlbedoMap tracks select the normal map at index 4 or the dark map at index 1. Two private looping tracks named G2N and G2R select the same maps at every key. The controller looks up the appropriate track by name and starts it on playback slot 3 if it is missing or wrong. The host can still play its own named clips. The first two model material slots exchange as in v8 when both types are recognized. An unknown pair falls back to the body visibility mask with the private animation lookup still enabled. Slot 5 is untouched.

The existing early and late callbacks use the same state decision for skin and damage. Positive health, the active rage flag and a bounded remaining timer during the transition govern the decision. The hitzone controller and its data remain identical to v11. This retains the harder head and neck, softer tail and normal recovery. No save data is touched. The mod logger can emit “Gigginox v12 albedo 1” for the dark track and “Gigginox v12 albedo 3” for normal on a playback request.

## Tests and limitations

verify12.py checks the final archive and uses harness12.py to execute the compiled ARM callbacks with simulated MHGU actors and engine functions. It checks playback name resolution, texture keys, material exchange, reference counts, damage rows, recovery, reloads and non-target controls. regress8.py checks quest credit, objective text and the older effect requests. External release checks against the PreWater project, original v8 module, installed mod and v10 bomb data are summarized in the separate verification report.

The runtime checks simulate the game calls. They cannot establish the exact cause of the reported v11 failure or prove the rendered result on Suyu. Test a fresh hunt and a second rage cycle.

The update scripts are licensed under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md. The material API and format references are the supplied PreWater project's tools/mrl_anim.py, Monoblos, Dalamadur and Rusted Kushala implementations.
