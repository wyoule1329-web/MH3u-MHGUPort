# Input files for the Sandy Hunts V2 patch

Use the paths shown below relative to the directory containing sourcekit.py. Keep each ZIP intact. Put extracted Wii U and Switch files at their corresponding paths. Use the matching revision of each input. A re-zipped mod can have the same members and a different SHA-256 digest.

Run `python sourcekit.py inputs` to check everything before building. The runner reads 31 external files. It does not need a Drive login or the complete Wii U archive. The full checksum list is in [offline/inputs.json](offline/inputs.json).

## Earlier project releases

| Relative path | Bytes |
| --- | ---: |
| `CampReturns-V5.zip` | 48,528,926 |
| `CoastalVolcanoV7.zip` | 54,757,536 |
| `Lucent-v5/build/MH3U-Port-Lucent-v5.zip` | 2,135,789,149 |
| `SandyHunts-1-Core.zip` | 1,021,205 |
| `SandyHunts-2-Great-Baggi.zip` | 9,740,131 |
| `SandyHunts-3-Great-Wroggi.zip` | 10,340,342 |
| `SandyHunts-4-Rust.zip` | 14,640,911 |
| `SandyHunts-5-Sand.zip` | 15,534,802 |
| `SandyHunts-6-Equipment.zip` | 2,173,316 |
| `SandyPlainsV8.zip` | 43,083,387 |
| `SteelGreen-1-Core.zip` | 979,216 |
| `SteelGreen-2-Steel-Uragaan.zip` | 15,803,629 |
| `SteelGreen-3-Green-Nargacuga.zip` | 13,053,423 |
| `SteelGreen-4-Equipment.zip` | 2,781,327 |
| `SteelGreen-V2-Update.zip` | 708,164 |
| `SteelGreen-V3-1-Core.zip` | 701,487 |
| `SteelGreen-V3-2-Steel.zip` | 15,807,615 |
| `SteelGreen-V3-3-Green.zip` | 13,055,242 |
| `VenomHuntsV3.zip` | 47,917,760 |
| `VenomHuntsV4-Update.zip` | 27,786,149 |

## Extracted game reference files

| Relative path | Bytes |
| --- | ---: |
| `scratch/3u/arc/ID/ID_res_eng.arc` | 1,782,947 |
| `scratch/3u/arc/ID/ID_res_fre.arc` | 1,773,826 |
| `scratch/3u/arc/ID/ID_res_ger.arc` | 1,781,670 |
| `scratch/3u/arc/ID/ID_res_ita.arc` | 1,771,283 |
| `scratch/3u/arc/ID/ID_res_spa.arc` | 1,769,426 |
| `scratch/3u/arc/enemy/em073.arc` | 5,113,465 |
| `scratch/3u/arc/stage/m02/m02.arc` | 1,943,354 |
| `scratch/gu/nativeNX/arc/enemy/em055_00.arc` | 15,381,060 |
| `scratch/gu/nativeNX/arc/facility/blacksmith.arc` | 268,007 |
| `scratch/gu/nativeNX/eng/arc/resident_eng.arc` | 1,847,572 |
| `scratch/gu/nativeNX/loc/arc/resident.arc` | 15,895,979 |

The earlier map, equipment and monster generators also use other assets. Consult their version-specific build notes when rebuilding those earlier stages.
