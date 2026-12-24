# Lucent Nargacuga v2

For MHGU 1.4 with the supplied MH3uPort build of Definitive Edition 6.0.1. The v1 quest was confirmed working by the player. This update has passed offline tests. It still needs a playtest in MHGU.

## Install

1. Close the game and back up the current mod folder and save.
2. If you already have the working Lucent hunt, extract **Lucent-v2-update.zip** into the directory containing your current `MHGU Definitive Edition-MH3uPort` folder. Merge folders and replace the three matching files. The update also adds 22 stage files.
3. Check that `exefs` and `romfs` are directly inside the active mod folder. Avoid a second nested mod folder. Keep one copy active.
4. Start **Hub G★4 → The Invisible Predator** (11369). The quest, its ID, objectives, rewards and unlock condition are unchanged.

For a fresh installation, extract **MH3U-Port-Lucent-v2.zip** into an empty folder and use the complete mod inside. The full build includes this update and the earlier Crown of Frost correction. Use only one installation method.

## Changes

- **Tower (Night)** uses the original Wii U m25 arena and sky geometry, including the broken arches and moon behind the tower. The stage also uses the original ground, wall and map data adapted to GU. Only the distant scenery is compressed to fit GU's viewing range. The existing camp, music, two breakable objects and GU map controls remain. The camera, fog, lighting and materials use GU equivalents.
- **Attack selection** uses the Lucent branches of the Nargacuga command table. The three shared selectors match 190 ordered, weighted choices from MH3U. A separate choice table uses the Wii U Lucent weights. GU still handles animations, movement, hitboxes and projectile effects. Some timings and attacks can differ from MH3U.
- **Cloaking** starts on selected sidesteps, leaps and attacks. Lucent keeps the same timer across follow-ups. The mask includes both eyes and both tail groups. The cloak uses a timed switch between visible and hidden in place of Wii U's gradual transparency effect. Particle trails and shadows are separate from the mesh mask.

## First playtest

Enter the arena and check the map marker and outer walls. Look toward the distant tower to see the moon. Watch a sidestep chain and a tail follow-up in both normal and enraged combat. Check for exposed eyes or flashes, then interrupt a cloak and confirm the body returns. Check the tail after a cut. After the hunt, try an ordinary Nargacuga and an existing Tower Summit quest. Keep the backup until these checks pass.

## Roll back to v1

Close the game and merge **Lucent-v1-rollback.zip** over v2. It restores the three original working files. The 22 v2-only stage assets become unused. To remove them too, restore the backed-up folder or remove just the paths in `v2-only-paths.txt` in the source kit. The original hunt remains registered. Neither package contains a save.

## Files and provenance

The update is specific to this MH3uPort revision. It is incompatible with a stock Definitive installation. See `Checks.txt` in the source kit for offline test results, and `src/BUILD.md` for the conversion and runtime details. Game materials come from the supplied archives. MHGU Definitive Edition is by Scrimas and contributors.
