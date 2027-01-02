# MH3U for MHGU · V3

[Download V3 from Google Drive](https://drive.google.com/file/d/1MjyApnnk9ml4JcevEsm8C4Z_0Vb5T4O_/view?usp=drive_link) · [Source by update](../tools/prewater_src/mh3uv3/README.md) · [Credits](../CREDITS.md)

The complete download is `MHGU Definitive Edition-MH3uV3.zip`. It includes the earlier map and monster updates through Hunts v18. Use MHGU 1.4 with this build.

## Install in Suyu

1. Close Suyu and back up your current mod and save outside the active mods directory.
2. Extract the Drive ZIP. **The folder inside still ends in `MH3uV2.5`.** Open it and check that `exefs` and `romfs` are side by side.
3. In Suyu, open the game's mod directory. Move the extracted folder there after moving any older copy to your backup.
4. Enable this mod. Disable standalone Definitive Edition and older copies of the port, then restart Suyu. You can check the installation on the Hub G2 quest board.

Keep the backup with its matching save. New equipment and armor levels can depend on the updated item records.

## Tundra monsters

| [<img src="../.github/icons/Gigginox.png" width="80" alt="Gigginox">](../monsters/3u/gigginox/notes/README.md) | [<img src="../.github/icons/Giggi.png" width="80" alt="Giggi">](../monsters/3u/giggi/notes/README.md) | [<img src="../.github/icons/Baleful_Gigginox.png" width="80" alt="Baleful Gigginox">](../monsters/3u/baleful_gigginox/notes/README.md) |
| :---: | :---: | :---: |
| [Gigginox](../monsters/3u/gigginox/notes/README.md) | [Giggi](../monsters/3u/giggi/notes/README.md) | [Baleful Gigginox](../monsters/3u/baleful_gigginox/notes/README.md) |

[Browse all MH3U monsters](../monsters/3u/README.md)

## Quest board

| Hub | Quest | What to expect |
| --- | --- | --- |
| G2 | The Creeping Venom · 11162 | Gigginox lays hatching sacs or delayed venom bombs. During rage its head and neck harden and its tail softens. |
| G2 | Static in the Tundra · 11163 | Baleful Gigginox uses delayed electric blasts. Look for the change in skin color during rage. |
| G3 | White Squall · 11299 | Ivory Lagiacrus appears alongside the G3 Lagiacrus hunt. |
| G4 | Rumble in the Great Desert · 11160 | Fight Jhen Mohran on the daytime sandship and in the showdown. |
| G4 | Festival on the Sea of Sand · 11161 | Face Hallowed Jhen Mohran in the [Great Desert at night](../maps/3u/great_desert_night/README.md). |

## Changes since the Jhen release

- **Tundra.** The passages have revised exits and arrival positions. Hunters can climb, fight on and jump from the raised ledge in Area 7. The scenery updates cover snow and ice lighting, ground seams, the cave walls and distant trees.
- **Giggi.** The former Zamite placements use Giggi across the Tundra. Giggi hatched by Gigginox stay active after the laying move. Their carves give Monster Essence.
- **Green Nargacuga.** The overhead flicks release a forward fan of three quills, increasing to five in rage. Sweeps and tail slams no longer trigger that fan. Nargacuga Mantle is in the reward pool.
- **Palicoes.** Quest results use materials from the hunted subspecies for the affected quests.
- **Equipment.** V3 includes Gigginox and Baleful materials, weapons and armor. It also fixes the Lucent Nargacuga sets, Glacial Agnaktor dual blades, Sand Barioth headgear, Worldseer's Bow and modded gear previews on the save screen.

## Check a download or installation

With Python 3.11 or later, run one of these read-only checks from the folder containing `tools`. Substitute the path on your computer.

```sh
python tools/release.py prewater mh3uv3 zip "/path/to/MHGU Definitive Edition-MH3uV3.zip"
python tools/release.py prewater mh3uv3 check "/path/to/MHGU Definitive Edition-MH3uV2.5"
```

The first command checks the complete Drive ZIP against its published SHA-256 and inspects the folder layout. The second checks the 197 updated files in an extracted installation. The remaining base files are outside the second check.

| Download property | Value |
| --- | --- |
| Size | 2,446,298,042 bytes |
| Files | 5,682 |
| SHA-256 | `f7a23498a5f3c1a5901e829824263ebda86265febd231bd1984584d82f8089d1` |

The [release index](../tools/prewater_src/mh3uv3/release.json) records the source stage and checksum for each changed file. These checks leave the mod and save untouched.
