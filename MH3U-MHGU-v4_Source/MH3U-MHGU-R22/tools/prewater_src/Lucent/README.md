# Lucent Nargacuga at the nighttime Tower

**Experimental build for MHGU 1.4 with the supplied MH3uPort and Definitive Edition 6.0.1.** The files and selected module functions passed offline tests. No in-game run has been performed.

## Find the hunt

Look on the **Hub G★4** board for **The Invisible Predator** (11369). The quest uses the availability of GU quest 11405. The objective is to hunt one Lucent Nargacuga at **Tower (Night)** in 50 minutes. Wound its head for the subquest. The main reward is 22,800z and the subquest pays 4,500z.

## Install one version

Back up your save and mod folder before testing. Close the game. Use one active copy of Definitive and test offline.

- **Full build** — Extract `MH3U-Port-Lucent.zip` into a fresh folder and use the enclosed `MHGU Definitive Edition-MH3uPort` in place of the previous mod. This includes the earlier Crown of Frost fix. Keep your previous folder outside the active mods directory for rollback.
- **Small update** — Use `Lucent-overlay.zip` only on the supplied MH3uPort revision or its verified Crown of Frost build. Merge the matching mod folders. The top level of the installed mod should contain `exefs` and `romfs` side by side. Allow four files to be replaced. Stock Definitive and the separate ExeFS ZIP lack the project's custom module. The overlay does not include the earlier Crown of Frost correction.

The update adds 14 files and changes four. The changed files are `exefs/subsdk1`, `romfs/nativeNX/mhgu_de/tundra.bin`, `micon_sd.tex` and `micon_hd.tex` in that same data directory. The map data file carries the final set of translated labels. It retains Tundra's seven original names. Both icon sheets retain every occupied cell.

**Rollback** — For the full build, switch back to your previous folder. For the overlay, restore your backed-up folder or merge `Restore-original-files.zip` into the mod. That ZIP restores the four original files and disables the new registration. To remove the inactive additions too, use the 14 new paths in `lucent-files.json` after excluding those four. No save file is included or edited by the installer. Restore your backup save if you also want to revert progress made while testing.

## What this build implements

- The hunt uses MH3U Wii U quest 11824, its title, client, description, objective and failure text in five languages. Simplified and Traditional Chinese use new translations. MHGU supplies the rule for the head-wound subquest and Nargacuga material rewards.
- Lucent uses MH3U's em061 body artwork, its monster icon and six shared attack power values. The separate `em037_02.arc` uses MHGU's Nargacuga skeleton, normal maps, animation, sound and AI. The module routes requests there only for this quest. The projectile data sets the poison status bit. New visibility logic hides the body while keeping the eye groups available during selected movement and attack actions, then restores the previous visibility bits.
- The arena uses MH3U's night Tower sky, moon and stone textures on Definitive's Tower Summit geometry. Camp, navigation, collision, lighting system, map UI and audio use Definitive's version. This is a visual adaptation of the nighttime map. The existing daytime Tower files are unchanged.
- This version shares Nargacuga's underlying species, records and loot. There is no separate guild-card species, Hunter's Notes page, equipment tree, new material set, or complete recreation of MH3U's AI and special attacks. Some UI contexts may still say Nargacuga. Cloaking timings and projectile behavior need gameplay validation.

## First playtest

1. Confirm the quest appears once on the G★4 board with the pale-blue icon and the nighttime Tower label. Check that the normal Nargacuga and Molten Tigrex quests still appear.
2. Start the hunt, check the camp exit and arena collision, and confirm the nighttime sky and Lucent's coat appear. Check the minimap and return to camp.
3. Watch for cloaking during movement and attack windups, reappearance after a flinch or knockdown, and poison from tail projectiles. Confirm a severed tail stays severed.
4. Wound the head, finish the hunt, and check rewards and the clear mark. Start a normal Nargacuga hunt and a daytime Tower hunt afterward to check that their appearances are unchanged.

If something fails, the most useful details are the platform, game version, quest ID, last successful step and the mod log around the failure.
