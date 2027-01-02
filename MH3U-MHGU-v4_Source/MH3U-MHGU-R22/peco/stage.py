"""Read all twelve daytime area archives from the delivered mod and check map texture references."""

from scan import *
import check, mrl, numpy as np
from build import DEST


def test_map():
    check.prepare()
    text_count = material_count = models = 0
    with zipfile.ZipFile(DEST / "MHGU-V3-Qurupeco-G1.zip") as z:
        for i in range(12):
            path = f"arc/stage/m40d/a{i:02}.arc"
            blob = z.read("MHGU-V3-Qurupeco-G1/" + NX + path)
            assert blob == mod(path)
            rows = readarc(blob)[1]
            texs = {key: d for key, t, d in rows if t == T}
            libraries = {key: mrl.read(d) for key, t, d in rows if t == L}
            meshes = {key: tm.parse(d) for key, t, d in rows if t == M}
            assert meshes.keys() == libraries.keys()
            for k, lib in libraries.items():
                for typ, name in lib["textures"]:
                    assert not name or (name in texs and typ == T)
                valid = {m["name"] for m in lib["mats"]}
                assert all(
                    mrl.name_hash(s) in valid for s in meshes[k]["material_names"]
                )
                for m in lib["mats"]:
                    for name, kind, idx in m["params"]:
                        if kind == 3 and idx:
                            assert (
                                idx <= len(lib["textures"])
                                and lib["textures"][idx - 1][1] in texs
                            )
                material_count += len(valid)
            for key, data in texs.items():
                image = tex.decode(data)
                assert (
                    image.ndim == 3
                    and image.shape[0] * image.shape[1] > 0
                    and np.isfinite(image).all()
                )
            text_count += len(texs)
            models += len(meshes)
    print(
        "PASS all 12 Sandy Plains areas in merged V3,",
        models,
        "models,",
        material_count,
        "materials,",
        text_count,
        "textures decoded, no unresolved texture paths",
    )


if __name__ == "__main__":
    test_map()
