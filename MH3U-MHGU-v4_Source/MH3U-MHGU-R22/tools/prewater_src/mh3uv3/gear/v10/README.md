# MHGU gear v10

Rebuild the patch and rollback with Python 3.9 or later. The builder uses
the standard library. Give it the merged v9 mod directory containing romfs.

    python gear10.py "/path/to/v9" --out dist

The v9 rollback ZIP also works as the complete input for these five assets.
To rebuild from separate layers, list them oldest to newest. The builder
looks up each file by its RomFS path and checks the expected SHA-256 before
changing anything. Output is two ZIP files. Only install the forward update.

## What changes

The helm and cap archives retain their models, textures and materials.
Each visibility table contains 32 sets of flags. The player hair groups
are cleared for the four Sand Barioth headpieces. Only the closed male
helm uses the full face and scalp coverage of GU male 342 and 343.

The v9 bow carried the MH3U level-zero BC2 blocks in a BC3 container.
The encoder reads the original four-bit alpha samples, selects BC3
palettes that keep each sample on the intended side of the cutout
threshold, and regenerates the seven smaller alpha maps and the grayscale
companion. Existing RGB blocks and the material threshold are preserved.
The encoding applies only to this exact source archive.

The builder checks the ARC directories, resource changes and every
cutout decision. Verification.txt records additional source comparisons
and offline rendering checks. The supplementary rendering environment
and game assets are not included in this builder.
