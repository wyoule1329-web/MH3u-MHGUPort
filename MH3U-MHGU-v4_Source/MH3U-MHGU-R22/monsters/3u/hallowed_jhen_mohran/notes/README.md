# Hallowed Jhen Mohran

<img src="../../../../.github/icons/Hallowed_Jhen_Mohran.png" alt="Hallowed Jhen Mohran" width="144">

**Festival on the Sea of Sand** is a 35-minute G4 siege, quest 11161. The [night stage](../../../../maps/3u/great_desert_night/notes/README.md), boulder, wakes and dust are selected for this quest. The siege uses the same host as [regular Jhen](../../jhen_mohran/notes/README.md).

| Resource | Assignment |
| --- | --- |
| Source and runtime archive | MH3U `em085` to `em092_13` |
| Hunter’s Notes and record | 167 and `0x0D5C` |
| Logical portrait and physical cell | 245 and 197 |
| Additional materials | 3300–3303 |
| Armor series and models | 1414–1415 and 561–562 |
| Equipment | 10 armor pieces, two sword and shields sharing one model, and one heavy bowgun |

Use the [coordinated build](../../../../notes/prewater-jhen.md). Test a new size record on the results screen and check that the next regular Jhen or Dah’ren hunt has the correct portrait, tally and daytime effects.

## V3 actor module

[`em092_13.c`](../module/em092_13.c) · Night stage selection and siege result portraits

Run `python monsters/3u/hallowed_jhen_mohran/build.py em` from the project root to compile and check this actor. See [all five module builds](../../../../notes/prewater-em.md#build-and-verify-mh3uv3) for the combined check.
