# Lucent v4 asset update

Use Python 3.12 with the pinned requirements and assertions enabled. Run the following from the tools directory. The v3 input must be the full release, verified by SHA-256 in make4.py. Choose a fresh output directory.

```sh
python -m pip install -r requirements.txt
python -u make4.py /path/to/MH3U-Port-Lucent-v3.zip /path/to/nativeNX /path/to/nativeCafe /path/to/output
```

The extracted game inputs are `arc/enemy/em037_00.arc` from MHGU nativeNX, and `arc/stage/m25/m25a00.arc` and `arc/stage/m25/m25a01.arc` from MH3U nativeCafe. The optional offline guide uses the full v4 build and the same three original GU table archives as v3, namely `loc/arc/resident.arc`, `eng/arc/resident_eng.arc` and `arc/facility/blacksmith.arc`. Supply four PNG previews to regenerate it.

```sh
python guide.py /path/to/output /path/to/nativeNX camp.png arena.png tail-before.png tail-after.png
```

## Scope

The overlay replaces four archives inside nativeNX. Existing weapons, armor, item tables, quests, executable patches and save IDs stay unchanged.

- repair.py fills the previously black UV region for GU tail group 16 with GU's worn scale texture, color matched against group 15's Lucent scales. The original alpha, base-level BC blocks outside the island, combat and detached model are preserved. The lower texture levels are refiltered.
- The arena retains the Wii U battleground and arches. A continuous inward-facing dome in both areas combines the source stars, nebula and moon. The separate sky cards are removed. The original mist now uses the variation in the first source channel and GU alpha blending. A second feathered ground layer scrolls at a different rate.
- The starting area uses the v3 Wii U terrace, with GU camp meshes from the supplied project's m32d archive. The bed, blue supply chest and red delivery chest have matching area points. They use the GU camp point records, translated to fit the west side of the terrace. The spawn faces the camp. The overlay adds collision around the chests and the sides and rear of the tent. The route to the arena and arena collision are unchanged.
- test4.py verifies the new surfaces, tail UV samples, animation references, collision tables, access to interaction points, spawn and exit, and preservation of other resources. make4.py compares the complete archive with the original and overlay, and verifies the reverse patch. The checks cannot establish in-game prompts, animation playback, camera behavior or final lighting. The guide images are offline renders.

Earlier helpers are included as dependencies. The entry point for the mod update is make4.py. The user's original game and mod archives remain external inputs.

## Attribution

MHGU Definitive Edition is by Scrimas and contributors. The project retains its original credits and license. The included emc.py, mod.py, sbc.py, tex.py and arcpack.py come from [MHGU Definitive Edition v6.0.1](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/v6.0.1/tools), commit f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254. The project module and tools informed the stage, item bounds and forge table layouts. The included addrlib.py comes from [GTX-Extractor by AboodXD](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4/addrlib). The tools are provided under GPLv3 with the included LICENSE. Input game materials remain the property of their respective owners.
