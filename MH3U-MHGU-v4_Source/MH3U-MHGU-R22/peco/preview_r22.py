"""Offline headgear comparisons with a GU face, hair and the matching chest piece.

The preview reads the hairstyle masks in the packaged XFS and approximates
the visible face groups at rest. Facial animation and dyes are not simulated.
"""

import zipfile
from functools import lru_cache

import armor_r22 as r
import check
import models
import numpy as np
import nxmodel
import preview
from PIL import Image, ImageDraw
from preview import DARK, GOLD, GRAY, GREEN, LIGHT, label
from scan import NX, M, T, gu, one, readarc, tex, tm


@lru_cache(None)
def native(ge, kind, number):
    rows = readarc(gu(f"arc/player/com/{ge}/{ge}_{kind}{number:03}.arc"))[1]
    v = tm.parse(one(rows, M))
    t = models.regear.transforms(v) @ np.array(v["invbind"]).reshape(
        -1, 4, 4
    ).transpose(0, 2, 1)
    images = {
        k.split(chr(92))[-1]: tex.decode(d)
        for k, tp, d in rows
        if tp == T and "make" not in k
    }
    result = []
    for s in v["mesh_list"]:
        if s["group"] >= 10 or s["drawMode"] < 10000:
            continue
        size = s["stride"]
        buf = np.frombuffer(
            v["vb"],
            "u1",
            size * s["numVertices"],
            s["streamOff"] + size * s["vertexStart"],
        ).reshape(-1, size)
        pts = buf[:, :6].copy().view("<i2") / 32767
        pos = pts @ t[0, :3, :3].T + t[0, :3, 3]
        key = ge + "_" + kind + f"{number:03}_BM"
        eye = "eye_" in v["material_names"][s["material"]]
        if eye:
            key = ge + "_eye_BM"
        img = (
            images[key].copy() if key in images else next(iter(images.values())).copy()
        )
        if kind == "hair":
            img[:, :, :3] = img[:, :, :3] * np.array([0.91, 0.57, 0.33])
        off = 16 if s["weights"] == 1 else 20
        uv = buf[:, off : off + 4].copy().view("<f2").astype(float)
        normal = buf[:, 8:11].copy().view("i1") / 127
        idx = (
            np.array(
                list(
                    nxmodel.model.strip_triangles(
                        v["ib"], s["indexStart"], s["numIndices"]
                    )
                )
            )
            - s["vertexStart"]
        )
        if idx.size:
            result.append(
                (
                    s["group"],
                    np.column_stack([pos, uv, normal])[idx.ravel()].astype("f"),
                    np.ascontiguousarray(img),
                    100 if kind == "hair" else 0,
                )
            )
    return result


def shapes(ge, rows, hair, face, style=0, model=0):
    _, v, img = next(check.materials(rows))
    data = preview.gearshape(v, img)
    for kind, num, bits in [("face", model, face >> 9), ("hair", style, hair)]:
        if bits:
            for group, pts, tx, a in native(ge, kind, num):
                if bits & (1 << group):
                    data.append((pts.copy(), tx, a))
    return data


def crop(z, ge, n, style, angle, size):
    head = readarc(z.read(NX + r.helmet(ge, n)))[1]
    torso = readarc(z.read(NX + models.armor(ge, n, "body")))[1]
    _, v, img = next(check.materials(torso))
    hair, face = r.masks(one(head, r.XFS))[style]
    scene = shapes(ge, head, hair, face, style) + preview.gearshape(v, img)
    bounds = np.array([[-23, -80, -20], [23, -34, 20]])
    return preview.shot(scene, size, size, (angle, -3, 0), bounds).resize(
        (size, size), Image.Resampling.LANCZOS
    )


def sheet(a, b, compare=False):
    size, margin, top = (258, 300, 186) if compare else (192, 288, 188)
    width = margin + size * (4 if compare else 8) + 38
    examples = [
        ("Gigginox S", "Male   /   Helm", 284, "m"),
        ("Gigginox U", "Female   /   Cap", 289, "f"),
        ("Lagiacrus U", "Male   /   Helm", 296, "m"),
        ("Lagiacrus U", "Male   /   Cap", 297, "m"),
    ]
    rows = examples if compare else r.HUNTS
    height = top + len(rows) * (size + 8) + 65
    im = Image.new("RGB", (width, height), LIGHT)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, width, 120), fill=DARK)
    label(im, 36, 32, "MH3U    /    HIGH RANK     •     R22", 18, GOLD)
    label(
        im,
        34,
        81,
        "Helmet fit" if compare else "High Rank headgear",
        40,
        LIGHT,
        serif=True,
    )
    label(
        im,
        width - 38,
        79,
        "Gigginox   /   Ivory Lagiacrus" if compare else "12 hunts    /    48 models",
        23,
        LIGHT,
        False,
        "rm",
    )
    labels = (
        ["R21   /   Front", "R22   /   Front", "R21   /   Side", "R22   /   Side"]
        if compare
        else [
            "Blademaster   /   Male",
            "Blademaster   /   Female",
            "Gunner   /   Male",
            "Gunner   /   Female",
        ]
    )
    for i, l in enumerate(labels):
        label(
            im,
            margin + (i + 0.5) * (size if compare else 2 * size),
            154,
            l,
            21,
            GREEN,
            True,
            "mm",
        )
    for j, row in enumerate(rows):
        y = top + j * (size + 8)
        draw.line((34, y - 4, width - 38, y - 4), GRAY, 2)
        if compare:
            title, sub, n, ge = row
            tiles = [(z, ge, n, angle) for angle in (-11, 88) for z in (a, b)]
        else:
            title = row.name
            sub = "Defense  ·  " + r.BASE[row.slot][1].replace(" (V3)", "")
            tiles = [
                (b, g, row.slot + s, angle)
                for s in (0, 1)
                for g in "mf"
                for angle in (-17, 116)
            ]
        label(im, 33, y + size // 2 - 16, title, 21, DARK)
        label(im, 34, y + size // 2 + 18, sub, 17, GREEN, False)
        for i, (z, ge, n, angle) in enumerate(tiles):
            x = margin + size * i
            color = (
                "#d9e6dc"
                if compare and i % 2
                else ("#e7e2d3" if compare or i // 2 % 2 == 0 else "#eee9da")
            )
            draw.rectangle((x, y, x + size - 1, y + size - 1), fill=color)
            tile = crop(z, ge, n, 0, angle, size)
            im.paste(tile, (x, y), tile)
    label(
        im,
        34,
        height - 33,
        "Offline model preview   /   One sample hairstyle. Lighting and face visibility are approximate.",
        18,
        GREEN,
        False,
    )
    im.save(r.DEST / ("Helmet-Comparison.png" if compare else "All-48-Helmets.png"))


if __name__ == "__main__":
    check.prepare()
    with zipfile.ZipFile(r.board.FULL) as a, zipfile.ZipFile(r.FULL) as b:
        sheet(a, b, True)
        sheet(a, b)
