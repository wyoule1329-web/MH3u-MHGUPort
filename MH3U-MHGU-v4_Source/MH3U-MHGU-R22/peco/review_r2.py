"""Render from the delivered delta. The camera follows GU's root in local space."""

import subprocess
from preview import *
from revision import DELTA, ACTOR, R2
from kinematics import local, fk

SCENES = [
    ("Rush and skid", (72, 7, 0), [(2, 0, 92), (2, 30, 92), (6, 2, 90), (7, 2, 216)]),
    ("Running pecks", (70, 9, 0), [(4, 0, 146)]),
    ("Four pecks", (43, 8, 0), [(5, 0, 116)]),
    ("Bite", (69, 8, 0), [(9, 0, 182)]),
    ("Turning bites", (18, 15, 0), [(23, 0, 170), (24, 0, 170)]),
    ("Tail swing", (134, 32, 0), [(12, 0, 120)]),
]


def run():
    check.prepare()
    with zipfile.ZipFile(DELTA) as z:
        rows = readarc(z.read(ACTOR))[1][:10]
    _, m, imgs = next(check.materials(rows))
    skip = check.visible(rows)
    d = lm(rows)[2][1]

    @lru_cache(None)
    def frames(slot):
        f, loop, tr = local(d, clips(d, "<")[slot], "<")
        return fk(m, f, tr), tr[255, 4][:, 2]

    def shape(slot, t):
        return geo(m, frames(slot)[0][t], imgs, skip)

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
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(R2 / "Qurupeco-R2-motion.mp4"),
        ],
        stdin=subprocess.PIPE,
    ) as enc:
        for j, (title, angle, ranges) in enumerate(SCENES):
            rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
            seq = []
            dist = 0.0
            pts = []
            for slot, start, end in ranges:
                vz = frames(slot)[1]
                for t in range(start, end + 1, 2):
                    seq.append((slot, t, dist + vz[t] - vz[max(start - 2, 0)]))
                    if t % 8 == 0 or t in (start, end):
                        for p, _, _ in shape(slot, t):
                            xy = p[:, :3] @ rot
                            xy[:, 1] *= -1
                            pts.extend([xy.min(0), xy.max(0)])
                dist = seq[-1][-1]
            pts = np.array(pts)
            center = (pts.max(0) + pts.min(0)) / 2
            bounds = center + (pts - center) * 1.05
            w, h = 932, 620
            factor = 0.95 * min(np.array([w, h]) / np.ptp(bounds[:, :2], axis=0))

            def project(v):
                xyz = np.array(v) @ rot
                xyz[:, 1] *= -1
                return (xyz[:, :2] - center[:2]) * factor + [w / 2, h / 2]

            im = Image.new("RGB", (1280, 720), LIGHT)
            draw = ImageDraw.Draw(im)
            draw.rectangle((0, 0, 308, 719), fill=DARK)
            label(im, 30, 49, "G1    /    REVISION 2", 18, GOLD)
            label(im, 30, 105, "Qurupeco", 42, LIGHT, serif=True)
            label(im, 30, 151, "A Voice in the Sand", 21, LIGHT, False)
            draw.line((30, 199, 278, 199), GREEN, 2)
            for k, (name, _, _) in enumerate(SCENES):
                y = 252 + k * 53
                label(im, 30, y, "%02d" % (k + 1), 17, GOLD if j == k else "#90afa4")
                label(im, 76, y, name, 22, LIGHT if j == k else "#a1bbb2", j == k)
            label(im, 30, 616, "OFFLINE RENDER", 17, GOLD)
            label(im, 30, 654, "Tracking camera", 18, LIGHT, False)
            for i, (slot, t, dist) in enumerate(seq):
                part = Image.new("RGB", (w, h), LIGHT)
                dr = ImageDraw.Draw(part)
                # Reference marks scroll by the distance recorded in the
                # native trajectory channel, without camera zoom or recentering.
                for z in np.arange(-1200, 1401, 200) - dist % 200:
                    a, b = project([[-800, 0, z], [800, 0, z]])
                    dr.line([tuple(a), tuple(b)], "#e8e4d4", 1)
                for x in range(-600, 601, 200):
                    a, b = project([[x, 0, -1200], [x, 0, 1200]])
                    dr.line([tuple(a), tuple(b)], "#e8e4d4", 1)
                tile = shot(shape(slot, t), w, h, angle, bounds)
                place(part, tile, 0, 0, w, h)
                frame = im.copy()
                frame.paste(part, (330, 36))
                dr = ImageDraw.Draw(frame)
                dr.rectangle((309, 712, 1279, 719), fill=GRAY)
                dr.rectangle(
                    (309, 712, 309 + int(970 * i / (len(seq) - 1)), 719), fill=GREEN
                )
                label(frame, 341, 680, f"Motion  2 / {slot:02}", 18, GREEN)
                label(frame, 1245, 680, f"Tick  {t:03}", 18, GREEN, False, "rm")
                if (slot, t) in [(2, 48), (4, 56), (9, 44), (12, 30)]:
                    frame.save(ROOT / f"work/peco/r2check-{slot}.png")
                enc.stdin.write(frame.tobytes())
            print("Rendered", title, flush=True)
        enc.stdin.close()
        assert enc.wait() == 0


if __name__ == "__main__":
    run()
