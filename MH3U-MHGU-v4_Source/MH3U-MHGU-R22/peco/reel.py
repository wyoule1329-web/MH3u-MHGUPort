"""Offline motion review. The camera is fixed within each clip."""

from preview import *
import subprocess


def run():
    check.prepare()
    with zipfile.ZipFile(PATCH) as z:
        sample = actor(z)
        scenes = [
            ("Stance", 0, 1, 74, (56, 5, 0)),
            ("Call", 2, 9, 92, (38, 5, 0)),
            ("Wing flints", 2, 5, 70, (34, 9, 0)),
            ("Tail fan", 2, 7, 92, (57, 4, 0)),
            ("In flight", 2, 37, 52, (52, 5, 0)),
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
                "16",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(DEST / "Qurupeco-motion.mp4"),
            ],
            stdin=subprocess.PIPE,
        ) as enc:
            for j, (title, bank, index, length, angles) in enumerate(scenes):
                pts = []
                r = Rotation.from_euler("yxz", angles, degrees=True).as_matrix()
                for t in np.linspace(0, 1, 18):
                    for sh, _, _ in sample(bank, index, t):
                        xyz = sh[:, :3] @ r
                        xyz[:, 1] *= -1
                        pts.extend([xyz.max(0), xyz.min(0)])
                bounds = np.asarray(pts)
                im = Image.new("RGB", (1280, 720), LIGHT)
                dr = ImageDraw.Draw(im)
                dr.rectangle((0, 0, 329, 719), fill=DARK)
                label(im, 32, 54, "MH3U     /     G1", 19, GOLD)
                label(im, 32, 104, "Qurupeco", 43, LIGHT, serif=True)
                label(im, 32, 152, "A Voice in the Sand", 23, LIGHT, False)
                dr.line((33, 202, 295, 202), GREEN, 2)
                for k, (name, *_) in enumerate(scenes):
                    y = 254 + 59 * k
                    label(im, 34, y, f"0{k + 1}", 19, GOLD if k == j else "#99b4ac")
                    label(im, 84, y, name, 24, LIGHT if k == j else "#99b4ac", j == k)
                label(im, 33, 620, "OFFLINE RENDER", 17, GOLD)
                label(
                    im,
                    32,
                    656,
                    f"Motion bank {bank}   /   Slot {index}",
                    18,
                    LIGHT,
                    False,
                )
                for f, t in enumerate(np.linspace(0, 1, length)):
                    frame = im.copy()
                    dr = ImageDraw.Draw(frame)
                    dr.rectangle((330, 713, 1279, 719), fill=GRAY)
                    dr.rectangle((330, 713, 330 + int(949 * t), 719), fill=GREEN)
                    place(
                        frame,
                        shot(sample(bank, index, t), 912, 675, angles, bounds),
                        350,
                        21,
                        912,
                        675,
                    )
                    enc.stdin.write(frame.tobytes())
                print("Rendered", title, flush=True)
            enc.stdin.close()
            assert enc.wait() == 0


if __name__ == "__main__":
    run()
