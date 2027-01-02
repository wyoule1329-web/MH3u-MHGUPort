# MH3U content port for MHGU

This build starts from Scrimas’s Definitive Edition 6.0.1 and preserves the work in the supplied MH3uPort ZIP. It changes one file in the existing port. No new monsters, quests, or maps were added during this pass. All checks below are file checks. The build has not been tested in-game.

## Apply the correction

Use **one** of these methods with the supplied project revision.

* **Existing install** — Back up `romfs/nativeNX/loc/quest/questLink/questLink_0011158.qdl` inside your mod folder. Extract `Crown-of-Frost-fix.zip` beside the `MHGU Definitive Edition-MH3uPort` folder and allow that one file to be replaced. If you renamed the mod, copy the QDL into the same relative path manually. Restore your backup to undo it.
* **Fresh copy** — Extract `MH3U-Port-fixed.zip` to a clean location. Use its `MHGU Definitive Edition-MH3uPort` folder in place of the old mod. Keep only one version of Definitive active. The ZIP already includes the correction. Keep the original folder as a backup.

The small fix alone requires the existing port. The full build contains the mod files only. Neither requires replacing the base game files. Avoid merging the separate ExeFS ZIP over the port. Its two files differ from both supplied mod versions.

## Crown of Frost · 0011158

The project ships two versions of the same quest link. The standalone QDL refers to `rem_230156`. The later `q0011158.arc` contains `rem_jade2` and its internal QDL references that reward table. There is no `rem_230156` table in this ARC. The fix copies the internal QDL out, changing six bytes at offsets 196–201 in the 308-byte standalone file. It preserves the reward tables, quest text, monster data, and executable. Whether the original discrepancy affects a particular game session depends on which copy the game loads.

### In-game checks still needed

1. Use a backup save. Confirm the quest board lists **Crown of Frost**, the Jade Barroth target and the three-Baggi subquest.
2. Start the hunt. Check camp, the map, area transitions, the Area 1 spawn, and subquest progress.
3. Complete the hunt and verify the reward screen and return to the hub. Repeat with the subquest complete. Compare against the original using the same save if behavior differs.
4. Check **Harvest Tour: Tundra** for gathering and Paw Pass Ticket delivery. Try **White Squall** separately, since its quest records use a different map reference from the other nine.

## What was already present

The port adds 369 files to the 4,339-file base and replaces five. It retains all base paths. The additions include four enemy ARCs, Great Baggi, Jade Barroth, Glacial Agnaktor and Ivory Lagiacrus data, the m38d Tundra stage and map UI, 140 armor files, 30 weapon files, and ten quest bundles. The quest list in `quests.csv` comes from the English message files. File presence alone does not establish playability or unlock conditions.

The five replacements are the IPS patch, `subsdk1`, `delex.bin`, `micon_hd.tex` and `micon_sd.tex`. The existing installer manifest describes stock 6.0.1. It is preserved as supplied, so a repair using those hashes could revert the five replacements. Use `changes.csv` to see the port differences and `files.sha256` for the corrected files. Keep the original credits and license with the mod.

## Rebuild and test

Use Python 3.11 or later. No third-party packages are needed. In the following commands, **base.zip** means the supplied Definitive 6.0.1 all-in-one copy and **port.zip** means the original existing project. Substitute their actual paths. The full build requires the exact original archives, checks both SHA-256 digests, and creates a new output directory. Allow about 2.2 GB free for the build in addition to both inputs.

```sh
python test_port.py "port.zip"
python port.py fix "port.zip" "fix.zip"
python port.py build "base.zip" "port.zip" "new-build"
python port.py check "new-build/MH3U-Port-fixed.zip"
```

The build reads both ZIPs, compares file contents, verifies the installer hashes against the base, and keeps each port addition and replacement. It checks all added ARC members, verifies the rebuilt file inventory and compares all ten quest bundles to their standalone files. The separate `check` command only checks those ten quests. It should flag the mismatch on the original ZIP. The `fix` command refuses unexpected revisions of the Jade Barroth link. This tool packages compiled assets. It does not compile the custom ExeFS module from source.

## Source availability

| Supplied material | What was verified |
|---|---|
| Existing project and Definitive 6.0.1 copy | Full downloads and archive digests. Both are mod releases. No port source code or build scripts were found in the project ZIP. |
| MH3U Wii U | The 7z lists a WUA image and a text file. Individual assets were not extracted. |
| MHGU RomFS | ZIP directory inspected. No added port path collides with an existing file in that list, ignoring case. |
| Separate all-in-one | Drive returned 404. The accessible 6.0.1 copy is labeled all-in-one. |
| Separate ExeFS | ZIP directory lists an IPS and subsdk1. Both differ in size from the port and the 6.0.1 copy. |
| MH4U | The RAR lists a European v1.1 update CIA. A full MH4U asset set was not established. |

The [Definitive Edition repository](https://github.com/Scrimas/MHGU-Definitive-Edition) is cited in the project's own credits. A matching source checkout for the port-specific changes to the module would be useful before adding runtime behavior.
