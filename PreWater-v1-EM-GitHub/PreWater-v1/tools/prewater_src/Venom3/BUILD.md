# Rebuild in the existing workspace

Use Python 3.12 and src/requirements.txt. The build reads the same extracted inputs as Venom Hunts V1. It expects CoastalVolcanoV7.zip, SandyPlainsV8.zip, Lucent-v5/build/MH3U-Port-Lucent-v5.zip, sources/3.index.json, scratch/gu/nativeNX, scratch/3u, scratch/3u.elf, scratch/sp5/gu/nativeNX/loc/arc/quest, scratch/sp5/routes44.arc and the Coastal Volcano conversion intermediates. V1 is used for lighting comparisons. VenomHuntsV2.zip is required for the update, rollback and pose check.

The Wii U inputs include the common English icon texture and all archives yielded by equip.equip_paths(). The nativeNX templates use player set 533 for both character types and weapons 029 in class 01 and 101 in class 07. Remaining GU templates come from the merged mod archives. The scripts read the extracted files locally. Run from the port workspace root. Keep the original VenomHunts.zip in place.

```sh
python Venom3/src/ship.py > Venom3/build/build.log
python Venom3/src/assess.py > Venom3/build/audit.log
python Venom3/src/validate2.py > Venom3/build/journal.log
python Venom3/src/artcheck.py > Venom3/build/art.log
python Venom3/src/walk.py > Venom3/build/walk.log
python Venom3/src/inspectgear.py
python Venom3/src/verify3.py > Venom3/build/verify.log
python Venom3/src/preview3.py
python Venom3/src/release3.py
sha256sum --check VenomHuntsV3-SHA256.txt
```

The inspection command uses EGL. Its contact sheet renders the skinned meshes at rest with their color textures only. The game applies animation, lighting, tinting and material effects at runtime. The ARM checks stub game services where required. The Notes check uses a synthetic set of 123 distinct original rows to test preservation and the installed 33 Definitive NOTE sections to test loading and order. Always use the matched patch and module from the same build.

The V3 preview uses EGL and DejaVu Sans. The HUD tests provide a simulated GUI and texture lookup. The pose check applies reference rotations from the shipped motion tables and compares 276 mesh edges across 84 poses. The metric is the mean absolute fractional change in edge length from the rest pose.
