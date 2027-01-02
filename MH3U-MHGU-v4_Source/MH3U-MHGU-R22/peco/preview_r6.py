"""Silent before/after motion test rendered directly from the two patch archives."""

from revision6 import *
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

# Pose comparisons share a scale. Only the opening comparison applies
# each quest's size setting. Omit world travel and camera tracking.
SCENES = [
    (
        "G1 quest size",
        0,
        2,
        0,
        160,
        34,
        "Same pose and camera",
        "Base size before random variation",
    ),
    (
        "Hit reaction",
        3,
        103,
        0,
        152,
        54,
        "Ordinary stagger",
        "Watch the feet and the recovery",
    ),
    (
        "Ground effects",
        0,
        115,
        0,
        220,
        43,
        "Opening of the long ground motion",
        "Gold marks show effect cues",
    ),
    (
        "Peck recovery",
        2,
        17,
        138,
        398,
        59,
        "Bill movement during the struggle",
        "Gold marks show effect cues",
    ),
    (
        "Call animation",
        0,
        101,
        0,
        300,
        35,
        "Stationary display",
        "Watch the throat inflate and release",
    ),
    (
        "Full song",
        2,
        1,
        0,
        452,
        45,
        "R6   /   One continuous action",
        "Intake, sustained call and release",
    ),
]


def scale(path):
    with zipfile.ZipFile(path) as z:
        return up("<H", z.read(DATA), 109)[0] / 100


def panel(a, b, k, ticks=None):
    from test_r6 import effects

    title, bank, i, first, last, angle, caption, note = SCENES[k]
    builds = [b] if k == 5 else [a, b]
    cuts = [v.pose(r, bank, i) for r, m, imgs in builds]
    spans = [scale(PATCH5), scale(PATCH6)] if k == 0 else [1.0] * len(builds)
    cues = (
        [tick for tick, code in effects(b[0], bank, i) if first <= tick <= last]
        if k in (2, 3)
        else []
    )
    rot = (angle, 3, 0)
    matrix = Rotation.from_euler("yxz", rot, degrees=True).as_matrix()
    w = 1240 // len(builds)
    h = 420 if k < 5 else 468
    top = 601 - h

    def shapes(col, tick):
        r, m, imgs = builds[col]
        mesh = geo(m, cuts[col][tick], imgs, check.visible(r))
        for p, _, _ in mesh:
            p[:, :3] *= spans[col]
        return mesh

    # A fixed lens covering the union of both silhouettes over time.
    corners = []
    for col in range(len(builds)):
        for t in [*range(first, last + 1, 8), last]:
            points = np.concatenate([p[:, :3] for p, _, _ in shapes(col, t)]) @ matrix
            points[:, 1] *= -1
            corners.extend([points.min(0), points.max(0)])
    bounds = np.array([np.min(corners, axis=0), np.max(corners, axis=0)])
    bounds[1, 1] = max(bounds[1, 1], 10)
    bounds += np.array([[-18, -20, 0], [18, 8, 0]])
    zoom = 0.95 * min([w, h] / np.ptp(bounds[:, :2], axis=0))
    ground = round(top + h / 2 - bounds[:, 1].mean() * zoom)
    base = Image.new("RGB", (1280, 720), INK)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 112, 1280, 615), fill=FIELD)
    label(base, 40, 29, "QURUPECO     /     G1    •    SANDY PLAINS", 16, GOLD)
    label(base, 38, 74, title, 37, "#fff5db", serif=True)
    label(base, 1238, 32, "OFFLINE MOTION REVIEW", 16, FAINT, anchor="rm")
    label(
        base,
        1238,
        76,
        f"{k + 1:02}    /    {len(SCENES):02}",
        21,
        "#fff5db",
        anchor="rm",
    )
    if len(builds) > 1:
        d.line((640, 135, 640, 598), fill="#b0bfb6")
        for x, s in [(330, "R5"), (950, "R6")]:
            label(
                base,
                x,
                151,
                s + ("   /   " + ("100%" if x == 330 else "125%") if k == 0 else ""),
                22,
                INK,
                anchor="mm",
            )
    for col in range(len(builds)):
        start = 20 + col * w
        d.line((start + 32, ground, start + w - 32, ground), fill="#b4bfb5", width=2)
    label(base, 42, 675, caption, 21, "#fff5db")
    label(base, 1238, 675, note, 20, FAINT, False, "rm")

    def bar(tick):
        return round(42 + 1196 * (tick - first) / (last - first))

    for t in ticks if ticks is not None else [*range(first, last, 2), *([last] * 10)]:
        im = base.copy()
        d = ImageDraw.Draw(im)
        for col in range(len(builds)):
            tile = shot(shapes(col, t), w, h, rot, bounds)
            place(im, tile, 20 + col * w, top, w, h)
        d.line((42, 633, 1238, 633), fill="#456461", width=3)
        d.line((42, 633, bar(t), 633), fill=FAINT, width=3)
        for cue in cues:
            d.line((bar(cue), 626, bar(cue), 640), fill=GOLD, width=3)
        x = bar(t)
        d.ellipse(
            (x - 6, 627, x + 6, 639),
            fill=GOLD if any(abs(t - j) < 5 for j in cues) else "#f7f4e8",
        )
        yield im


def video():
    check.prepare()
    a, b = load(PATCH5), load(PATCH6)
    path = R6 / "Qurupeco-R6-motion.mp4"
    clips = [panel(a, b, k) for k in range(len(SCENES))]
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
