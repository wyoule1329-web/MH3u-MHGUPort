"""Read complete 3U and GU motion tracks for event alignment and trajectory checks."""

from scan import *
import nxmodel, motion, keyeval
import numpy as np
from scipy.spatial.transform import Rotation as R


def native_keys(d, a):
    ty = d[a]
    if ty not in (14, 15):
        return keyeval.unpack(d, a)
    length, start = up("<II", d, a + 8)
    stride = 6 if ty == 14 else 5
    packed = np.frombuffer(d, "u1", length, start).reshape(-1, stride)
    bound = up("<I", d, a + 32)[0]
    bias = np.array(up("<8f", d, bound))
    delta = packed[:, -1] >> 4
    if ty == 14:
        u, v, w = packed.copy().view("<u2").astype(int).T
        t = (
            np.column_stack(
                (
                    u & 2047,
                    ((u >> 11) << 6) | (v & 63),
                    ((v >> 6) << 1) | (w & 1),
                    (w >> 1) & 2047,
                )
            )
            / 2047
        )
    else:
        # Byte precision suffices for comparing against the game. The low
        # nibble also contributes less than one quantization step per axis.
        t = packed[:, :4] / 255
    keys = t * bias[:4] + bias[4:]
    norms = np.linalg.norm(keys, axis=1, keepdims=True)
    assert abs(norms - 1).max() < 0.006
    return delta, keys / norms


@lru_cache(None)
def skeleton(source):
    return tm.parse(nxmodel.port(pe[3][2], flip=True) if source else one(ku, M))


def local(d, h, order):
    p, n, f, l = up(order + "4I", d, h)
    tracks = {}
    for o in range(p, p + n * 36, 36):
        if order == ">":
            buf = bytearray(64)
            buf[:36] = motion.copytrack(buf, d, o, f, f)
            key = buf[3], buf[1]
            dt, x = keyeval.unpack(buf, 0)
        else:
            key = d[o + 3], d[o + 1]
            dt, x = native_keys(d, o)
        assert key not in tracks
        if len(dt) > 1:
            assert sum(map(int, dt)) == f - 1, (key, d[o], sum(map(int, dt)), f)
        tracks[key] = motion.sample(
            np.array(dt, dtype=int), x, np.arange(f), key[1] in (0, 3)
        )
    return f, l, tracks


def fk(m, f, tracks):
    joints = np.array(m["local"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    mats = np.tile(joints, (f, 1, 1, 1))
    for i, b in enumerate(m["bone_list"]):
        j = b["index"]
        if (j, 0) in tracks:
            mats[:, i, :3, :3] = R.from_quat(tracks[j, 0]).as_matrix()
        if (j, 1) in tracks:
            mats[:, i, :3, 3] = tracks[j, 1][:, :3]
        if (j, 2) in tracks:
            mats[:, i, :3, :3] *= tracks[j, 2][:, None, :3]
        if b["parent"] != 255:
            mats[:, i] = mats[:, b["parent"]] @ mats[:, i]
    return mats
