# NoSwim release comparison

The supplied `MHGU Definitive Edition-MH3u NoSwim.zip` contains 5,471 non-directory entries. The installed root is `MHGU Definitive Edition-MH3u NoSwim`. Its Drive SHA-256 is `439a47014bd379ef3f2b53680f38c9d2f2f52992ec4b33d9f51f6b21999e679d`.

The ZIP central directory was checked by relative path, uncompressed size and CRC-32. Each of the 5,471 entries matched a local release member, including all 29 files of Sandy Hunts V2. This comparison establishes matching inventory and CRCs. Only the three update ZIPs were rebuilt and compared byte for byte. The full 2.34 GB installation was not rebuilt. In-game rendering and behavior were outside these checks.

## Files to preserve when reproducing the uploaded installation

The latest overlays alone do not describe everything in this particular ZIP. The following files match earlier versions.

| Relative path | Matching release |
| --- | --- |
| `romfs/nativeNX/arc/stage/m41d/a06.arc` | `SandyPlainsV5.zip` |
| `romfs/nativeNX/arc/stage/m41d/a07.arc` | `SandyPlainsV5.zip` |
| `romfs/nativeNX/arc/stage/m41d/a08.arc` | `SandyPlainsV5.zip` |
| `romfs/nativeNX/loc/arc/quest/q0011369.arc` | `Lucent-v3/build/MH3U-Port-Lucent-v3.zip` |
| `romfs/nativeNX/loc/quest/questData/questData_0011369.ext` | `Lucent-v3/build/MH3U-Port-Lucent-v3.zip` |
| `romfs/nativeNX/loc/quest/questLink/questLink_0011158.qdl` | `sources/MHGU Definitive Edition-MH3uPort.zip` |
| `romfs/nativeNX/loc/quest/questLink/questLink_0011369.qdl` | `Lucent-v3/build/MH3U-Port-Lucent-v3.zip` |

The three m41d rooms are present in Sandy Plains V5. The four quest entries above differ from the later Lucent V5 base. Use the versions listed for a faithful comparison with the uploaded copy.

[offline/release.json](offline/release.json) lists each file as an array of byte count, decimal CRC-32 and zero-based index into the packages array. A matching package shows where a copy was found. It does not identify the author or necessarily the first release.

## Rebuilt updates

| Original output | SHA-256 |
| --- | --- |
| `SandyHunts-V2-1-Core.zip` | `d5a6de9d23fca1778949e289bbf1bf84ba7d1e6b261b334ad6b7a56ffa870b63` |
| `SandyHunts-V2-2-Sandy-Plains.zip` | `3a3e2f98b8a8e8d01c42aca58ce28d04ef9b020910770f7c89112e0982fb3c3a` |
| `SandyHunts-V2-3-Rust.zip` | `cf23878539fa89513a6f79663756c6c13d161923871e7dda739524b145a1e123` |

The runner executes the original quest ordering, smithy, creature routing, movement and model checks. ARM behavior is simulated with Unicorn and stand-ins for game calls. A fresh offline run with the 31 verified inputs reproduced all three SHA-256 values.
