# Gigginox G2 v9

This kit rebuilds the v8 to v9 update for MHGU 1.4. The one-file update couples Gigginox's damage response to the working v8 skin switch in The Creeping Venom. See Install.txt for installation and rollback.

## Rebuild

Use Python 3.12 with assertions enabled. Run in the extracted kit and choose a new output directory.

```sh
python -m pip install -r requirements.txt
python build9.py --v8 /path/to/installed-v8 --wua /path/to/MH3U.wua --out release
```

To build directly from the earlier incremental packages, use both ZIPs. The unchanged monster archive comes from v7 and the module comes from v8.

```sh
python build9.py --v8 Gigginox-G2-v7-to-v8.zip --v7 Gigginox-G2-v6-to-v7.zip --wua /path/to/MH3U.wua --out release
```

The builder checks the v8 module, v7/v8 enemy archive and regular MH3U Gigginox status resource, then generates a ZIP in memory. It reads the module back from the ZIP and runs the checks before writing the update and upgrade.json.

## Mechanics

Gigginox changes the head, neck and tail hitzones on the same update as the skin. The normal values are already present in the v8 mod. The builder reads the alternate values from the supplied Wii U regular em004 status resource. It confirms that only cut, impact and shot values change. A lower raw hitzone means less physical damage for that damage type. The game handles sharpness and deflection with the usual move and skill modifiers. No skill override, player sharpness edit or forced recoil was added.

The two existing callbacks filter by the G2 quest and either supported boss ID. Both reach the v8 controller exit after material selection, including frames where the material is already right. The new code uses that same decision. The visibility fallback takes its decision from the body group mask. Each frame checks only the three actor-local hitzone pointers. The code can reapply the correct rows if the host resets them. A later normal frame restores the original base-table pointers for the rows v9 owns. If the table is temporarily missing, the matching normal values remain available until the next update with a valid table. No state is stored in the save or carried between actors.

The mapping from collision shapes to damage rows uses bodydata field +6. The separate break and flinch indices at +8 are untouched. Runtime row selection follows the per-monster damage row layout in the supplied PreWater v4 module/game.h and the Gogmazios tar controller. The v8 logic for the two body materials and the rage timer is unchanged. The skin and material checks reuse the v8 source kit.

## Checks

verify9.py and harness9.py execute the installed ARM callbacks with synthetic monster, material, quest and damage records. They compare the selected row bytes against the supplied MH3U and v8 files, then check restoration, repeated frames, record isolation and model reloads. regress8.py covers objective credit and sac effect requests. These checks use simulated native API calls. Confirm actual bounce behavior, rendering and timing during a hunt on Suyu.

The update scripts are provided under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md for project terms and credits.
