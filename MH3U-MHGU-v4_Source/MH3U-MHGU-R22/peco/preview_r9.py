"""Compare two actual actor archives and plot the Area 7 collision floor."""

from revision9 import *
from preview_r8 import (
    load,
    v,
    check,
    geo,
    shot,
    place,
    Image,
    ImageDraw,
    label,
    INK,
    FIELD,
    GOLD,
    FAINT,
    Rotation,
)
from test_r9 import surfaces


def sheet():
    check.prepare()
    im = Image.new("RGB", (1440, 1060), INK)
    draw = ImageDraw.Draw(im)
    label(im, 48, 36, "QURUPECO     /     G1     •     SANDY PLAINS", 18, GOLD)
    label(im, 45, 93, "Throat and ruin ledge", 46, "#fff5dc", serif=True)
    label(im, 1392, 91, "R9    /    Offline inspection", 22, FAINT, False, "rm")
    draw.rectangle((0, 146, 1439, 622), fill=FIELD)
    angle = (88, -3, 0)
    for col, patch in enumerate([DELTA8, DELTA9]):
        rows, m, imgs = load(patch)
        t = v.pose(rows, 0, 5)[52]
        o = t[34, :3, 3] @ Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
        o[1] *= -1
        shape = geo(m, t, imgs, (2, 5, 7, 9, 100))
        p = shot(
            shape, 615, 390, angle, np.array([o + [-198, -190, 0], o + [128, 86, 0]])
        )
        x = 360 + 720 * col
        label(
            im,
            x,
            189,
            ["R8    /    Original fold", "R9    /    Adjusted fold"][col],
            24,
            INK,
            True,
            "mm",
        )
        place(im, p, x - 307, 228, 615, 390)
    draw.line((720, 181, 720, 577), fill="#b0c2b7", width=2)
    with zipfile.ZipFile(DELTA9) as z:
        stage = readarc(z.read(plains.MAP))[1]

    def find(end):
        return next(d for k, t, d in stage if k.endswith("a09d" + end))

    tri, grp, _ = surfaces(find("-a-g00"))
    wall, groups, _ = surfaces(find("-a-w00"))
    _, ex, arr, _ = plains.chunks(find("-info"))
    row = next(t for _, t in ex if t[17] == 10)
    x, y, z = up("<3f", row, 4)
    r, h = up("<2f", row, 20)
    home = up("<3f", next(t for _, t in arr if t[17] == 10), 4)

    def project(X, Z):
        return (int(390 + 0.23 * (X + 2020)), int(823 + 0.23 * (Z - 1950)))

    shade = "#7aaca8"
    sky = "#53d5dd"
    pink = "#fda593"
    # Highlight only the part of the exit intersecting the upper floor.
    mask = Image.new("L", im.size)
    q = ImageDraw.Draw(mask)
    for p in tri[np.isin(grp, [3, 12])]:
        assert min(p[:, 1]) >= y and max(p[:, 1]) <= y + h
        q.polygon([project(t[0], t[2]) for t in p], fill=255)
    zone = Image.new("RGB", im.size, shade)
    ImageDraw.Draw(zone).ellipse(
        [project(x - r, z - r), project(x + r, z + r)], fill=sky
    )
    im.paste(zone, mask=mask)
    for t in wall[groups == 1][::2]:
        a, b = t[1:3]
        draw.line([project(a[0], a[2]), project(b[0], b[2])], fill=GOLD, width=7)
    X, Y = project(home[0], home[2])
    draw.ellipse((X - 10, Y - 10, X + 10, Y + 10), fill=pink, outline=INK, width=3)
    label(im, 42, 676, "AREA 7", 19, FAINT)
    label(im, 42, 711, "TOP VIEW", 15, FAINT, False)
    label(im, 720, 703, "The upper landing", 35, "#fff5dc", serif=True)
    for i, (color, txt) in enumerate(
        [
            (GOLD, "Climbable face along the curved wall"),
            (sky, "Exit to Area 11 on the upper floor"),
            (pink, "Return point from Area 11"),
        ]
    ):
        Y = 785 + 55 * i
        draw.ellipse((722, Y - 8, 738, Y + 8), fill=color)
        label(im, 760, Y, txt, 22, "#fff5dc", False)
    label(
        im, 720, 977, "The exit stays clear of the cave floor below.", 21, FAINT, False
    )
    im.save(R9 / "Qurupeco-R9-check.png")


if __name__ == "__main__":
    sheet()
