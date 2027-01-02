"""Render the two release meshes with a shared camera and explicit quest sizes."""

import zipfile

import check
import numpy as np
import revision17 as r
import verify_r3 as v
from PIL import Image, ImageDraw
from preview import DARK, GOLD, GREEN, LIGHT, geo, label, place, shot
from preview_r3 import load
from scipy.spatial.transform import Rotation


def project(points, angle):
    rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
    return points @ rot * [1, -1, 1]


def setup(path):
    rows, model, textures = load(path)
    with zipfile.ZipFile(path) as z:
        size, table = r.up("<HB", z.read(r.DATA), 109)
    meshes = []
    for slot, key in [(1, 0), (5, 52)]:
        pose = v.pose(rows, 0, slot)[key]
        meshes.append(geo(model, pose, textures, check.visible(rows)))
    for points, _, _ in meshes[0]:
        points[:, :3] *= size / 100
    throat = v.skin(model, pose[None], 4)[0]
    return size, table, meshes, throat


def preview():
    check.prepare()
    pair = [setup(path) for path in (r.r16.FULL, r.FULL)]
    assert [(s, t) for s, t, *_ in pair] == [(125, 5), (135, 0)]
    im = Image.new("RGB", (1440, 1100), LIGHT)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1440, 128), fill=DARK)
    label(im, 46, 35, "G1    /    SANDY PLAINS     •     A VOICE IN THE SAND", 19, GOLD)
    label(im, 44, 86, "Regular Qurupeco", 45, LIGHT, serif=True)
    label(im, 1395, 83, "Offline model comparison", 24, LIGHT, False, "rm")
    angle = (57, 2, 0)
    detail = (46, 0, 0)
    pts = [
        project(np.concatenate([p[:, :3] for p, _, _ in m[0]]), angle)
        for _, _, m, _ in pair
    ]
    # Same world units per pixel, with both sets of claws on the same line.
    width, height = 652, 418
    extent = np.max([np.ptp(p[:, :2], axis=0) for p in pts], axis=0)
    span = np.array([width, height]) * max(extent / [width, height])
    tip = pair[0][3][[24, 14, 15, 16, 7, 6, 8, 90, 89, 110, 26, 27]].mean(0)
    origin = project(tip, detail)
    box = origin + np.array([[-65, -28, 0], [65, 28, 0]])
    label(im, 45, 681, "Throat detail", 27, DARK)
    label(
        im, 1395, 681, "Same animation frame and magnification", 21, GREEN, False, "rm"
    )
    for i, (size, table, meshes, _) in enumerate(pair):
        x = 44 + 700 * i
        draw.rectangle((x, 151, x + width, 203), fill=GREEN if i else DARK)
        label(im, x + 18, 178, f"R{16 + i}", 24, LIGHT)
        note = "base with random variation" if table else "fixed size"
        label(im, x + width - 18, 178, f"{size}% {note}", 21, LIGHT, False, "rm")
        p = pts[i]
        cx = (p[:, 0].min() + p[:, 0].max()) / 2
        floor = p[:, 1].max()
        bounds = np.array(
            [[cx - span[0] / 2, floor - span[1], 0], [cx + span[0] / 2, floor, 0]]
        )
        draw.line((x, 615, x + width, 615), "#b3ae9d", 2)
        place(im, shot(meshes[0], width, height, angle, bounds), x, 208, width, height)
        draw.rectangle((x, 714, x + width, 995), fill="#d9d7c8")
        place(im, shot(meshes[1], width, 281, detail, box), x, 714, width, 281)
    draw.rectangle((0, 1022, 1440, 1100), fill=DARK)
    label(im, 44, 1061, "R17 is 8% larger than the R16 base.", 23, GOLD)
    label(
        im,
        1395,
        1061,
        "Rendered from the patch files with simplified lighting.",
        20,
        LIGHT,
        False,
        "rm",
    )
    im.save(r.R17 / "Qurupeco-R17-Comparison.png")


if __name__ == "__main__":
    preview()
