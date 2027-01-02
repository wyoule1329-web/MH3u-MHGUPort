"""Render the paired MH3U draw groups at the same pose and magnification."""

from revision8 import *
from preview_r5 import (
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


def sheet():
    check.prepare()
    rows, m, imgs = load(DELTA8)
    poses = v.pose(rows, 0, 1)
    t = poses[round(0.43 * (len(poses) - 1))]
    im = Image.new("RGB", (1500, 1020), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 135, 1499, 937), fill=FIELD)
    label(im, 52, 36, "QURUPECO     /     G1     •     SANDY PLAINS", 19, GOLD)
    label(im, 50, 88, "Breakable parts", 44, "#fff5dc", serif=True)
    label(im, 1445, 85, "R8     /     Offline model inspection", 23, FAINT, False, "rm")
    for x, s in [(430, "Intact"), (1110, "Broken")]:
        label(im, x, 176, s, 26, INK, True, "mm")
    for j, (group, name, angle) in enumerate(
        [
            (1, "Beak", (74, 1, 0)),
            (6, "Flint 1", (42, 5, 0)),
            (8, "Flint 2", (-42, 5, 0)),
        ]
    ):
        y = 210 + j * 238
        if j:
            d.line((54, y - 12, 1445, y - 12), fill="#a4b2aa", width=2)
        label(im, 48, y + 94, name, 21, INK)
        rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
        shape = geo(m, t, imgs, [k for k in range(101) if k not in (group, group + 1)])
        assert len(shape) == 2
        pos = np.concatenate([p[:, :3] for p, _, _ in shape]) @ rot
        pos[:, 1] *= -1
        box = np.array([pos.min(0), pos.max(0)])
        box[0] -= np.array((52, 25, 0))
        box[1] += np.array((52, 25, 0))
        for col, slot in enumerate([group, group + 1]):
            active = [1, 6, 8]
            active[j] = slot
            skip = tuple({1, 2, 5, 6, 7, 8, 9, 100} - set(active))
            whole = geo(m, t, imgs, skip)
            width = 432 if j == 0 else 350
            p = shot(whole, width, 205, angle, box)
            place(im, p, 430 - width // 2 + 680 * col, y, width, 205)
    label(
        im,
        50,
        978,
        "MH3U model and texture atlas    /    Each flint can break independently",
        21,
        FAINT,
        False,
    )
    label(im, 1445, 978, "A Voice in the Sand", 21, GOLD, True, "rm")
    im.save(R8 / "Qurupeco-R8-breaks.png")


if __name__ == "__main__":
    sheet()
