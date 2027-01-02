"""Read back pose keys and skin the actual NX vertex streams for offline checks."""

from scan import *
import motion, keyeval, nxmodel, ctypes
from scipy.spatial.transform import Rotation
from PIL import Image, ImageDraw, ImageFont
import numpy as np

lib = ctypes.CDLL(str(ROOT / "work/peco/tri.so"))


def pose(m, d, o, e, t):
    a, n, f, loop = up(e + "4I", d, o)
    local = np.array(m["local"]).reshape(-1, 4, 4).transpose(0, 2, 1).copy()
    scales = {}
    for i in range(a, a + n * 36, 36):
        v = up(e + "I", d, i)[0]
        joint = v >> 24
        kind = v >> 8 & 255
        if joint == 255:
            continue
        j = m["remap"][joint]
        if j == 255 and m["bones"] == 39:
            continue
        assert j < m["bones"]
        if e == ">":
            buf = bytearray(64)
            buf[:36] = motion.copytrack(buf, d, i, f, f)
            dt, x = keyeval.unpack(buf, 0)
        elif d[i] in (14, 15):
            from kinematics import native_keys

            dt, x = native_keys(d, i)
            dt = dt.astype(int)
        elif d[i] in (16, 17):
            dt, x = [0], np.array([up("<4f", d, i + 16)])
        else:
            dt, x = keyeval.unpack(d, i)
        val = motion.sample(dt, x, np.array([t * (f - 1)]), kind == 0)[0]
        if kind == 0:
            local[j, :3, :3] = Rotation.from_quat(val).as_matrix()
        if kind == 1:
            local[j, :3, 3] = val[:3]
        if kind == 2:
            scales[j] = val[:3]
    for i, s in scales.items():
        local[i, :3, :3] *= s
    for i, z in enumerate(m["bone_list"]):
        if z["parent"] != 255:
            local[i] = local[z["parent"]] @ local[i]
    return local


def geo(m, local, images, skip=()):
    mat = local @ np.array(m["invbind"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    rot = local[:, :3, :3]
    shapes = []
    for s in m["mesh_list"]:
        if s["group"] in skip or s["stride"] != 28 or s["drawMode"] != 0xEFFF:
            continue
        start = s["vertexStart"]
        v = np.frombuffer(
            m["vb"], "u1", 28 * s["numVertices"], s["streamOff"] + start * 28
        ).reshape(-1, 28)
        p = v[:, :6].copy().view("<i2") / 32767
        n = v[:, 8:11].copy().view("i1") / 127
        b = v[:, 16:20]
        uv = v[:, 20:24].copy().view("<f2").astype(float)
        wt = np.column_stack(
            [v[:, 6:8].copy().view("<i2") / 32767, v[:, 24:28].copy().view("<f2")]
        )
        wt = np.column_stack([wt, 1 - wt.sum(1)])
        pos = np.einsum(
            "nmij,nj,nm->ni", mat[b], np.column_stack([p, np.ones(len(p))]), wt
        )[:, :3]
        norm = np.einsum("nmij,nj,nm->ni", rot[b], n, wt)
        idx = (
            np.array(
                list(
                    nxmodel.model.strip_triangles(
                        m["ib"], s["indexStart"], s["numIndices"]
                    )
                )
            )
            - start
        )
        if idx.size:
            img, cut = images[s["material"]]
            shapes.append(
                (
                    np.column_stack([pos, uv, norm])[idx.ravel()].astype("f"),
                    np.ascontiguousarray(img),
                    cut,
                )
            )
    return shapes


def shot(shapes, width, height, angle, bounds=None):
    width *= 2
    height *= 2
    rot = Rotation.from_euler("yxz", angle, degrees=True).as_matrix()
    for p, _, _ in shapes:
        p[:, :3] = p[:, :3] @ rot
        p[:, 5:] = p[:, 5:] @ rot
        p[:, 1] *= -1
    pos = np.concatenate([p[:, :3] for p, _, _ in shapes])
    if bounds is not None:
        pos = bounds
    center = (pos.max(0) + pos.min(0)) / 2
    scale = 0.95 * min(np.array([width, height]) / np.ptp(pos[:, :2], axis=0))
    dest = np.zeros((height, width, 4), "u1")
    dep = np.full((height, width), -1e20, "f")
    ptr = lambda a: ctypes.c_void_p(a.ctypes.data)
    for p, img, alpha in shapes:
        p[:, :3] = (p[:, :3] - center) * scale
        p[:, :2] += [width / 2, height / 2]
        h, w = img.shape[:2]
        lib.triangles(
            ptr(p), len(p), ptr(img), w, h, alpha, ptr(dest), width, height, ptr(dep)
        )
    return Image.fromarray(dest)
