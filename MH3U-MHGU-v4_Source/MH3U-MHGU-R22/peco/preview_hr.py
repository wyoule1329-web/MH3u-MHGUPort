"""Render all 48 armor combinations from the selected update for visual inspection."""

import argparse
import zipfile

import check
from highrank import DEST, UPDATE
from hr_data import HUNTS
from PIL import Image, ImageDraw
from preview import DARK, GOLD, GREEN, LIGHT, getset, label, place, shot


def main(*, r21=False):
    if r21:
        import board_r21 as board

        zpath, target, version, stars = board.FULL, board.DEST, "R21", board.STARS
    else:
        zpath, target, version = UPDATE, DEST, "R20"
        stars = {q: q // 100 % 100 for h in HUNTS for q in h.ids}
    check.prepare()
    canvas = Image.new("RGB", (2100, 2140), LIGHT)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, 2100, 146), DARK)
    label(canvas, 48, 47, f"MH3U EXPANSION     /     {version}", 22, GOLD)
    label(canvas, 46, 99, "High Rank armor", 43, LIGHT, serif=True)
    label(
        canvas,
        2050,
        89,
        "Blademaster pair on the left    /    Gunner pair on the right",
        26,
        LIGHT,
        False,
        "rm",
    )
    with zipfile.ZipFile(zpath) as z:
        for i, h in enumerate(HUNTS):
            x = 30 + 688 * (i % 3)
            y = 176 + 482 * (i // 3)
            draw.line((x + 6, y + 54, x + 662, y + 54), fill="#c1b99e", width=2)
            label(canvas, x + 8, y + 20, h.name, 30, DARK, serif=True)
            label(
                canvas,
                x + 660,
                y + 23,
                f"V{stars[h.village]}   /   H{stars[h.hub]}",
                20,
                GREEN,
                anchor="rm",
            )
            for j in (0, 1):
                for t, g in enumerate("mf"):
                    figure = shot(
                        getset(z, g, h.slot + j),
                        188,
                        338,
                        (-15 if t == 0 else 15, -4, 0),
                    )
                    place(canvas, figure, x - 10 + 335 * j + 158 * t, y + 74, 188, 338)
                label(
                    canvas,
                    x + 169 + 335 * j,
                    y + 437,
                    "Gunner" if j else "Blademaster",
                    18,
                    GREEN,
                    False,
                    "mm",
                )
    canvas.save(target / "High-Rank-Armor.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--r21", action="store_true", help="Use R21 board placements")
    main(r21=parser.parse_args().r21)
