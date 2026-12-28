# Gigginox G2 v17

This source kit builds the two-file update for The Creeping Venom on the existing MHGU 1.4 mod. See Install.txt for installation and rollback. The builder reads the existing mod and writes a new folder.

## Rebuild

The release used Python 3.12.14 and zlib 1.3.2. Run with assertions enabled from this extracted source directory. Choose a new output directory.

```sh
python -m pip install -r requirements.txt
python build17.py --v16 /path/to/installed-v16 --out release
```

Alternatively, use the previous v16 update for the module and quest and the v14 update for the two monster archives carried forward in v16. The builder checks all four inputs by SHA-256.

```sh
python build17.py --v16 Gigginox-G2-v15-to-v16.zip --monsters Gigginox-G2-v13-to-v14.zip --out release
```

To run the additional pose checks, extract the update over a separate working copy of the mod. The checks need both the updated Gigginox and existing Giggi archives.

```sh
python -m pip install numpy scipy
python dimensions17.py /path/to/merged-v17
```

## Visual changes

* Disable the five remaining active alpha overlay meshes, switch off their visibility group and keep the solid normal, enraged and wounded surfaces. The three albedo maps use unique private resource names. Every mip level has full opacity. The RGB data, specular and normal maps, UVs, material tracks and attack effects remain intact.
* Both existing quest-specific callbacks enforce full opacity on the two skin materials and the wound material of the living boss. They leave other material buffers alone. The game's ordinary removal of a defeated actor remains available.
* Set the initial head, chest and tail groups explicitly. In v16 the disappearance of an intact group could turn on the corresponding wound. The new selector reads the native damage counters for parts 6, 0 and 7. Each wound appears on the second counted flinch, following this archive's break table. The controller reads the counters without changing damage, break events or rewards. Rage and break state are independent.
* Use a root-centered model visibility sphere of radius 2,816. The former radius was 944.48 with an offset center. The sampled body extends about 2,247 units from the root. The larger sphere leaves room for interpolation. Model scale, collision, animation data and the vertex decoding box stay unchanged.

## Verification

The builder checks archive differences, texture blocks, material bindings and visibility masks, then runs the patched ARM code with Unicorn and simulated game objects. It exercises forced fades, stale masks, every combination of broken parts, missing data, repeated rage cycles, Giggi behavior, objectives and control hunts. The optional numeric pose test evaluates 25,032 animation frames with attached attack props excluded from the body measurement.

The separate release report contains the results from the merged project. Offline tests cannot determine the exact frame where the original issue occurred or verify final rendering in Suyu. No engine-wide rendering changes are included.
