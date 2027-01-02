"""Diagnostic render from the actual compressed R3 patch. No live game capture."""

from preview import *
import verify_r3 as v
from revision3 import R3, DELTA, PREVIOUS, ACTOR, drive
import subprocess

MINT = "#6cf4c4"


def load(path):
    with zipfile.ZipFile(path) as z:
        r = readarc(z.read(ACTOR))[1]
    _, m, img = next(check.materials(r[:10]))
    return r, m, img


def apply_yaw(t, deg):
    y = np.eye(4)
    y[:3, :3] = Rotation.from_euler("y", deg, degrees=True).as_matrix()
    return y[None] @ t


def capsule_render(r, m, t, img, width, height, angle, bounds, show=True):
    shapes = geo(m, t, img, check.visible(r))
    tile = shot(shapes, width, height, angle, bounds)
    w, h = tile.size
    if show:
        rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
        center = bounds.mean(0)
        scale = 0.95 * min([w, h] / np.ptp(bounds[:, :2], axis=0))
        mask = Image.new("L", (w, h))
        draw = ImageDraw.Draw(mask)

        def project(x):
            return tuple(
                (((x[0] @ rot) * [1, -1, 1] - center) * scale)[:2] + [w / 2, h / 2]
            )

        for a, b, radius in v.capsules(r, m, t[None]):
            p, q = project(a), project(b)
            z = int(radius * scale)
            draw.line([p, q], 255, z * 2)
            for x, y in [p, q]:
                draw.ellipse((x - z, y - z, x + z, y + z), fill=255)
        from PIL import ImageFilter

        edge = mask.filter(ImageFilter.MinFilter(5))
        alpha = np.where(np.array(edge), 69, np.array(mask) * 0.88).astype("u1")
        lay = Image.new("RGBA", (w, h), MINT)
        lay.putalpha(Image.fromarray(alpha))
        tile = Image.alpha_composite(tile, lay)
    return tile


def overview(older, updated):
    im = Image.new("RGB", (1620, 1160), LIGHT)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 1620, 149), fill=DARK)
    label(im, 54, 40, "MH3U   /   MHGU      •      G1    SANDY PLAINS", 21, GOLD)
    label(im, 51, 98, "Qurupeco", 56, LIGHT, serif=True)
    label(im, 1568, 96, "R3    /    Offline model check", 28, LIGHT, False, "rm")
    label(im, 54, 193, "Beak movement", 32)
    label(im, 1565, 193, "Same camera and scale throughout", 23, GREEN, False, "rm")
    for j, (build, tick, title) in enumerate(
        [
            (updated, 0, "R3   /   At rest"),
            (older, 322, "R2   /   Calling"),
            (updated, 322, "R3   /   Calling"),
        ]
    ):
        r, m, img = build
        t = v.pose(r, 2, 1)[tick]
        t = np.linalg.inv(t[m["remap"][3]])[None] @ t
        sh = geo(m, t, img, check.visible(r))
        bounds = np.array([[-166, -182, -180], [128, 96, 190]])
        tile = shot(sh, 490, 330, (63, 4, 0), bounds)
        x = 54 + j * 512
        draw.rectangle((x, 230, x + 488, 555), fill="#e6ddc7")
        place(im, tile, x, 230, 490, 330)
        label(im, x + 245, 592, title, 23, DARK, True, "mm")
    draw.rectangle((0, 642, 1620, 1160), fill=DARK)
    label(im, 54, 693, "Tail sweep", 32, LIGHT)
    draw.ellipse((935, 683, 955, 703), fill=MINT)
    label(im, 970, 693, "Projected damage volume during ticks 46–67", 24, LIGHT, False)
    r, m, img = updated
    poses = v.pose(r, 2, 12)
    bounds = np.array([[-610, -599, -750], [610, 560, 750]])
    for j, tick in enumerate((46, 57, 67)):
        t = apply_yaw(poses[tick], tick * 1.5)
        tile = capsule_render(r, m, t, img, 480, 345, (0, -75, 0), bounds)
        x = 54 + j * 512
        place(im, tile, x + 5, 726, 480, 345)
        label(im, x + 245, 1101, "Tick " + str(tick), 24, MINT, True, "mm")
    im.save(R3 / "Qurupeco-R3-check.png")
    im.resize((972, 696), Image.Resampling.LANCZOS).save(ROOT / "work/r3/review.png")


