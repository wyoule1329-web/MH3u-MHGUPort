# Gigginox G2 v8

This kit builds the one-file v7 to v8 update for MHGU 1.4 with the existing PreWater v4 project. It contains the update source and offline tests. Supply the original v7 update ZIP or the installed v7 directory. Both the module and the unchanged enemy archive are checked against the released v7 hashes. See Install.txt for Suyu installation and rollback.

## Rebuild

Use Python 3.12 with assertions enabled. Run in this folder and choose a new output directory.

```sh
python -m pip install -r requirements.txt
python build8.py --v7 /path/to/Gigginox-G2-v6-to-v7.zip --out release
```

The builder checks all three module segments, verifies the edit boundaries, creates a ZIP in memory, reads it back and executes its ARM code in Unicorn. It writes the one-file update and upgrade.json after the checks pass.

## Material selection

The existing quest filters restrict both callbacks to The Creeping Venom (11162) and the hunt's native or private actor IDs. The normal body uses material slot 1 across all seven main sections. In v7 the darker skin was bound to slot 0 on a second set of meshes. The earlier code controlled which group was visible. In v8 the original group remains visible. Its slot receives the requested material directly. The alternate slot holds the other material, ready for the next transition.

The two callbacks check the current model each time. No saved material pointer crosses a model reload. MHGU's rage check selects the dark skin. A positive remaining rage timer can also select it while the state byte is still zero. The controller excludes dead actors, other state values and implausible timers. It never writes the rage state, timer, attack data or HP. The switch is immediate. No sound or animation ID is used as a trigger.

The module checks the two material types. If they match the expected pair, it holds a temporary reference while calling MHGU's setMaterial twice to exchange the materials and refresh the draw cache. It then releases the temporary reference. The renderer keeps ownership of both materials. If a model is still loading or has an unexpected pair the callback retains the v7 visibility behavior. A completed switch calls the existing mod logger with the material kind and current rage state. There is no dependency on logging for normal play.

## Testing boundaries

verify8.py parses the v7 ARC, model and material library, executes the packaged early and late handlers and simulates MHGU's native rage, material and logging APIs. regress8.py runs the quest objective and action callbacks with simulated game data, including sac events during skin changes. The tests check material identity, reference counts, repeated updates, model resets, healthy and damaged group bits, masked control hunts, other quests, and objective credit. The actual 3D renderer and live game are outside this harness. Confirm the timing, appearance and performance in Suyu.

## Project references

The MHGU material ownership and cache behavior follows the supplied PreWater project's Rusted Kushala module (em024_01.c). The game-state fields and material type checks follow the Monoblos, Gogmazios and Crimson Fatalis modules. The underlying v7 assets and prior builds remain separate. See LICENSE and UPSTREAM-CREDITS.md for the project terms and credits. The v8 update scripts are provided under GPL-3.0-or-later.
