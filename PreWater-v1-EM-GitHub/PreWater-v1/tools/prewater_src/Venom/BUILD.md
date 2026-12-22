# Rebuilding the update

Run the source from the root of the existing port workspace. Use Python 3.12 and the packages in src/requirements.txt. The scripts expect the same user-supplied inputs and extracted project files listed below. They do not download games or modify an installation.

- CoastalVolcanoV7.zip, SandyPlainsV8.zip and Lucent-v5/build/MH3U-Port-Lucent-v5.zip
- scratch/3u and scratch/3u.elf from the existing Wii U reference extraction
- scratch/gu/nativeNX with GU resident, result and smithy archives, enemy archives em016_00, em047_00, ems011_00 and ems034_00
- scratch/sp5/gu/nativeNX/loc/arc/quest with the GU reference quests and scratch/sp5/routes44.arc from the Sandy Plains tools
- The previous project’s other stage conversion intermediates under scratch, used by the existing Coastal Volcano scripts

Run the following from the project root, keeping the supplied scripts in Venom/src. The build replaces its output ZIP. Archive an earlier build first if needed.

```sh
python Venom/src/ship.py
python Venom/src/assess.py
python Venom/src/walk.py
```

The first script creates VenomHunts.zip. The second checks the packed data and runs selected ARM handlers in Unicorn. The third reads back the new movement files, adds earlier V7 hunts in memory for regression testing, and simulates transfer and timeout behavior. Native game callbacks are stubbed. The release logs are included.

The project uses the MHGU Definitive Edition tools by Scrimas and contributors (https://github.com/Scrimas/MHGU-Definitive-Edition, revision f7ba60e), including mod4u2gu.py. The source license is included. Game content remains the property of its respective owners.
