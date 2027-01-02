# MH3uV3 source index

[Installation and release checks](../../../notes/mh3uv3.md) · [Jhen G4 base](../../../notes/prewater-jhen.md) · [License](../../../LICENSE) · [Credits](../../../CREDITS.md)

The 38 stages below follow the Jhen G4 V6 build in release order. Their local version numbers restart with Baleful Gigginox. **MH3uV3** is the distribution name. The older [PreWater v3](../../../notes/prewater-v3.md) build tools describe an earlier milestone.

[Monster packages](../../../monsters/3u/README.md) · [Gigginox](../../../monsters/3u/gigginox/notes/README.md) · [Giggi](../../../monsters/3u/giggi/notes/README.md) · [Baleful Gigginox](../../../monsters/3u/baleful_gigginox/notes/README.md)

| Stage | Start here | Changes |
| --- | --- | --- |
| Gigginox v1–20 | [First build](gigginox/v01/README.md) · [Giggi](gigginox/v04/README.md) · [Hatching](gigginox/v16/README.md) · [Armor](gigginox/v20/README.md) | The Creeping Venom, monster behavior, venom, rage, parts, equipment and loading |
| Baleful v1–6 | [First build](baleful/v01/README.md) · [Quest selection](baleful/v05/README.md) · [Armor](baleful/v06/README.md) | Static in the Tundra, electric effects, monster selection and armor materials |
| Equipment v7–10 | [Lucent and Glacial](gear/v07/README.md) · [Helmet](gear/v08/README.md) · [Save preview](gear/v09/README.md) · [Sand Barioth and Jhen](gear/v10/README.md) | Models, headgear visibility, save selection and bow textures |
| Palico v11 | [Reward tables](palico/v11/README.md) | Subspecies materials and Green Nargacuga rewards |
| Tundra v12–17 | [Transitions](tundra/v12/README.md) · [Exits](tundra/v13/README.md) · [Terrain](tundra/v14/README.md) · [Ledge](tundra/v15/README.md) · [Snow](tundra/v16/README.md) · [Scenery](tundra/v17/README.md) | Passage locations, Area 7, lighting and background repairs |
| Hunts v18 | [Builder](hunts/v18/README.md) · [Test report](hunts/v18/Verification.txt) | White Squall in G3, Giggi placements and Green Nargacuga's overhead flicks |

## Working with a stage

Start with the [Jhen source guide](../../../notes/prewater-jhen.md). Each numbered folder contains its own builder, reference material and instructions. Copy the stage to a clean working directory outside this checkout. Supply its specified earlier build and local game inputs. Some tools expect the preceding merged mod while others accept a particular patch archive. Keep the numbered source folders separate so each builder imports its matching helper modules.

Build the save preview object from the included C source before using the v9 gear builder. Release packages, converted assets, local dumps and compiled objects stay outside this source tree. Historical install references describe the individual stages. Players installing V3 can use the full download directly.

From the source root, check the index and run the game-free tests.

```sh
python tools/release.py prewater mh3uv3 catalog
python tools/test_prewater_mh3uv3.py
python tools/test_prewater_jhen.py
```

[release.json](release.json) lists the stages in order and identifies which one supplied each final changed file. The archive size and digest come from the Drive file metadata. The update hashes were computed from the final patch entries and their sizes and CRCs were matched to the V3 ZIP directory.
