# Gigginox and Baleful v5

This kit rebuilds a three-file update over the exact v4 sweep release for the user's MHGU 1.4 PreWater installation. It includes no game archives or executables. The current update is the output of isolate.py. Keep the module and archives together. Install.txt covers installation and rollback.

## Rebuild and check

Use Python 3.10 or newer with assertions enabled. From a clean directory containing the unpacked source kit, run the following with the original v4 installer alongside it. An extracted v4 folder also works in place of the input ZIP. The builder checks the three SHA-256 values before writing a separate archive in dist.

```sh
python -m pip install -r requirements.txt
python isolate.py Gigginox-and-Baleful-v3-to-v4.zip
python -m zipfile -e dist/Gigginox-and-Baleful-v4-to-v5.zip Patch
python check_routes.py Gigginox-and-Baleful-v3-to-v4.zip
python checks.py Gigginox-and-Baleful-v3-to-v4.zip
python objectives.py
python battlecheck.py
python swing_test.py
python test_hunt.py
```

An additional simulation requires the unchanged regular quest archive from the merged install. Pass its path to brood_test.py.

```sh
python brood_test.py V4/romfs/nativeNX/loc/arc/quest/q0011162.arc
```

## Quest selection

PreWater normally prefers the posted quest number. For these two hunts the selector uses the live quest when both numbers are present and point to opposite members of the pair. Other posted and empty cases retain prior behavior. The archive request hook normalizes native ID 3 or either existing private request to 0x0C03 for quest 11162 and 0x0D03 for 11163. Other requests chain to the original handler. No global preference or persistent quest flag is added. The native combat class, quest objectives and board data stay intact.

## Resources

Version 4 had 31 different payloads sharing an internal path and type. The builder separates those keys and the associated model, sound and projectile records. It preserves archive order and updates complete embedded paths and the ARCS hash list. Each archive retains 672 records. Motion contents, material data, damage parameters, carve quantities, textures and meshes are preserved. Only names and their internal references change.

The native file handler reads the 1.4 file ID table using the game's relocated base. It matches the path hash and type before looking up a private resource through the resource manager. Unrelated requests and misses continue to the previous handler. Existing PreWater routes stay in the chain. The file table layout and resource manager call follow the supplied PreWater registry notes and port.c.

## Test boundary

Unicorn executes the mod's ARM instructions with synthetic quest objects, a mock manager and simulated game calls. The tests cover stale state, resource keys, control quests, objective credit, G2 listings, records, attack timings, material changes and existing G2 hatch behavior. They do not run Suyu, render a hunt or establish which live sequence caused the original report. The installed v4 overlay and the two original quests are supplied separately.
