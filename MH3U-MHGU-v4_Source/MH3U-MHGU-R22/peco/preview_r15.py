"""Compare actual model parts selected by each release at the same animation time."""

import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import check
import numpy as np
import revision15 as r
import test_r15 as tests
from PIL import Image, ImageDraw
from preview import geo, label, place, shot
from scipy.spatial.transform import Rotation
from verify_r3 import pose

INK = "#401c28"
PAPER = "#f8f2e4"
GOLD = "#f9cb72"
RED = "#992437"
ANGLE = (49, 0, 0)


def main(main_path):
    check.prepare()
    players = []
    for path in (r.r14.FULL, r.FULL):
        with ZipFile(path) as z:
            players.append(tests.setup(z.read(r.rt.NS), main_path))
            rows = r.readarc(z.read(r.ACTOR))[1]
    _, model, images = next(check.materials(rows[:6]))
    animation = pose(rows, 2, 1)
    for ar in players:
        ar.w(ar.q + 0x110, 0x1C19)

    def shapes(col, t):
        mask = tests.parts(players[col], 0x201, t)
        assert mask & 48 in (16, 32)
        hidden = [j for j in range(13) if not mask & (1 << j)] + [100]
        return geo(model, animation[t], images, hidden)

    def canvas():
        im = Image.new("RGB", (1440, 900), PAPER)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 1440, 125), INK)
        label(im, 54, 37, "G1     /     THUNDER WITHOUT RAIN", 18, GOLD)
        label(im, 52, 84, "Crimson Qurupeco", 46, PAPER, serif=True)
        label(im, 1385, 78, "Throat sac during a call", 27, PAPER, False, "rm")
        d.line((720, 164, 720, 788), fill="#d9c8b5", width=2)
        for x, txt in [(366, "R14   /   Before"), (1074, "R15   /   MH3U red sac")]:
            label(im, x, 182, txt, 26, RED, True, "mm")
        d.rectangle((0, 825, 1440, 900), INK)
        label(
            im,
            720,
            860,
            "Offline comparison   /   Same animation, scale and camera",
            22,
            PAPER,
            False,
            "mm",
        )
        return im

    base = canvas()

    def panel(t, bounds=None):
        im = base.copy()
        for j in range(2):
            tile = shot(shapes(j, t), 680, 584, ANGLE, bounds)
            place(im, tile, 26 + 708 * j, 212, 680, 584)
        return im

    panel(57).save(r.R15 / "Crimson-Sac.png")

    rot = Rotation.from_euler("yxz", ANGLE, degrees=True).as_matrix()
    ticks = range(0, len(animation), 2)
    corners = []
    for tick in ticks:
        points = np.concatenate([v[:, :3] for v, _, _ in shapes(1, tick)]) @ rot
        points[:, 1] *= -1
        corners.extend([points.min(0), points.max(0)])
    bounds = np.array([np.min(corners, 0), np.max(corners, 0)])
    dest = r.R15 / "Crimson-Call.mp4"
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
            "1440x900",
            "-framerate",
            "30",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=subprocess.PIPE,
    ) as p:
        for t in ticks:
            im = panel(t, bounds)
            d = ImageDraw.Draw(im)
            d.line((0, 824, 1439 * t / (len(animation) - 1), 824), fill=RED, width=5)
            p.stdin.write(im.tobytes())
        p.stdin.close()
        assert not p.wait()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
