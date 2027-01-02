# PreWater Phase 2d

This page describes a historical update. Use the [Phase 2e guide](../../../notes/prewater-v3.md) for the current installation and the combined rebuild.

Use this incremental update with the working MHGU Definitive Edition–MH3u NoSwim installation with Phase 2c already applied.

## Install

Close the game and back up the active mod outside your mods directory. Extract all five numbered ZIPs together. Merge the included exefs and romfs into your existing mod folder, replacing the 16 matching files. Leave the existing IPS and other files in place. Restart the game. To roll back, restore all 16 files together from your backup. Manifest.json lists their old and new SHA-256 digests.

- Part 1 contains the shared code for both reward changes, the Area 4 startup switch, Green Nargacuga and its quest.
- Part 2 contains Rust Duramboros and its quest.
- Part 3 contains Sand Barioth.
- Part 4 contains the Sandy Plains object list, collisions, Area 4 scenery and its sky.
- Part 5 contains the brighter sky for the other outdoor areas and camp.

## Changes and limits

Green Nargacuga uses the supplied MHGU Nargacuga's standard projectile assets and original load order, with a green quill texture. Stock release requests have priority. The custom hunt still needs its existing fallback for motions that produce no native shot. The fallback uses the earlier working tail release and direction correction, with three shots normally and five in rage. The native hit data is retained. Lucent has its own shot resources.

For Rust Duramboros and Green Nargacuga, the G-rank body, tail, shiny, mining where applicable, capture, part and quest reward rolls now use their own items. The only shared exceptions are Duram Sacrum and Narga Medulla respectively. Generic tears were replaced too. Roll probabilities and quantities are retained. The smithy recipes are unchanged, so any ordinary monster materials that a recipe calls for can still be earned from the ordinary monster.

Sand Barioth's two hind legs and shadow use the matching stock rig's rest pose and weights. The repair keeps the Sand palette and fills in dark texture regions under the leg UVs. Both shell families have neutral hit properties in the standard and custom records. The attack effects use warm dust through the final particles.

Sandy Plains has a brighter daytime sky between the last two builds. Camp and outdoor areas 1–4 and 8–10 are affected. No new moving haze was introduced. Three Area 4 props now have separate damage controls, shadows and removable player and projectile collision. The original floor and Area 8 mounds are retained. Each Area 4 prop uses 100 durability, chosen to match the working Area 8 objects.

## Verification

The tests run offline, including ARM code in Unicorn with simulated game services. No live MHGU rendering or gameplay was available. The most useful live checks are Green's overhead release, Sand Barioth's feet during landings and the final frames of jump, tornado and sweep, plus breaking each Area 4 prop and walking through the cleared space.

## Rebuild

Use Python 3.12 with assertions enabled. From the extracted source directory run the following commands.

```sh
python -m pip install -r requirements.txt
python rebuild.py /path/to/PreWater-v3 /path/to/Phase2c-mod-backup /path/to/gu/nativeNX /path/to/mh3u /path/to/new-output
```

The project root must contain the PreWater-v3 tools and allocation files. The mod backup contains the merged exefs and romfs with Phase 2c installed. The GU reference root supplies arc/enemy/em037_00.arc and arc/enemy/em042_00.arc. The MH3U root supplies arc/stage/m02/m02.arc and arc/stage/m02/m02a04.arc. The output path must be new. The builder checks input digests and writes separate overlays. The source bundle includes prior helpers and manifests without game archives.
