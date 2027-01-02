"""Offline motion review rendered from user-supplied assets in the packaged ZIPs."""

from revision5 import *
from preview_r3 import (
    load,
    v,
    check,
    geo,
    shot,
    place,
    Image,
    ImageDraw,
    label,
    Rotation,
)
import subprocess

INK = "#123039"
FIELD = "#e3e7dd"
GOLD = "#f7bd5e"
FAINT = "#b4cbc5"


def page(title, n):
    im = Image.new("RGB", (1280, 720), INK)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 117, 1280, 625), fill=FIELD)
    label(im, 44, 32, "QURUPECO    /    G1      •      SANDY PLAINS", 17, GOLD)
    label(im, 42, 76, title, 38, "#fff5db", serif=True)
    label(im, 1238, 32, "OFFLINE MODEL REVIEW", 17, FAINT, anchor="rm")
    label(im, 1238, 79, f"0{n}    /    04", 21, "#fff5db", anchor="rm")
    return im


def bill(a, b):
    base = page("Bill alignment during a call", 1)
    draw = ImageDraw.Draw(base)
    draw.line((640, 145, 640, 602), fill="#9daea9", width=1)
    for x, tag in [(320, "R4"), (960, "R5")]:
        label(base, x, 163, tag, 24, INK, anchor="mm")
    label(base, 44, 672, "Side view during a call", 21, FAINT, False)
    label(base, 1238, 672, "Upper bill anchored in R5", 21, GOLD, anchor="rm")
    frames = []
    for r, m, imgs in (a, b):
        t = v.pose(r, 2, 1)
        frames.append(np.linalg.inv(t[:, m["remap"][3]])[:, None] @ t)
    for j in range(103):
        tick = 284 + j if j < 39 else 322 + max(j - 55, 0)
        im = base.copy()
        for col, (r, m, imgs) in enumerate((a, b)):
            geoall = geo(m, frames[col][tick], imgs, check.visible(r))
            shapes = geoall
            camera = (65 + 18 * np.sin(j * np.pi / 103), 4, 0)
            tile = shot(
                shapes,
                606,
                405,
                camera,
                np.array([[-161, -103, -156], [123, 147, 155]]),
            )
            place(im, tile, 17 + 640 * col, 202, 606, 405)
        yield im


def action(b, index, n, angle):
    r, m, imgs = b
    title, steps = fl.PROGRAMS[index]
    base = page(title, n)
    rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
    anchors = []
    pts = []
    hits = []
    cur = np.zeros(3)
    for srcid, _ in steps:
        bank, slot = divmod(fl.bindings()[srcid], 256)
        d = lm(r)[bank][1]
        f, l, tr = kin.local(d, clips(d, "<")[slot], "<")
        t = kin.fk(m, f, tr)
        z = tr[255, 4][:, :3].copy()
        z -= z[0]
        stop = fl.CUTOFF.get(srcid, f - 1)
        if srcid == 225:
            stop = 39
        for tick in range(stop):
            mat = t[tick].copy()
            pos = cur + z[tick]
            mat[:, :3, 3] += pos
            impact = None
            if srcid in combat.CLAPS:
                release, offset, *_ = combat.CLAPS[srcid]
                if release + 4 <= tick < release + 14:
                    impact = pos + np.array(offset)
            pts.append((srcid, tick, mat, impact))
            if tick % 4 == 0:
                for p, _, _ in geo(m, mat, imgs, check.visible(r)):
                    points = (p[:, :3] @ rot) * [1, -1, 1]
                    anchors.extend([points.min(0), points.max(0)])
            if impact is not None:
                xyz = (impact @ rot) * [1, -1, 1]
                anchors.extend([xyz - 190, xyz + 190])
            hits.append(impact is not None)
        cur += z[stop]
    bounds = np.array([np.min(anchors, axis=0) - 20, np.max(anchors, axis=0) + 20])
    scale = 0.95 * min(np.array([1180, 486]) / np.ptp(bounds[:, :2], axis=0))

    def project(x):
        return (((x @ rot) * [1, -1, 1] - bounds.mean(0)) * scale)[:2] + [640, 371]

    def stamp(j):
        return 43 + round(1194 * j / len(pts))

    dr = ImageDraw.Draw(base)
    dr.rectangle((43, 692, 1237, 699), fill="#486067")
    for j, h in enumerate(hits):
        if h:
            dr.rectangle((stamp(j), 692, stamp(j + 1), 699), fill="#ff8758")
    for i in range(-8, 9):
        x, y = project(np.array([0, 0, i * 125]))
        if 60 < x < 1220 and 127 < y < 612:
            dr.line((x - 7, y, x + 7, y), fill="#849e9a", width=2)
    label(base, 1238, 661, "Orange marks the fire hitbox", 20, FAINT, False, "rm")
    for j, (srcid, tick, t, impact) in enumerate(pts):
        frame = base.copy()
        tile = shot(geo(m, t, imgs, check.visible(r)), 1180, 486, angle, bounds)
        place(frame, tile, 50, 128, 1180, 486)
        if impact is not None:
            cx, cy = project(impact)
            rad = scale * 190.0
            mask = Image.new("RGBA", frame.size)
            dr = ImageDraw.Draw(mask)
            dr.ellipse(
                (cx - rad, cy - rad, cx + rad, cy + rad),
                fill=(255, 107, 21, 58),
                outline="#de5623",
                width=3,
            )
            frame.paste(mask, (0, 0), mask)
        action = {226: "Windup", 224: "Forward lunge", 225: "Recovery", 227: "Retreat"}[
            srcid
        ]
        label(frame, 43, 661, action, 22, GOLD)
        if impact is not None:
            label(frame, 640, 661, "ACTIVE", 17, "#ffac74", anchor="mm")
        dr = ImageDraw.Draw(frame)
        x = stamp(j)
        dr.ellipse((x - 6, 689, x + 6, 701), fill="white")
        yield frame


def video():
    check.prepare()
    a = load(FULL)
    b = load(PATCH5)
    path = R5 / "Qurupeco-R5-motion.mp4"
    clips = [
        bill(a, b),
        action(b, 5, 2, (-57, 7, 0)),
        action(b, 11, 3, (-34, 11, 0)),
        action(b, 6, 4, (50, 7, 0)),
    ]
    with subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "1280x720",
            "-framerate",
            "30",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(path),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        count = 0
        for seq in clips:
            for frame in seq:
                proc.stdin.write(frame.tobytes())
                count += 1
        proc.stdin.close()
        assert proc.wait() == 0
    print("PASS silent review rendered from released actor archives", count, "frames")


if __name__ == "__main__":
    video()
