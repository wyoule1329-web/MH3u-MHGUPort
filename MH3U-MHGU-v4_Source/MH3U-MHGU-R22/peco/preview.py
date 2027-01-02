"""Render the packaged meshes, not a screenshot or an emulation of the game."""

from view import *
import check, models, json, bird
from build import DEST, PATCH

DARK = "#143136"
GREEN = "#365e53"
LIGHT = "#f6f0df"
GRAY = "#cfcbb9"
GOLD = "#edbb58"


def label(im, x, y, word, size, ink=DARK, bold=True, anchor="lm", serif=False):
    font = ImageFont.truetype(
        ("DejaVuSerif" if serif else "DejaVuSans") + ("-Bold" if bold else "") + ".ttf",
        size,
    )
    ImageDraw.Draw(im).text((x, y), word, fill=ink, anchor=anchor, font=font)


def place(im, p, x, y, w, h):
    tile = p.resize((w, h), Image.Resampling.LANCZOS)
    im.paste(tile, (x, y), tile)


def gearshape(m, images, torso=None):
    t = models.regear.transforms(m).copy()
    if torso:
        rots = np.tile(np.eye(4), (len(t), 1, 1))
        for j, b in enumerate(m["bone_list"]):
            k = b["index"]
            t[j] = torso[k]
            if k in (6, 7, 10, 11):
                angles = {
                    6: (0, 0, -65),
                    10: (0, 0, 65),
                    7: (0, -16, 0),
                    11: (0, 16, 0),
                }
                r = Rotation.from_euler("xyz", angles[k], degrees=True).as_matrix()
                rots[j, :3, :3] = r
                rots[j, :3, 3] = t[j, :3, 3] - r @ t[j, :3, 3]
            if b["parent"] != 255:
                rots[j] = rots[b["parent"]] @ rots[j]
        t = rots @ t
    return geo(m, t, images)


def getset(z, g, dst):
    data = {
        part: next(check.materials(readarc(z.read(NX + models.armor(g, dst, part)))[1]))
        for part in models.PARTS
    }
    b = data["body"][1]
    ref = {x["index"]: m for x, m in zip(b["bone_list"], models.regear.transforms(b))}
    return [s for _, m, imgs in data.values() for s in gearshape(m, imgs, ref)]


def equipment(z, stats, *, series="Qurupeco X", armor=models.MODELS, dest=DEST):
    im = Image.new("RGB", (1640, 1690), LIGHT)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1640, 158), fill=DARK)
    label(im, 53, 45, "MH3U    /    G1     •     SMITHY", 21, GOLD)
    label(im, 50, 101, series, 54, LIGHT, serif=True)
    label(im, 1580, 100, "10 armor pieces    /    7 weapons", 27, LIGHT, False, "rm")
    for i, dst in enumerate(armor):
        for j, g in enumerate("mf"):
            x = 40 + 390 * (2 * i + j)
            place(
                im,
                shot(getset(z, g, dst), 380, 534, (-19 if j == 0 else 19, -4, 0)),
                x,
                202,
                380,
                534,
            )
            label(
                im,
                x + 190,
                762,
                ("Blademaster", "Gunner")[i] + ("   /   Male", "   /   Female")[j],
                23,
                GREEN,
                True,
                "mm",
            )
    draw.line((50, 810, 1590, 810), GRAY, 3)
    for j, r in enumerate(stats["weapons"]):
        n = r["class_id"]
        x = 40 + j % 4 * 390
        y = 840 + j // 4 * 386
        data = readarc(z.read(NX + models.weapon(n, r["model"])))[1]
        models1 = list(check.materials(data))
        for a, (k, m, imgs) in enumerate(models1):
            arrow = "ya0" in k
            w, h = (280 if len(models1) > 1 else 346, 262) if not a else (96, 174)
            rot = (
                {8: (-31, 9, -12), 9: (-40, 16, 0), 12: (-48, 10, 0)}.get(
                    n, (-73, 14, 0)
                )
                if not a
                else ((-70, 0, 0) if arrow else (0, -74, 0))
            )
            place(
                im,
                shot(gearshape(m, imgs), w, h, rot),
                x + (270 if a else 13),
                y + (83 if a else 0),
                w,
                h,
            )
        label(im, x + 188, y + 302, r["weapon"], 23, DARK, True, "mm")
        label(
            im,
            x + 188,
            y + 338,
            [
                "Sword & Shield",
                "Hammer",
                "Heavy Bowgun",
                "Switch Axe",
                "Gunlance",
                "Bow",
                "Hunting Horn",
            ][j],
            20,
            GREEN,
            False,
            "mm",
        )
    draw.rectangle((1230, 1259, 1580, 1580), fill="#eae4cf")
    label(im, 1260, 1301, "MATERIALS", 21, GREEN)
    for j, name in enumerate(stats["items"]):
        label(im, 1260, 1345 + 37 * j, name, 21, DARK, False)
    label(
        im,
        820,
        1650,
        "Offline render from the mod archives    /    Hunter base bodies and faces omitted",
        21,
        GREEN,
        False,
        "mm",
    )
    im.save(dest / "Equipment.png")


def actor(z, filename=NX + bird.BOSS):
    rows = readarc(z.read(filename))[1][:10]
    _, m, imgs = next(check.materials(rows))

    def sample(bank, slot, time, broken=False):
        d = lm(rows)[bank][1]
        return geo(
            m,
            pose(m, d, clips(d, "<")[slot], "<", time),
            imgs,
            check.visible(rows, broken),
        )

    return sample


def plate(z):
    get = actor(z)
    im = Image.new("RGB", (1680, 1260), LIGHT)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1680, 140), fill=DARK)
    label(im, 52, 42, "MH3U    /    G1     •     SANDY PLAINS", 20, GOLD)
    label(im, 50, 93, "A Voice in the Sand", 47, LIGHT, serif=True)
    label(im, 1625, 86, "Quest 11165     /     Hunt a Qurupeco", 27, LIGHT, False, "rm")
    place(im, shot(get(0, 1, 0.4), 925, 622, (73, 4, 0)), 0, 153, 925, 622)
    place(im, shot(get(2, 17, 0.52), 746, 576, (-37, 9, 0)), 880, 181, 746, 576)
    draw.line((55, 800, 1625, 800), GRAY, 2)
    for j, (bank, slot, frac, broken, rot, txt) in enumerate(
        [
            (2, 5, 0.56, False, (61, 4, 0), "Wing flints"),
            (2, 7, 0.22, False, (57, 4, 0), "Tail feathers"),
            (0, 1, 0.43, True, (42, 4, 0), "Broken beak and flints"),
        ]
    ):
        x = 27 + 415 * j
        place(im, shot(get(bank, slot, frac, broken), 419, 288, rot), x, 826, 419, 288)
        label(im, x + 208, 1140, txt, 23, DARK, True, "mm")
    for suf, n, x in [("hd", 144, 1320), ("sd", 72, 1500)]:
        raw = tex.decode(z.read(NX + "mhgu_de/peco_" + suf + ".tex"))
        place(im, Image.fromarray(raw[:n, :n]), x, 1032 - n, n, n)
    label(im, 1446, 1140, "MH3U icons", 23, DARK, True, "mm")
    label(
        im,
        840,
        1215,
        "Offline render from the converted model and motion banks    /    Lighting differs in game",
        21,
        GREEN,
        False,
        "mm",
    )
    im.save(DEST / "Qurupeco.png")


if __name__ == "__main__":
    check.prepare()
    with zipfile.ZipFile(PATCH) as z:
        plate(z)
        equipment(z, json.loads((DEST / "build.json").read_text()))
