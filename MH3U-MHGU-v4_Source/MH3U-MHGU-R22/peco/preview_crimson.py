"""Model inspection using packed meshes, texture bindings and rigged poses."""

from crimson import *
from preview import label, place, shot, actor, equipment as gear_page, check
from PIL import Image, ImageDraw

BG = "#f7f1e1"
INK = "#3f1723"
GOLD = "#fbc865"
RED = "#913039"


def preview():
    check.prepare()
    with zipfile.ZipFile(CUMULATIVE) as z:
        stats = json.loads((DEST / "build.json").read_text())
        for x in stats["weapons"]:
            x["weapon"] = x["name"]
        stats["items"] += ["Lustrous Feather", "Alluring Beak"]
        gear_page(z, stats, series="Qurupeco Z", armor=ARMOR, dest=DEST)
        sample = actor(z, ACTOR)
        im = Image.new("RGB", (1640, 1070), BG)
        draw = ImageDraw.Draw(im)
        draw.rectangle((0, 0, 1640, 155), fill=INK)
        label(im, 50, 43, "MH3U    /    HUB G1    •    DESERTED ISLAND", 20, GOLD)
        label(im, 47, 100, "Crimson Qurupeco", 56, BG, serif=True)
        label(im, 1580, 57, "Thunder Without Rain", 32, BG, anchor="rm", serif=True)
        label(im, 1580, 109, "QUEST   11166", 20, GOLD, anchor="rm")
        for x, y, wid, h, args, angle in [
            (0, 175, 1035, 645, (0, 1, 0.4), (67, 7, 0)),
            (1020, 210, 600, 495, (2, 17, 0.52), (-37, 9, 0)),
        ]:
            place(im, shot(sample(*args), wid, h, angle), x, y, wid, h)
        draw.line((52, 820, 1588, 820), fill="#d9bd99", width=3)
        for suf, n, x in [("hd", 144, 68), ("sd", 72, 238)]:
            raw = tex.decode(z.read(NX + "mhgu_de/cpeco_" + suf + ".tex"))
            place(im, Image.fromarray(raw[:n, :n]), x, 920 - n // 2, n, n)
        label(im, 344, 907, "MH3U portrait", 26, RED)
        label(im, 344, 947, "Quest board and Monster List", 21, INK, False)
        for j, (heading, body) in enumerate(
            [
                ("Wing strikes", "Thunder damage"),
                ("Breakable parts", "Beak and both voltstones"),
            ]
        ):
            x = 776 + 370 * j
            label(im, x, 907, heading, 26, RED)
            label(im, x, 947, body, 21, INK, False)
        label(
            im,
            820,
            1030,
            "Offline render of the packaged model    /    In-game lighting may differ",
            20,
            INK,
            False,
            "mm",
        )
        im.save(DEST / "Crimson-Qurupeco.png")


if __name__ == "__main__":
    preview()
