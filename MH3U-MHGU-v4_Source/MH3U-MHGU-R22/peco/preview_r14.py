"""Offline visual checks of the packaged gear with the same camera in each build."""

import json
import zipfile

import check
import preview
import revision14 as r
from PIL import Image, ImageDraw
from preview import gearshape, label, place, shot


def hammer():
    paper = "#f7f2e6"
    ink = "#1d3738"
    gold = "#e3bd71"
    im = Image.new("RGB", (1360, 812), paper)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1360, 145), ink)
    label(im, 49, 40, "MHGU   /   G1 SMITHY", 19, gold)
    label(im, 46, 97, "Peco Igniter", 52, paper, serif=True)
    label(im, 1310, 95, "Qurupeco   /   Hammer", 25, paper, False, "rm")
    for x, path, title in [
        (46, r.r13.FULL, "R13   /   Before"),
        (696, r.FULL, "R14   /   Corrected"),
    ]:
        label(im, x, 193, title, 26, ink)
        with zipfile.ZipFile(path) as z:
            rows = r.readarc(z.read(r.NX + r.models.weapon(2, 60)))[1]
            _, m, imgs = next(check.materials(rows))
            draw.rectangle((x, 225, x + 617, 729), "#bba989")
            place(
                im,
                shot(gearshape(m, imgs), 588, 480, (90, 34, 80)),
                x + 15,
                237,
                588,
                480,
            )
    label(
        im,
        680,
        771,
        "Offline renders of the packaged models at the same angle and scale",
        22,
        ink,
        False,
        "mm",
    )
    im.save(r.R14 / "Peco-Igniter.png")


def main():
    check.prepare()
    hammer()
    with zipfile.ZipFile(r.FULL) as z:
        for series, folder, armor in [
            ("X", r.OUT / "Qurupeco", r.models.MODELS),
            ("Z", r.R14, r.ARMOR),
        ]:
            stats = json.loads((folder / "build.json").read_text())
            if series == "Z":
                for row in stats["weapons"]:
                    row["weapon"] = row["name"]
                stats["items"] += ["Lustrous Feather", "Alluring Beak"]
            preview.equipment(
                z, stats, series="Qurupeco " + series, armor=armor, dest=r.R14
            )
            (r.R14 / "Equipment.png").replace(r.R14 / f"Qurupeco-{series}.png")


if __name__ == "__main__":
    main()
