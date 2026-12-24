# Frost and Quills

## Apply the update

This is an incremental update for MHGU Definitive Edition-MH3u NoSwim after the Passage, Lucent and Pillars-and-Quills updates. Close the game and back up any local changes to the active mod. Extract Frost-and-Quills.zip into the folder containing the mod and merge, replacing matching files. If you use the numbered ZIPs instead, extract all three into that same folder. If the mod is renamed, merge exefs and romfs directly. The Lucent ZIP contains a matching executable module and enemy archive. Keep them together.

Restore-Pillars-and-Quills.zip resets the four affected files to the previously tested build. It cannot restore unrelated edits to those files.

## What to check in play

- **Glacial Agnaktor** — Compare the long beam against a dark background during the stationary and sweeping versions. Watch for a continuous icy core, two outer layers, vapor at the mouth and frost where it hits. The three meshes, texture and three frost textures come from Wii U em057. GU supplies the shader, particle timing and collision. The prior four animation clips remain in place.
- **Lucent Nargacuga** — In The Invisible Predator, try the quill toss from both sides and the charged spin and slam sequences. The fallback aims outward from the monster through joint 143, with a rearward default when the tail is vertically above the body. Its 90–165 unit height range and gentle downward slope are tuning choices for Tower 3. The target is a single spread per intended release. A normal shot reported by the game suppresses the fallback. Check both contact and poison buildup, then verify Green and regular Nargacuga.
- **Steel Uragaan** — In A Stench of Steel, watch a rock volley, its landing and a delayed explosion. Without Stench resistance, check whether a direct explosion hit prevents consuming an item and whether Deodorant clears the effect. Compare with regular Uragaan. The 97 damaging projectile slots already pointed to Stench records. Two zero-damage slots remain unchanged. The private effects use the green color from MH3U em055_072.

## Rebuild

Use the PreWater EM project with its tools directory and the matching private archives. Run from this source folder with Python without optimization.

```sh
python -m pip install -r requirements.txt
python package.py /path/to/PreWater-EM /path/to/PreWater-v1-EM-Private.zip /path/to/PreWater-Passage.zip /path/to/Lucent-Update.zip /path/to/Pillars-and-Quills.zip /path/to/WiiU/arc/enemy/em055.arc /path/to/WiiU/arc/enemy/em057.arc ./new-output
```

The final argument must name a new directory. The input files stay unchanged. manifest.json gives the required prior file hashes and the new ones. The game archives are separate inputs.

## Test scope

See validation.txt. The ARM tests execute the patch with simulated game services. They check projectile requests, launch height and angles, duplicate prevention, attack state and routing. They do not execute the full game, native projectile physics, renderer or player status logic. The motion windows are adapted from Wii U actions, and the shape, timing and live status behavior need in-game confirmation.
