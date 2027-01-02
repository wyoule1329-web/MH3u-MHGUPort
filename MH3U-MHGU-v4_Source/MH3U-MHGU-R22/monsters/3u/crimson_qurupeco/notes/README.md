# Crimson Qurupeco

[![Crimson Qurupeco](../../../../.github/icons/Crimson_Qurupeco.png)](../module/em008_13.py)

| Board | Quest | ID |
| --- | --- | --- |
| Hub G1 | Thunder Without Rain | 11166 |
| Village 7★ | Bye-Bye, Bloom | 752 |
| Hub 4★ | Bye-Bye, Bloom | 10462 |

On [Deserted Island](../../../../maps/3u/deserted_island/notes/README.md), look for Crimson in Area 5 and the roaming Nargacuga in Area 6. A successful wing clap gives a brief spark. Breaking both voltstones leaves a physical strike. The throat sac turns red during inflation.

## Source

- The [actor module](../module/em008_13.py) and [quest builder](../../../../peco/crimson.py) assign MH3U `em051` to GU `em008_13`. The build applies [Nargacuga](../../../../peco/revision12.py), [clap sparks](../../../../peco/revision13.py), [gear textures](../../../../peco/revision14.py), [sac color](../../../../peco/revision15.py) and [neck changes](../../../../peco/revision18.py) in sequence.
- The [hunt selector](../../../../peco/revision19.py) handles consecutive regular and Crimson hunts. [Test both orders](../../../../peco/test_r19.py) without restarting the game.
- [Qurupeco Z and seven weapons](../../../../peco/crimson_gear.py) use items 3322–3325 plus shared items 3317 and 3318. High Rank adds [Qurupeco U](../../../../peco/R22.md).
- Monster List icon 249 uses `cpeco_sd.tex` and `cpeco_hd.tex`. The PNG above is exported from the HD page.

Run `python monsters/3u/crimson_qurupeco/build.py check` from the repository root. Use the [combined build](../../../../notes/r22.md) to keep both hunts and their shared tables in sync.

[Qurupeco](../../qurupeco/notes/README.md) · [MH3U roster](../../README.md)
