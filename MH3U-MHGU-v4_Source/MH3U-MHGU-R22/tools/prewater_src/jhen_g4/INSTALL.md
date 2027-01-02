# Install Jhen Mohran G4 in Suyu

Close MHGU. Back up the current mod outside Suyu’s active mod directory. Right-click MHGU in Suyu and open its mod data location. The active mod folder contains both `exefs` and `romfs`.

## Choose one installation method

### From Jhen G4 V5

Extract `Jhen-G4-v5-to-v6.zip` directly into the active mod folder. Merge the two folders and overwrite all three matching files.

```text
exefs/subsdk1
romfs/nativeNX/arc/enemy/em092_13.arc
romfs/nativeNX/arc/enemy/ems049_00.arc
```

Keep the existing IPS, icon textures and other files. The three replacements work together.

### From the original PreWater v4 mod

Extract `Jhen-G4-v6-Update.zip` separately. Copy the `exefs` and `romfs` folders inside `Patch` into a copy of the original PreWater v4 mod. Merge folders and replace matching files. The resulting mod folder should contain `exefs` and `romfs` directly.

Alternatively, use the optional installer in the extracted cumulative update. With about 3 GB free, run the following command from that directory.

```sh
python apply_to_copy.py "MHGU Definitive Edition-MH3uV2.zip" "Jhen-v6-Suyu.zip"
```

The installer checks the original mod and writes a separate verified ZIP. Extract the resulting ZIP to the mod data location.

### From V7 or V8

These versions differ from V6 only in the two monster icon sheets. To restore V6 artwork, copy just `micon_hd.tex` and `micon_sd.tex` from `Patch/romfs/nativeNX/mhgu_de/` in the cumulative update into the matching `romfs/nativeNX/mhgu_de/` directory. The three-file V5 update leaves the existing artwork in place.

## In-game checks

Enable only the updated mod copy, restart the game and check the following.

1. Look for both new quests on the G4 board. Check a regular Dah’ren hunt as a control.
2. In **Festival on the Sea of Sand**, watch the Delex plumes at the ship’s sides and Hallowed Jhen’s wake. Check the dust that appears when pulled aboard.
3. Without restarting, run **Rumble in the Great Desert** and a Dah’ren hunt. The sand should look warm during both day hunts. Return to Hallowed Jhen and check the nighttime effects again.
4. Check each Monster Log name and portrait, the separate Hunter’s Notes counters after a reload, and the smithy’s required materials.

To roll back, close the game, disable the updated copy and restore the backed-up mod folder.
