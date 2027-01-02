# Baleful Gigginox v1 for Gigginox v20

Build tools for a private MHGU 1.4 mod update. See Install.txt for using a built ZIP. This kit contains the changes and test programs. Supply the same base files used for the working v20 release separately. The source ZIP contains no game archives.

## Build

Use a fresh copy of this folder with Python 3.11 or 3.12 and assertions enabled. Put the following inputs alongside the scripts. Folder links are fine.

- `prior/` is a copy of the working v20 install with `exefs/` and `romfs/` directly inside. The v19-to-v20 ZIP on its own only has one file.
- `base/rom.zip` is the supplied Switch RomFS ZIP with `romfs/nativeNX`, 1,849 quest headers, resident.arc and village/common.arc. If using a reduced ZIP, put the original MHGU `arc/enemy/em003_00.arc` at `base/khezu.arc`. The builder extracts it there from a full ZIP when missing.
- `base/v4.zip` is the supplied PreWater v4 install archive.
- `base/Jhen-G4-v6-Update.zip` is the cumulative Jhen G4 v6 release.
- `in/u.wua` is the supplied Wii U MH3U WUA extracted from its enclosing archive.
- The variables GIGGI_ROM, GIGGI_V4, GIGGI_JHEN and GIGGI_WUA may point at the corresponding input files by absolute path.

```sh
python -m pip install -r requirements.txt
python build.py
python combined.py
```

The builder requires a clean output location. Use a new kit folder for a second build. The scratch files under Patch stay local. The deliverables appear in release. Compare individual file hashes in manifest.json when compression varies by platform. Each non-null replaces hash belongs to the required v20 file.

The optional offline guide uses a small CPU renderer and the converted models. Run the following after the build on Linux with a C++ compiler. Node.js is only needed for testing the shopping list.

```sh
g++ -O2 -std=c++17 -fPIC -shared inspector.cpp -o inspector.so
python render.py
python fieldguide.py
node verify_ui.js
```

## Implementation and limits

* Quest 11163 follows quest 11162. The board, game rank and original quest order are checked by executing the mod routines in synthetic ARM memory. Guarded comparison paths accept the host ID 3 and the private ID for the active quest. The private actor uses 0x0D03 and Hunter’s Notes row 169. The reference Gigginox is 0x0C03, row 168.
* The base actor is the v20 conversion. The builder checks corresponding motion and behavior blocks in the supplied MH3U em004 and em052 files, imports em052 normal and enraged textures and sound cues, and keeps the existing GU host AI. The charged sac has its own texture patch. The HUD silhouette comes from v20. Gold and violet distinguish Baleful. The regular quest archive and monster files remain in place.
* Two clutch moves use the bomb motions. Four timelines align the 30-tick discharge with ticks 144 or 160. Existing bomb actions use the native hit windows. The two former hatches request their own timed contact. Baleful skips the hatch controller and uses the ordinary Thin Ice small monster list. The effects and projectiles use GU electric resources. Exact live behavior still depends on the game.
* Gear uses the supplied MH3U models, names and descriptions with GU materials, rig conversions and G2 balancing. The two armor series are 1418 and 1419. Armor progression follows v20 and Khezu X. The four weapons are direct forges with no additional upgrade trees. The light bowgun borrows Thunder Lycan shot data. Weapon stats, skills, drop chances, prices and crafting quantities are balance choices. The item IDs span 3311 through 3315 including scrap.
* The test programs read back archives and tables and exercise the mod’s ARM instructions with simulated engine calls and save memory. They cannot establish frame-perfect behavior, actual UI rendering, co-op synchronization or compatibility with other mods. Play testing in Suyu remains necessary.

## Credits

Built on the supplied PreWater, Jhen and Gigginox port work and MHGU Definitive Edition. See UPSTREAM-CREDITS.md, LICENSE and ref/LICENSE for project credits and GPL terms. The ref folder carries the upstream model and texture tools. Game data is supplied separately.
