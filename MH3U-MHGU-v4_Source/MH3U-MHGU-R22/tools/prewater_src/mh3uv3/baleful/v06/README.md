# Gigginox and Baleful armor v6

This source kit rebuilds the update from the merged v5 installation. No game assets are included. Use Python 3.10 or later with assertions enabled. The builder only requires the standard library. The destination is a separate dist folder.

```sh
python gear6.py V5
```

For a split input, replace V5 with the two original releases in this order.

```sh
python gear6.py Gigginox-G2-v3-for-Jhen-v6.zip Baleful-Gigginox-G2-v1-for-v20.zip
```

The verification and rendering scripts accept the same arguments. NumPy is required for verification. Pillow and DejaVu Sans are used by the preview. Set the GIGGI_WUA environment variable to the local MH3U Wii U WUA file and install zstandard for the additional source check.

```sh
python -m pip install numpy Pillow zstandard
python verify6.py V5
python preview.py V5
```

## Material correction

MH3U uses the alpha channel of the base texture on these surfaces for gloss. In the original Wii U material list, word 7 bit 3 is clear for both environment materials. Both surfaces were mapped to the same GU material with an alpha test and FTransparencyAlpha. The result depends on the gloss values, including the large missing areas on the boots.

The patch uses the solid environment settings present on the unaffected GU materials. It clears the cutout flag and reference, preserves the depth bias, and sets the two shader selectors at parameters 8 and 13. Only those three words in each affected material can change. Dye and intentional cutout materials stay separate. The builder refuses unfamiliar archive hashes.

The verifier reads the packaged files again, checks the resource list and material names, and compares every other payload byte for byte. With GIGGI_WUA set it also reads the original mesh material names and flags, checks the affected set and compares the base texture pixels. The comparison renderer is an orthographic diagnostic using the exported meshes and texture coordinates. Its approximate lighting, alpha testing and camera differ from Suyu.

The ARC, texture and model utilities derive from the supplied PreWater project. See LICENSE and UPSTREAM-CREDITS.md.
