# Qurupeco

[![Qurupeco](../../../../.github/icons/Qurupeco.png)](../module/em008_12.py)

| Board | Quest | ID |
| --- | --- | --- |
| Hub G1 | A Voice in the Sand | 11165 |
| Village 7★ | Noisy Neighbor | 751 |
| Hub 4★ | Noisy Neighbor | 10461 |

Start the G1 hunt in [Sandy Plains](../../../../maps/3u/sandy_plains/notes/README.md) Area 6. Rathian roams from Area 3. Only Qurupeco is the hunt target. Interrupt the long call to prevent a request for Rathian. Breaking both flints weakens the clap. The spit drains stamina.

## Source

- The [actor module](../module/em008_12.py) builds the ARM hooks for GU `em008_12` from MH3U `em003`. The [motion map](../../../../peco/flight.py), [command choices](../../../../peco/choices.py), [mesh and contacts](../../../../peco/bird.py) and [calls](../../../../peco/calls_r8.py) cover the base hunt. Later stages apply the [neck correction](../../../../peco/revision18.py) and [variant selection](../../../../peco/revision19.py).
- [Qurupeco X and seven weapons](../../../../peco/equipment.py) use items 3316–3321. [Qurupeco S](../../../../peco/hr_gear.py) uses the Kut-Ku S defense curve. The [armor guide](../../../../peco/R22.md) lists both classes and upgrade limits.
- Monster List icon 248 uses the `peco_sd.tex` and `peco_hd.tex` pages. The PNG above is exported from the HD page.

Run `python monsters/3u/qurupeco/build.py check` from the repository root. The [combined build](../../../../notes/r22.md) writes both birds to the same executable module and tables.

[Crimson Qurupeco](../../crimson_qurupeco/notes/README.md) · [MH3U roster](../../README.md)
