# Lucent Nargacuga and Tower 3

This update applies to the PreWater v1 NoSwim project with the Passage map fixes already installed. It replaces the entire subsdk1 module, so keep a backup of your active mod, especially if you make other local changes.

## Installation

Close MHGU and extract Lucent-Update.zip to the folder containing MHGU Definitive Edition-MH3u NoSwim. For smaller downloads, extract all three numbered ZIPs to the same place. Merge the folders and replace the matching files. A renamed mod folder can receive the enclosed exefs and romfs directly. Use one enabled copy of the mod.

Restore-Before-Lucent.zip puts the seven previous files back, including the Passage module. It does not recover unrelated local edits.

## Changes

- The Invisible Predator (11369) remains G4 with HR 13 and up. Both quest records, the active quest reward tables, the body and severed tail carve tables, and shiny drops use the existing Lucent setup. The capture and break table already used Lucent materials and was verified. Six existing item IDs are used, including Cloudy Moonshard. The severed tail has an 80% Tailspear roll.
- Lucent uses the same two shell families as regular Nargacuga and the working Green variant's pattern layout. The private quill attack builds poison. The effect tint and the hit data are independent.
- The tailspin uses the four tail joints. The fallback requests one hit only during the active window when the usual spin request was absent. The sharpen branch uses action 1/35. Its charge starts at frame 148 and runs for 2,700 logic ticks, following the MH3U reference. Only tail contacts are redirected to the charged records. Poison buildup is set to 35 for quills and charged tails. Player resistance can affect the result.
- Tower 3 has a revised location label. The shared name table lives in tundra.bin. In m39.arc the two invisible platform assemblies are below the arena, preserving engine part numbers. Ground, wall and matching projectile collision grids and bounding volumes were rebuilt. The camp and visible models were left alone.

## Build the update

This folder contains the changes and their tests. It uses your existing PreWater EM project for its lock file and build helpers. Use Python 3.11 or later, with the project tools installed. The builder reads the original private ZIP or an existing unpatched mod folder and the working Passage module. Supply a fresh output directory.

```sh
python -m pip install -r requirements.txt
python package.py /path/to/PreWater-EM /path/to/PreWater-v1-EM-Private.zip /path/to/PreWater-Passage.zip ./new-output
```

The third input can also be 1-Movement.zip or the Passage subsdk1 file. The builder refuses a module with a different hash. The files are written into the new output folder. The original project is left untouched.

## Verification

See validation.txt and manifest.json. The tests use Unicorn to run the actual mod hooks with simulated game services. They verify dispatch, timing, fallback suppression, reward lookups, geometry and archive integrity. The full game, rendering and player collision were not run here.

For an in-game check, start The Invisible Predator from G4, confirm the location and HR text, watch a quill volley, then check a tailspin before and after sharpening. Cross the arena on both sides of the center and verify that walking and rolling stay on the floor. Check a body or tail carve and the reward screen. On the next hunt, check regular or Green Nargacuga for unintended poison.
