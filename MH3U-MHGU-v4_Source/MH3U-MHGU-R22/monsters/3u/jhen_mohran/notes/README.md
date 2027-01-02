# Jhen Mohran

<img src="../../../../.github/icons/Jhen_Mohran.png" alt="Jhen Mohran" width="144">

**Rumble in the Great Desert** is a 35-minute G4 daytime siege, quest 11160. It uses Dah’ren quest 11150 as a template. The siege uses the daytime stage and the shared ship mechanics. The original Dah’ren archive remains in place.

| Resource | Assignment |
| --- | --- |
| Source and runtime archive | MH3U `em025` to `em092_12` |
| Hunter’s Notes and record | 166 and `0x0C5C` |
| Portrait | 216 |
| Materials | 3292–3299 |
| Armor series and models | 1412–1413 and 559–560 |
| Equipment | 10 armor pieces and seven weapons |

The [shared build](../../../../notes/prewater-jhen.md) also produces Hallowed Jhen, the night stage and all table updates. Use `python monsters/3u/jhen_mohran/build.py --list` from the repository root to see the available commands.

Check that both head states support the hunter at the crown, the eight mining outcrops meet the back and the daytime Delex effects stay warm after a nighttime quest.

## V3 actor module

[`em092_12.c`](../module/em092_12.c) · Siege routing, deck selection and name lookup

Run `python monsters/3u/jhen_mohran/build.py em` from the project root to compile and check this actor. See [all five module builds](../../../../notes/prewater-em.md#build-and-verify-mh3uv3) for the combined check.
