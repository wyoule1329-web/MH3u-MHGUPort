# Venom Hunts V4

## Install over V3

Close MHGU and back up the current mod folder. Extract VenomHuntsV4-Update.zip into the folder containing `MHGU Definitive Edition-MH3uPort`. Merge folders, including exefs and romfs, and replace the 68 matching files. The ZIP contains only changes since V3. Keep V3, the existing MH3U Port, Lucent V5, Sandy Plains V8 and Coastal Volcano V7 installed. Do not load a second copy of subsdk1 from a separate mod.

To undo the update, close the game and extract VenomHuntsV4-RestoreV3.zip into the same parent folder. This restores the exact 68 files from the V3 build used for this patch. If your installation contains other edits to those paths, restore your own backup instead.

## Playtest

* In **Coastal Volcano Harvest Tour**, face the blue supply box. Check for the item-return cat on the open ground in front and to the right. Use the courier and watch the departure. Orbit both boxes with the camera and check that each still opens normally. As a control, check the courier on a regular Dunes quest.
* In **Fangs in the Fumaroles**, aim at Great Wroggi’s head and throat. The sac should show tears after a successful break. Check a normal move from Area 2, then follow a retreat.
* In **Plum in the Mist**, check Purple Ludroth’s head, mane and severable tail. The quest starts in Area 7 of Misty Peaks. Normal movement connects 4, 5, 6 and 7. Area 8 is a rest destination with an exit to 6.
* At the smithy, preview Wroggi Faulds X and Ludroth Greaves Z individually and with their matching pieces. Check the waist position and thighs while walking, crouching and rolling. This release changes the lower-body attachment on 64 imported models. Helmet and chest files are unchanged.

## Offline verification

The update and restore archives passed integrity and byte comparison checks. The accompanying tests inspect the packaged models and part state tables, verify Misty Peaks routes and timers, exercise Coastal Volcano transitions and simulate the quest-specific courier resource selection with stubbed game services. The camp marker in the preview projects the new position onto a render of the released scenery. The armor views show rest poses. No in-game test has been performed.
