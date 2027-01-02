"""Show how the same MHGU ear callback changes the two release meshes."""

import sys
from pathlib import Path

import check
import numpy as np
import revision18 as r
from PIL import Image, ImageDraw
from preview import DARK, GOLD, GREEN, LIGHT, geo, label, place, shot
from preview_r3 import load
from scipy.spatial.transform import Rotation
from test_r18 import EarPose, load_main, pose


def zoom(rows, model, images, arm, slot, tick, yaw, pitch, width, offset, cut):
    frame = pose(rows, slot, tick, arm, 0)
    camera = Rotation.from_euler("xyz", [-pitch, yaw, 0], degrees=True)
    focus = frame[34, :3, 3] + np.array([0, offset, 0])
    center = focus @ camera.as_matrix() * [1, -1, 1]
    radius = np.array([1, cut / 652, 0]) * width / 2
    bounds = np.array([center - radius, center + radius])
    return shot(
        geo(model, frame, images, check.visible(rows)),
        652,
        cut,
        camera.as_euler("yxz", degrees=True),
        bounds,
    )


def preview(path):
    check.prepare()
    engine = EarPose(load_main(path))
    builds = [load(src) for src in (r.r17.FULL, r.FULL)]
    im = Image.new("RGB", (1440, 1080), LIGHT)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1440, 127), fill=DARK)
    label(im, 43, 34, "MHGU 1.4    /    G1    •    A VOICE IN THE SAND", 19, GOLD)
    label(im, 42, 84, "Qurupeco’s neck", 46, LIGHT, serif=True)
    label(
        im, 1393, 82, "MHGU ear motion applied to both models", 24, LIGHT, False, "rm"
    )
    for i in range(2):
        x = 44 + 700 * i
        d.rectangle((x, 151, x + 651, 205), fill=GREEN if i else DARK)
        label(
            im, x + 19, 178, ["R17    /    Before", "R18    /    After"][i], 24, LIGHT
        )
    for y, h, caption, metric, params in [
        (
            272,
            281,
            "After the hunt",
            "Grounded death pose   •   Final frame",
            (0x311, -1, 39, 14, 244, 0),
        ),
        (623, 352, "Standing", "Resting pose   •   First frame", (1, 0, 68, 1, 246, 8)),
    ]:
        label(im, 44, y - 33, caption, 26, DARK)
        label(im, 1394, y - 33, metric, 20, GREEN, False, "rm")
        for i, assets in enumerate(builds):
            x = 44 + 700 * i
            d.rectangle((x, y, x + 651, y + h - 1), fill="#d3d0c0")
            place(im, zoom(*assets, engine, *params, h), x, y, 652, h)
    d.rectangle((0, 999, 1440, 1080), fill=DARK)
    label(im, 44, 1038, "Offline replay", 22, GOLD)
    label(
        im,
        1394,
        1038,
        "Same camera, animation frame and ear setting in each pair. Lighting is approximate.",
        21,
        LIGHT,
        False,
        "rm",
    )
    im.save(r.R18 / "Qurupeco-R18-Neck-Comparison.png")


if __name__ == "__main__":
    preview(Path(sys.argv[1]))
