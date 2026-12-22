# Lucent v5 build and checks

This update targets MHGU 1.4 with the supplied MH3uPort build of Definitive Edition 6.0.1 and the confirmed v4 Lucent release. Keep assertions enabled. Use Python 3.12 and the pinned requirements. From the source directory, choose a fresh output folder and substitute local paths.

```sh
python -m pip install -r requirements.txt
python -u make5.py /path/to/MH3U-Port-Lucent-v4.zip /path/to/nativeNX /path/to/output /path/to/MH3U-Port-fixed.zip
python guide5.py /path/to/MH3U-Port-Lucent-v4.zip /path/to/Lucent-v4-guide.html /path/to/output
```

The full v4 ZIP is pinned by digest. The final input to make5.py is the corrected pre-Lucent mod used to test the quest list. The GU sources are loc/arc/result.arc, eng/arc/resident_eng.arc and loc/quest/questData/questData_00114NN.ext for NN 13, 56 and 57. The second command is optional and reuses the v4 guide's artwork and recipes. These inputs remain separate from the tools ZIP.

## Scope

- The quest remains Hub G★4, ID 11369, with its original objectives, points, money and G4 board routing. The participation condition at +0x1A in the loose and packed questData changes from GU code 8 to 12. English questMessage entries 56 and 60 identify those as HR 9 and up and HR 13 and up.
- The two copies of questLink now use private reward names for A, B, C and the subquest. D retains its original empty resource. The first two pools and subquest use GU condition 1, and the third retains condition 3. Rewards draw exclusively from item IDs 3258 through 3263. The main pools start with Shard and Dapples, and the subquest starts with Fang. Random roll weights are listed in the guide. These are custom GU balance choices.
- The result handler uses a private copy of GU Nargacuga's G-rank break record for this hunt. The original four groups, quantities and probabilities remain, and ordinary items are mapped to Lucent materials. The existing module supplies the active quest ID. Other quests, monsters and ranks still use the original lookup. No global result archive is replaced.
- Field carves, shinies, weapons, armor, item IDs, monster and map archives are unchanged. This update replaces exefs/subsdk1, the loose questData and questLink records, and the packed quest archive. The reverse overlay restores their v4 bytes.
- The tests exercise the ARM result wrapper with simulated game objects and a marker at the fallback handler, check the private record, references and reward pools, compare the HR field with the original English text and three G4 quests, repeat existing runtime tests, and read back all entries in both overlays and the full mod. Actual joining, posting and rewards still need an in-game test.

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The mod retains its original credits and license. The included arcpack.py comes from [MHGU Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. The project quest helpers and item module informed the record formats. The tools are provided under GPLv3 with the included LICENSE. Input game materials remain the property of their respective owners.
