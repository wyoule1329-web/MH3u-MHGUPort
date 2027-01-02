"""Render packed scenery using a simple unlit inspection shader. No game postprocess."""

import subprocess
import zipfile

import moderngl as gl
import numpy as np
import plains_r16 as sp
from PIL import Image, ImageDraw, ImageFont
from plains_r16 import get, mrl_anim, sdl
from revision16 import DISPLAY, NX, R16, UPDATE
from scan import L, M, T, mod, readarc, tex, tm


def interp(keys, t):
    k = np.asarray(keys)
    return np.array([np.interp(t, k[:, 0], v) for v in k.T[1:]])


class Scene:
    def __init__(self, area, size=(960, 540), old=False):
        a = DISPLAY.index(area)
        if old:
            raw = mod(sp.room(a))
        else:
            with zipfile.ZipFile(UPDATE) as z:
                raw = z.read(NX + sp.room(a))
        rows = readarc(raw)[1]
        self.size = size
        self.ctx = ctx = gl.create_standalone_context(backend="egl")
        ctx.enable(gl.DEPTH_TEST | gl.BLEND | gl.CULL_FACE)
        ctx.front_face = "ccw"
        ctx.depth_func = "<="
        ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.fb = ctx.simple_framebuffer(size)
        self.pr = pr = ctx.program(
            vertex_shader="""#version 330
uniform mat4 m;
uniform vec3 moveBy;
uniform vec3 transform;
in vec3 x;
in vec2 t;
in vec4 c;
out vec2 uv;
out vec4 clr;
void main(){
gl_Position=m*vec4(x+moveBy,1.);
float r=transform.z;
uv=mat2(cos(r),sin(r),-sin(r),cos(r))*(t-0.5)+0.5+transform.xy;
clr=c;
}""",
            fragment_shader="""#version 330
in vec2 uv;
in vec4 clr;
uniform sampler2D img;
uniform float blend;
out vec4 color;
void main(){
vec4 a=texture(img,uv);
color=vec4(a.rgb*clr.rgb*2.55,mix(1.,a.a*clr.a,blend));
}""",
        )
        self.elements = []
        keys = [sp.mainkey(a)]
        if area == 1 and not old:
            s = sdl.parse(get(rows, sp.sdlkey(1, "a00"), sp.SDL))
            tr = sdl.objects(s)[0][3]
            self.flight = [
                (t & 0xFFFFFF, *v[:3])
                for t, v in zip(tr["mPos"]["times"], sdl.values(s, tr["mPos"]))
            ]
            keys.append(sdl.values(s, tr["mpModel"])[0])
        images = {}
        for j, key in enumerate(keys):
            g = tm.parse(get(rows, key, M))
            v = np.frombuffer(g["vb"], "u1").reshape(-1, 24)
            lib = {i: (p, anim) for i, _, _, p, anim in sp.bindings(get(rows, key, L))}
            for mesh in g["mesh_list"]:
                path, anim = lib[mesh["material"]]
                kf = mrl_anim.parse(anim)[0]["tracks"][0]["keys"] if anim else None
                if path not in images:
                    rgba = tex.decode(get(rows, path, T))
                    image = ctx.texture(rgba.shape[1::-1], 4, rgba.copy().tobytes())
                    image.build_mipmaps()
                    images[path] = image
                idx = (
                    np.frombuffer(
                        g["ib"], "<u2", mesh["numIndices"] + 1, mesh["indexStart"] * 2
                    )
                    .reshape(-1, 4)[:, :3]
                    .ravel()
                )
                p = v[idx, :12].copy().view("<f4")
                uv = v[idx, 16:20].copy().view("<f2")
                col = v[idx, 20:24].copy() / 255
                vb = ctx.buffer(
                    np.concatenate([p, uv, col], axis=1).astype("f4").tobytes()
                )
                vao = ctx.vertex_array(pr, [(vb, "3f 2f 4f", "x", "t", "c")])
                self.elements.append(
                    (mesh["alpha"], images[path], vao, p.mean(0), path, kf, j)
                )

    def close(self):
        self.ctx.release()

    def render(self, where, yaw, pitch, t, zoom=1.2, skip=None):
        width, height = self.size
        fb, pr = self.fb, self.pr
        fb.use()
        fb.clear(0.58, 0.72, 0.84, 1.0)
        pos = np.array(where, float)
        d = np.deg2rad(yaw)
        f = np.array([np.sin(d), pitch, -np.cos(d)])
        f /= np.linalg.norm(f)
        right = np.cross(f, [0, 1, 0])
        right /= np.linalg.norm(right)
        m = np.eye(4)
        m[:3, :3] = [right, np.cross(right, f), -f]
        m[:3, 3] = -m[:3, :3] @ pos
        proj = np.array(
            [
                [zoom, 0, 0, 0],
                [0, zoom * width / height, 0, 0],
                [0, 0, -1.00015, -8],
                [0, 0, -1, 0],
            ]
        )
        pr["m"].write((proj @ m).T.astype("f4").tobytes())
        for al, img, vao, center, path, keys, bird in sorted(
            self.elements, key=lambda e: (e[0], -np.linalg.norm(e[3] - pos))
        ):
            if skip and skip in path:
                continue
            fb.depth_mask = not bool(al)
            pr["blend"] = float(bool(al))
            tr = interp(keys, t % keys[-1][0]) if keys else np.zeros(5)
            pr["transform"] = tuple(tr[[0, 1, 4]])
            pr["moveBy"] = (
                tuple(interp(self.flight, t % 2400)) if bird else (0.0, 0.0, 0.0)
            )
            img.use()
            vao.render()
        fb.depth_mask = True
        return Image.frombytes("RGB", self.size, fb.read()).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )


