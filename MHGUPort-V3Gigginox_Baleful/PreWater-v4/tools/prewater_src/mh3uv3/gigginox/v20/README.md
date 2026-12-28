# Gigginox G2 v20

This update uses standard G-rank Khezu X as the defense and rarity reference for Gigginox X. See Install.txt for setup and rollback. The build uses only the Python standard library, tested on Python 3.12.14. Run with assertions enabled.

## Rebuild

Use a new output directory and the working v19 mod folder.

```sh
python build20.py --base /path/to/v19 --out release
```

The builder also accepts the matching tundra.bin or the v3-to-v4 ZIP that last updated this file. It checks the SHA-256 of the input before making a new ZIP. The complete mod should already be at v19 before installation.

## Compare with MHGU

Extract the new overlay onto a separate copy of v19. The optional comparison uses your extracted GU reference tables. The GU folder must have table/armorSeriesData.asd, table/armorBuildData.abd, table/armorProcessA00.apd, eng/table/armorSeriesData_eng.gmd and eng/table/itemData_eng.gmd.

```sh
python compare20.py --gu /path/to/gu --v19 /path/to/v19 --v20 /path/to/merged-v20
```

The builder copies the five numerical fields for rarity, regular level cap, extra levels, defense and growth index from the recorded values for series 853 and 854. It applies them to series 1416 and 1417. The comparison script reads those fields directly from your game tables and checks all ten pieces. No series or model IDs move.

Khezu X has six upgrades after forging. Gigginox X had five. The new final upgrade uses the same sphere and quantity as Khezu X, with one Fearsome Maw as the Gigginox material. All earlier recipes stay unchanged. Following the added record, the builder updates section offsets and checks the decoded tables, including unchanged weapon and text data.