def video(updated):
    r, m, img = updated
    bindings = drive.bindings()

    @lru_cache(None)
    def sequence(n):
        a = bindings[n]
        return v.pose(r, a >> 8, a & 255)

    sections = [
        (0, (0, -66, 0)),
        (3, (65, 8, 0)),
        (1, (60, 8, 0)),
        (2, (54, 10, 0)),
        (17, (38, 5, 0)),
        (12, (48, 5, 0)),
        (5, (26, 8, 0)),
        (7, (45, 3, 0)),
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
            str(R3 / "Qurupeco-R3-motion.mp4"),
        ],
        stdin=subprocess.PIPE,
    ) as enc:
        for order, (j, angle) in enumerate(sections):
            title, steps = drive.PROGRAMS[j]
            base = Image.new("RGB", (1280, 720), DARK)
            label(base, 40, 42, "QURUPECO    /    R3", 20, GOLD)
            label(base, 39, 96, title, 40, LIGHT, serif=True)
            label(base, 1237, 41, "OFFLINE MOTION REVIEW", 18, GRAY, True, "rm")
            label(
                base,
                1237,
                91,
                f"{order + 1:02}    /    {len(sections):02}",
                25,
                LIGHT,
                False,
                "rm",
            )
            if j == 0:
                label(base, 40, 652, "Projected tail volume", 22, MINT, False)
            else:
                label(base, 40, 652, "Tracking camera", 22, GRAY, False)
            # Derive a single camera for the whole action, including the
            # changing wing span. Keep breathing room for the overlay.
            rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
            extents = []
            for phase, (i, events) in enumerate(steps):
                for tick, mat in enumerate(sequence(i)):
                    if tick % 6:
                        continue
                    if j == 0:
                        mat = apply_yaw(mat, (tick + phase * 120) * 1.5)
                    for points, _, _ in geo(m, mat, img, check.visible(r)):
                        xy = (points[:, :3] @ rot) * [1, -1, 1]
                        extents.extend([xy.min(0), xy.max(0)])
                    if not j and 46 <= tick < 68:
                        for u, vv, radius in v.capsules(r, m, mat[None]):
                            for point in (u, vv):
                                center = (point[0] @ rot) * [1, -1, 1]
                                extents.extend([center - radius, center + radius])
            bounds = np.array(
                [np.min(extents, axis=0) - 18, np.max(extents, axis=0) + 18]
            )
            count = sum(len(sequence(i)) for i, e in steps)
            progress = 0
            for phase, (i, events) in enumerate(steps):
                poses = sequence(i)
                for tick in range(0, len(poses), 2):
                    t = poses[tick]
                    active = any(
                        v.hit.timing(h)[0] <= tick < sum(v.hit.timing(h)[:2])
                        for h in events
                    )
                    release = any(0 <= tick - a < 6 for a in drive.SHOTS.get(i, []))
                    frame = base.copy()
                    if j == 0:
                        t = apply_yaw(t, (tick + phase * 120) * 1.5)
                    tile = capsule_render(
                        r, m, t, img, 1170, 542, angle, bounds, j == 0 and active
                    )
                    place(frame, tile, 55, 100, 1170, 542)
                    d = ImageDraw.Draw(frame)
                    d.rectangle((40, 687, 1240, 692), fill="#36545a")
                    d.rectangle(
                        (40, 687, 40 + int(1200 * (progress + tick + 1) / count), 692),
                        fill=MINT if active else GOLD,
                    )
                    if active or release:
                        label(
                            frame,
                            639,
                            652,
                            "DAMAGE WINDOW" if active else "SPIT RELEASE",
                            20,
                            MINT,
                            True,
                            "mm",
                        )
                    label(
                        frame,
                        1240,
                        652,
                        f"MH3U   {i:03}     /     Tick   {tick:03}",
                        21,
                        LIGHT,
                        False,
                        "rm",
                    )
                    enc.stdin.write(frame.tobytes())
                progress += len(poses)
            print("Rendered", title, flush=True)
        enc.stdin.close()
        assert enc.wait() == 0


if __name__ == "__main__":
    check.prepare()
    updated = load(DELTA)
    overview(load(PREVIOUS), updated)
    if "--video" in sys.argv:
        video(updated)
