"""Silent before/after motion test rendered directly from the two patch archives."""

from revision7 import *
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
    subprocess,
)


def launch(build, code):
    rows, m, imgs = build
    nxt, delta, *_ = TAKEOFF[code]
    start = v.pose(rows, 1, code & 255)
    air = v.pose(rows, 1, nxt & 255)[:24].copy()
    air[:, :, 1, 3] += delta
    return np.concatenate((start, air)), len(start)


def panel(a, b, code, frames=None):
    # Static ground reference. Move the local origin up on the first
    # airborne tick as GU does. Omit horizontal actor and camera travel.
    builds = [a, b]
    poses, cut = zip(*(launch(item, code) for item in builds))
    assert cut[0] == cut[1]
    split = cut[0]
    stop = len(poses[0])
    angle = (49 if code == 0x168 else 55, 0, 0)
    rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()

    def shapes(col, t):
        rows, m, imgs = builds[col]
        mesh = geo(m, poses[col][t], imgs, check.visible(rows))
        for p, _, _ in mesh:
            p[:, :3] *= 1.25
        return mesh

    w, h = 618, 457
    top = 155
    corners = []
    for col in range(2):
        for j in range(0, stop, 3):
            pts = np.concatenate([p[:, :3] for p, _, _ in shapes(col, j)]) @ rot
            pts[:, 1] *= -1
            corners.extend((pts.min(0), pts.max(0)))
    box = np.array([np.min(corners, axis=0), np.max(corners, axis=0)])
    box += np.array([[-20, -12, 0], [20, 8, 0]])
    zoom = 0.95 * min([w, h] / np.ptp(box[:, :2], axis=0))
    floor = round(top + h / 2 - box[:, 1].mean() * zoom)
    im = Image.new("RGB", (1280, 720), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 111, 1280, 618), fill=FIELD)
    d.rectangle((0, floor, 1280, 618), fill="#d4c4a9")
    d.line((640, 134, 640, 601), fill="#9caba4")
    label(im, 40, 29, "QURUPECO    /    G1    •    SANDY PLAINS", 16, GOLD)
    label(
        im,
        38,
        74,
        "Short takeoff" if code == 0x118 else "Long takeoff",
        37,
        "#fff5db",
        serif=True,
    )
    label(im, 1238, 32, "OFFLINE MOTION REVIEW", 16, FAINT, anchor="rm")
    label(
        im, 1238, 75, "125% base size    /    Slow motion", 21, "#fff5db", False, "rm"
    )
    for x, title in [(323, "R6"), (957, "R7")]:
        label(im, x, 140, title, 23, INK, anchor="mm")
    label(im, 1238, 673, "The line marks ground level", 20, FAINT, False, "rm")

    def bar(t):
        return round(42 + 1196 * t / (stop - 1))

    cache = None
    prev = -1
    for t in (
        frames
        if frames is not None
        else [0] * 22 + [v for v in range(stop) for _ in (0, 1)] + [stop - 1] * 12
    ):
        if t == prev:
            yield cache
            continue
        frame = im.copy()
        for col, x in enumerate((14, 648)):
            image = shot(shapes(col, t), w, h, angle, box)
            place(frame, image, x, top, w, h)
        d = ImageDraw.Draw(frame)
        d.line((0, floor, 1280, floor), fill="#835725", width=3)
        d.line((42, 633, 1238, 633), fill="#456461", width=3)
        d.line((42, 633, bar(t), 633), fill=FAINT, width=3)
        d.line((bar(split), 625, bar(split), 641), fill=GOLD, width=3)
        x = bar(t)
        d.ellipse((x - 6, 627, x + 6, 639), fill=GOLD)
        label(
            frame,
            42,
            673,
            "Grounded windup" if t < split else "Flight begins",
            22,
            "#fff5db",
        )
        prev = t
        cache = frame
        yield frame


def video():
    check.prepare()
    a, b = load(PATCH6), load(PATCH7)
    path = R7 / "Qurupeco-R7-takeoffs.mp4"
    clips = [panel(a, b, k) for k in TAKEOFF]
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
