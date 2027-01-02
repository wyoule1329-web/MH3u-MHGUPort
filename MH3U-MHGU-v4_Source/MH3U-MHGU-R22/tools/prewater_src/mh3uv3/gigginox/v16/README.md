# Gigginox G2 v16

This kit builds a two-file update for The Creeping Venom on the existing MHGU 1.4 mod. See Install.txt for installation and rollback. The build never edits the input.

## Rebuild

The release used Python 3.12.14 and zlib 1.3.2. Run with assertions enabled from the extracted source folder. Use a new output directory.

```sh
python -m pip install -r requirements.txt
python build16.py --v15 /path/to/installed-v15 --out release
```

Alternatively, supply the two previous update ZIPs. The v15 update contains the module and quest. The v14 update supplies the unchanged boss and small monster archives for checks. All four inputs are verified by SHA-256.

```sh
python build16.py --v15 Gigginox-G2-v14-to-v15.zip --monsters Gigginox-G2-v13-to-v14.zip --out release
```

The optional geometric checks use NumPy and SciPy. The patch directory should contain the v14 monster archives still present in v15 and v16.

```sh
python -m pip install numpy scipy
python dimensions15.py /path/to/merged-mod
```

## Behavior

The original area 6 Giggi move and attack correctly in the reported v15 hunt. The hatchlings share their monster archive. The two differences this patch addresses are their starting conditions and their transition to ordinary game actions.

The 15 reserve entries in the quest's small monster set now use the same ungrouped setting as the original area 6 Giggi. The initial coordinates identify each entry. A distinct initial heading and a bounded proximity test provide a fallback if placement shifts. The 16 regular wildlife records are unchanged.

The reserves keep their normal ground positions while waiting. Their scale is reduced and their action handler stays paused. On the existing hatch cue, the controller restores scale, clears movement and vertical speed, and places each reserve once with the v15 ground probe. The project retains the same two laying motions, three landing paths, poison bomb and 120-update window for late arrivals.

The release is independent of the boss's next action. Once released, a Giggi is never put back on hold just because its action number changes, a temporary room or record lookup fails, or the release window closes. An observed death retires the matching entry. Starting another quest resets the tracking table. The game continues to handle ordinary death, removal and fresh spawns.

Only the Giggi's own action callback can ask it to start its AI. This uses the monster class's normal end-of-action transition (virtual slot 247), as described in PreWater module/game.h and used by its Delex actions. The game normally queues a fresh AI decision on that path. If it leaves the request flag unset, the patch calls thinkRequest(self, 0). It can retry at 12 and 48 actor updates only while the original idle action serial stays unchanged and the flag is still clear. The code leaves active attacks, damage, death and other monsters alone. It never forces an attack, restores HP or moves a released actor back to the sac.

## What the tests cover

The builder checks the packaged quest entries, executes the patched ARM code with Unicorn, and verifies the two-file ZIP. The tests simulate game-owned actors, the terrain, the virtual action-end routine and engine AI calls. In an A/B run they deliberately change one condition at a time across Gigginox's next move. Four variations cause v15 to put an already released actor below the map again. None do so in v16. An ordinary move change alone does not reproduce that v15 failure. The test does not identify which engine condition occurred in the reported hunt.

The harness verifies the native calls and checks that later simulated movement, damage and action changes survive. It cannot establish that MHGU actually chooses an attack or retains the actor. Rendering, collisions with waiting reserves, slot availability, natural despawns and multiplayer require live testing. See the separate Verification.txt for the run against the merged project.
