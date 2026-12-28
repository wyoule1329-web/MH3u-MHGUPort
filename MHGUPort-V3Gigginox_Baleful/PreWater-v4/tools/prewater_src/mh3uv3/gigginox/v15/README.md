# Gigginox G2 v15

This source kit builds a two-file update for the existing MHGU 1.4 mod. See Install.txt for installation and rollback. The build never edits the input.

## Build and verify

The release used Python 3.12.14 and zlib 1.3.2. Run with assertions enabled in the extracted source folder. The output directory should be new.

```sh
python -m pip install -r requirements.txt
python build15.py --v14 /path/to/installed-v14 --out release
```

The previous release ZIPs can also supply the inputs. The G2 quest archive last changed in v4. The v14 update supplies the module and both monster archives. The builder verifies all four by SHA-256.

```sh
python build15.py --v14 Gigginox-G2-v13-to-v14.zip --quest Gigginox-G2-v3-to-v4.zip --out release
```

Optional geometric checks need NumPy and SciPy and a merged mod directory containing the v14 monster archives.

```sh
python -m pip install numpy scipy
python dimensions15.py /path/to/installed-v14
```

## How hatching works

The boss animation contains three temporary meshes. Their last visible frames are 187 and 229 in motions 0x20c and 0x401. The v14 pack request never produced persistent hatchlings in play. The v15 controller bypasses that request.

The only quest resource edited is the small monster set list in q0011162.arc. Its original 16 entries stay in place. Three extra 0x102c entries in each of areas 2 through 6 use the same host and initial mode as the existing area 6 Giggi. The quest loader can create them as independent small monsters. The mod identifies the extras by their unique starting coordinates or their group bytes 7 through 9. The two original area 6 Giggi and the one in area 5 have different coordinates and groups.

The waiting actors occupy real monster slots. Before release their action dispatch is skipped, velocity is cleared, model scale is reduced and their position is held below the floor at Y = -600. At the hatch the controller grants one release per path for 120 boss updates. This handles both small-first and boss-first update order. The sampled frames 177 and 219 coincide with the three measured landing positions. The engine frame-crossing check provides a second trigger. Poison bomb motions do not arm the release.

The controller restores v14 scale and uses v14's yaw and floor probe to place each Giggi once. A failed probe restores its quest ground placement. Each released Giggi resumes normal action dispatch. Subsequent moves cannot recall a living one. Observed deaths retire the corresponding entry. The quest system controls fresh spawns. The release state resets on objective initialization and uses no save fields. Original boss and small monster archives, the IPS and all equipment tables remain unchanged.

## Limits of verification

Unicorn executes the assembled mod code against synthetic monster records, an emulated slot list and simulated game APIs. The tests read the new set entries back from the packaged ARC. They reject any call to the old pack spawner. They verify dispatch branches, position, damage retention, objective resets, unrelated quests and preservation of the visibility, rage and carve changes.

The tests do not run MHGU. In particular, the game must load and retain the extra residents until the hatch. Native culling, slot pressure, targeting, multiplayer and actual combat need a live check. There are up to three concurrent hatchlings per area in addition to normal wildlife. The mod does not force instant replacements or keep monsters loaded after an area unload.
