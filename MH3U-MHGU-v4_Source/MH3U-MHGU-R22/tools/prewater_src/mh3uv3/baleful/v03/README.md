# Gigginox pair v3

This source kit builds a two-file visual hotfix for the existing private MHGU mod. The input hashes identify the regular Gigginox archive from v19 retained by v20 and the Baleful Gigginox archive from v2.

## Rebuild

Use Python 3.10 or newer with assertions on. From this directory run the following commands, replacing Original with the path to the working merged mod folder.

```sh
python repair.py Original
python verify.py Original
```

For separate earlier release ZIPs, the equivalent commands are

```sh
python repair.py Gigginox-G2-v18-to-v19.zip --baleful Baleful-Gigginox-v1-to-v2.zip
python verify.py Gigginox-G2-v18-to-v19.zip Baleful-Gigginox-v1-to-v2.zip
```

The standard library suffices for both commands. For optional runtime simulations, put a copy of the installed mod with v3 merged under Patch, including exefs/subsdk1 and both romfs archives. With the separate test dependencies installed, run

```sh
python -m pip install unicorn keystone-engine
python test_hunt.py Patch
python battlecheck.py
```

## Scope

The two material libraries inherited an alternate type 4 additive layer from Khezu. It reads what used to be a vein map and a blending map. In these ports the same texture numbers point to the rage skin and damaged skin. Two of the alternate clips also fade opacity, and all three scroll texture coordinates.

The patch gives type 4 the lit parameters of type 3 while preserving its name, type, memory offsets and original three event names, durations and loop bits. Those events hold the calm map. The private G2N and G2R loops remain selectable by the existing controller at a rage boundary. The ordinary materials, wound map, both skin images and all live model geometry stay unchanged. The installer copies every other compressed archive entry verbatim.

The match to the screenshot is a diagnosis based on the material data and reported timing. The forced-material tests exercise the proposed path. They cannot show which path the game actually ran in the screenshot or reproduce Suyu rendering. No game archives are included in this source kit.
