# Gigginox G2 v5

This incremental builder consumes the Gigginox v4 overlay. The input can be the v3-to-v4 ZIP or an installed v4 directory containing both exefs and romfs. It checks the five input files against source.json. Keep the rest of the working v4 installation for gameplay. See Install.txt.

## Rebuild

Run in the unpacked source directory using Python 3.12 with assertions enabled. The output directory must be new. Linux was used for the reference run.

```sh
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python build5.py --v4 "/path/Gigginox-G2-v3-to-v4.zip" --out build-v5
```

The patch has three members. The builder also creates upgrade.json and Verification.txt. The input archives are user-provided and separate from this kit. No live connection or game executable is needed to rebuild from v4. The additional prior-release regression report in reference/ came from applying v5 to the combined v3 + v4 tree and running the existing project checks there.

To generate the optional software renders, use Open Sans Bold and Semibold TTFs in /usr/share/fonts/truetype/open-sans or set FONTDIR. Run after the build from the source directory.

```sh
SRC="$PWD"
cd build-v5
g++ -shared -fPIC -O2 "$SRC/inspector.cpp" -o inspector.so
python "$SRC/preview.py"
```

## Changes and test boundaries

* scripted.py binds a kill or capture to the active primary hunt target before the GU objective loop. The post-loop check handles missing credit by setting the done bit before GU evaluates completion. Both checks require quest 11162, a Gigginox or donor ID pair, a slay or capture event, and an active unfinished hunt. They skip failed and ending phases. The registry lookup for a private ID still uses the donor. The Notes and save handling from v4 remain in place. The menu name lookup is quest-scoped. The original q0011162 and loose quest data remain compatible with the host.
* The existing PreWater action handler runs an additional step on Gigginox only. The state at record +0x518 selects mesh group 0 or 16. model5.py binds the same body geometry to both groups, colors the actual MH3U organ islands and disables the redundant overlay meshes. Wounds keep separate materials. The three material animation tracks are neutral to prevent a second tint.
* effects5.py and scripted.py use the PreWater efx_world entry and the actor’s PEL list 2. Motion 0x20c posts 1520 at tick 73 and 1522 at 161. Motions 0x21c and 0x225 post 1521 at 83 and 67 respectively, 47 ticks before each burst. Requests use actor position and yaw plus the GU ground ray. Code checks these one-shot thresholds independently of the v4 model bones. The game controls action selection, effect culling, motion rate, contact and interruption. Positions use the actor’s current location at each event. The sac models are separate effects. The three animated hatchlings have no AI. Combat-capable small enemies remain in their quest groups.
* The seven HDE contacts and nineteen HDS projectile entries move from standard poison to the stronger status used by the supplied Purple Gypceros build. Each keeps its original potency byte. Other attack records stay intact.
* gg5.py limits extreme per-joint compression. It samples the skinned surface and raises the two root branches together only where the body penetrates the local floor or comes within the contact margin. The model scale is 1.38. It preserves the host motion timings, routes, carve data and attack definitions. The game can add its own movement and environmental offsets.
* arm5.py runs the compiled instructions in Unicorn with simulated game calls. The effect assertions observe the final unitEfxPost requests. No actual effect renderer or quest engine is running. test5.py reads the serialized archives, checks references, computes vertex positions and checks motion loops. preview.py renders selected states and isolated props for visual comparison. The floor is a local plane. No live hunt was used.

The PreWater v4 sources consulted included module/main.c, game.h, efx.c, the Red Khezu action handler, the Black Gravios objective handler and the Purple Gypceros status conversion. See LICENSE, ref/LICENSE and UPSTREAM-CREDITS.md.
