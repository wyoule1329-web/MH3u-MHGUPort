# Ashen Lao-Shan Lung

<img src="../../../../.github/icons/Ashen_Lao-Shan_Lung.png" width="96" alt="Ashen Lao-Shan Lung">

The [v4 import](../../../../notes/prewater-v4.md) groups the supplied MHGU variant here. Its original source game is unconfirmed. The [package](../package.toml) uses the GU folder so its provenance stays separate from the MH3U ports.

| Resource | Verified assignment |
| --- | --- |
| [Actor module](../module/em012_01.c) | `em012_01` on quest **11253** with base host 12 and archive ID `0x010c` |
| Hunter’s Notes | Record `0x0c0c`, entry 263 and name index 297 |
| Portrait | Cell 46 in both custom sheets, quest icon 246 and module icon 242 |
| Weapon models | `w02/117`, `w04/052` and `w07/048` |
| Fortress bundles | Each has an ARC, EXT, QDL and seven localized GMDs |

**11253** appears in the unlock list, quest board placement table and hunt record table. **11400** is also present on disk. The supplied module has no corresponding unlock or actor route for that ID. The [project allocation notes](../../../../allocations.toml#L84) record a previous load failure for 11400. Keep the bundle for fidelity and count one routed Ashen hunt until tested in game.

The module extends the active tally after all 16 small Wroggi rows. Its separate Notes and tally terminators prevent the earlier records from hiding the new entry. The [source index](../../../../notes/prewater-em.md) links the other actor modules.

After importing the private ZIP, run the package checks from the repository root.

```sh
python monsters/gu/ashen_lao_shan_lung/build.py --list
python monsters/gu/ashen_lao_shan_lung/build.py check em
python tools/prewater_v4.py --installed
```
