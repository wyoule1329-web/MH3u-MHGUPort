# Rebuild in the existing workspace

Use Python 3.12 and src/requirements.txt. The build reads the same extracted inputs as Venom Hunts V1. It expects CoastalVolcanoV7.zip, SandyPlainsV8.zip, Lucent-v5/build/MH3U-Port-Lucent-v5.zip, sources/3.index.json, scratch/gu/nativeNX, scratch/3u, scratch/3u.elf, scratch/sp5/gu/nativeNX/loc/arc/quest, scratch/sp5/routes44.arc and the Coastal Volcano conversion intermediates. V1 is also used for the lighting comparison and restore package.

The Wii U inputs include the common English icon texture and all archives yielded by equip.equip_paths(). The nativeNX templates use player set 533 for both character types and weapons 029 in class 01 and 101 in class 07. Remaining GU templates come from the merged mod archives. The scripts read the extracted files locally. Run from the port workspace root. Keep the original VenomHunts.zip in place.

```sh
python Venom2/src/ship.py > Venom2/build/build.log
python Venom2/src/assess.py > Venom2/build/audit.log
python Venom2/src/validate2.py > Venom2/build/journal.log
python Venom2/src/artcheck.py > Venom2/build/art.log
python Venom2/src/walk.py > Venom2/build/walk.log
python Venom2/src/inspectgear.py
python Venom2/src/release2.py
```

The inspection command uses EGL. Its contact sheet renders the skinned meshes at rest with their color textures only. The game applies animation, lighting, tinting and material effects at runtime. The ARM checks stub game services where required. The Notes check uses a synthetic set of 123 distinct original rows to test preservation and the installed 33 Definitive NOTE sections to test loading and order. Always use the matched patch and module from the same build.
