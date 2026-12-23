# Attribution and external dependencies

Monster Hunter and its original game resources belong to Capcom. The source archive covers work on the supplied port. It excludes game dumps, original developer source code, saved games and account credentials.

- [MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition/tree/f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254) by Scrimas and contributors. The reference checkout was at commit `f7ba60e8f23d2d4eab4ffa134a590ba03c5b2254`. The existing project includes tools derived from this project, including archive, model and texture utilities. The complete upstream checkout is separate. For exploratory scripts expecting it, use `scratch/de`.
- [GTX-Extractor](https://github.com/aboood40091/GTX-Extractor/tree/b3c79c189c19e5e627b82fec6e121750e0ce84e4) by AboodXD provided the address library. The reference location for historical scripts is `scratch/gx`.
- The GPLv3 license text accompanying the existing tools is retained in their source folders. See [Venom4/src/LICENSE](Venom4/src/LICENSE) and the attribution sections of the original build notes.
- [ZArchive](https://github.com/Exzap/ZArchive/tree/965b66c8d67b6b7e30fd63b3b75aa91a99ff303b) was used by `scratch/wua.cpp` to read local Wii U archives. Build it against ZArchive if recreating that extraction workflow. V2 accepts the extracted files directly.
- Python package versions for V2 are in `requirements.txt`. Earlier stages have their own dependency lists. Optional development tools used by some experiments include Requests, Matplotlib, Playwright and py7zr. Some visual checks need a working EGL setup, browser or fonts.

This source bundle does not change the terms of any upstream project.
