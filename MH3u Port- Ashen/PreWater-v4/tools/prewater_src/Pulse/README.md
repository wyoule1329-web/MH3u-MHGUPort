# Pillars and Quills

This six-file update is for the NoSwim build with PreWater v1, Passage, and Lucent-Update installed in that order. Keep the prior Lucent enemy archive installed. It supplies the private quill effects and hit data.

## Installation

Close MHGU and back up local edits. Extract Pillars-and-Quills.zip into the directory containing the existing MHGU Definitive Edition-MH3u NoSwim folder. Merge and replace matching files. For smaller downloads, extract all four numbered ZIPs to that same directory. They are independent ZIPs and can be applied in any order. If your mod folder has a different name, merge the enclosed exefs and romfs into that folder.

Restore-Previous.zip restores the six files as they were in the previous Lucent build. It cannot restore custom edits to those files. The source ZIP is for development only.

## In-game checks

1. In The Invisible Predator, walk and roll against both visible Tower 3 pillars. Check that the open floor next to each pillar stays clear. Test shots against each pillar.
2. Look for a five-quill spread on Lucent's toss. After sharpening, look for a three-quill spread on the supported tail spins. Check for a single volley and confirm damage and poison buildup. Repeat on regular and Green Nargacuga to check for unintended changes.
3. Watch Glacial Agnaktor start, sweep, and finish its beams. Check both the ice beam and the impact. The four motion clips use MH3U poses while GU controls world movement and event timing.
4. Check Sand Barioth on the quest board, in Hunter's Notes and on the target camera. Regular Barioth should retain its original colors.
5. In Coastal Volcano Area 5, try to climb each of the two rocks. Break each rock and walk through the cleared space.

## Rebuilding

Use the existing PreWater EM tools and your own two game reference files. Run with Python and the packages pinned in requirements.txt. The output path must be new.

```sh
python -m pip install -r requirements.txt
python package.py /path/to/PreWater-EM /path/to/PreWater-v1-EM-Private.zip /path/to/PreWater-Passage.zip /path/to/Lucent-Update.zip /path/to/nativeNX/eng/arc/resident_eng.arc /path/to/WiiU/arc/enemy/em057.arc ./output
```

The loader checks the six previous files against manifest.json. The project should include tools/prewater.lock.json and tools/prewater_src/Coastal-Volcano-v7/src. Do not use Python optimization flags, which disable assertions.

## Verification scope

The log in validation.txt covers simulated ARM calls with stubbed game services, motion-track timing and archive checks. The simulation sees projectile requests. It cannot render them or verify in-game collision, damage or animation blending. The source bundle excludes the input game data and compiled mod.
