"""Render the two meshes returned by the regular-first ARM resource replay."""

import sys
from pathlib import Path

import check
import verify_r3 as v
from PIL import Image, ImageDraw
from preview import DARK, GOLD, GREEN, LIGHT, geo, label, place, shot
from revision19 import R19
from test_r19 import load_main, packages, sequence


def compare(path):
    check.prepare()
    samples = sequence(load_main(path), *packages())
    im = Image.new("RGB", (1480, 724), LIGHT)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1480, 100), DARK)
    label(im, 44, 50, "Two G1 hunts in one session", 36, LIGHT, serif=True)
    label(
        im, 1436, 52, "MHGU   /   R19     •     OFFLINE REPLAY", 20, GOLD, anchor="rm"
    )
    draw.line((740, 133, 740, 615), fill="#c9c2af", width=2)
    draw.line((44, 645, 1436, 645), fill="#c9c2af", width=2)
    for i, (quest, mapname, monster, ink) in enumerate(
        [
            ("A Voice in the Sand", "Sandy Plains", "Qurupeco", GREEN),
            ("Thunder Without Rain", "Deserted Island", "Crimson Qurupeco", "#962f38"),
        ]
    ):
        rows = samples[i]
        _, mesh, images = next(check.materials(rows[:6]))
        frame = v.pose(rows, 0, 1)[0]
        model = shot(
            geo(mesh, frame, images, check.visible(rows)), 652, 358, (56, 2, 0)
        )
        x = 44 + 740 * i
        label(im, x, 150, f"0{i + 1}    /    {mapname.upper()}", 19, ink)
        label(im, x, 197, quest, 32, serif=True)
        place(im, model, x, 222, 652, 358)
        label(im, x, 605, monster, 25, ink)
        label(im, x + 651, 605, f"em008_{12 + i}.arc", 20, GREEN, False, "rm")
    label(
        im,
        44,
        683,
        "Model renders from the patch. The test kept the first hunt’s resources in memory while loading the second.",
        21,
        DARK,
        False,
    )
    im.save(R19 / "Qurupeco-R19-Hunts.png")


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