# Locked cameras and explicit time scaling. The slowest layers take
# minutes per cycle at the 30-tick reference rate.
VIEWS = [
    (1, (100, 220, 1200), 299, 0.75, 1.3, 1022, 1, "Gliding above the basin"),
    (3, (200, 200, 400), 267, 0.135, 1.38, 820, 3, "Windblown sand"),
    (8, (0, 160, 0), 177, -0.16, 1.25, 0, 8, "Sand across the ground"),
    (9, (-1200, 205, -1420), 346, 0.065, 1.7, 370, 2, "Mist at the ravine"),
    (11, (-1540, 160, 1530), 12, 0.43, 1.85, 56, 1, "Falling sand"),
]


def movie():
    width, height = 960, 540
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
    bold = ImageFont.truetype(font + "-Bold.ttf", 22)
    small = ImageFont.truetype(font + ".ttf", 16)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "960x540",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(R16 / "Sandy-Plains-R16-preview.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for area, pos, yaw, pitch, zoom, start, rate, title in VIEWS:
            sc = Scene(area)
            shade = Image.new("RGBA", (width, height))
            draw = ImageDraw.Draw(shade)
            for y in range(113):
                draw.line(
                    (0, height - y - 1, width, height - y - 1),
                    fill=(9, 14, 20, round(219 * (1 - y / 113) ** 1.45)),
                )
            draw.text((31, 492), title, font=bold, fill="white")
            draw.text(
                (32, 465),
                f"SANDY PLAINS   /   AREA {area}    ·    {rate}×",
                font=small,
                fill="#f5d490",
            )
            draw.text(
                (928, 512),
                "R16   /   Offline render",
                font=small,
                fill="white",
                anchor="rs",
            )
            for i in range(150):
                im = sc.render(pos, yaw, pitch, start + i * rate, zoom)
                im.paste(shade, mask=shade)
                proc.stdin.write(im.tobytes())
            sc.close()
            print("Rendered", area, flush=True)
        proc.stdin.close()
        assert proc.wait() == 0


if __name__ == "__main__":
    movie()
