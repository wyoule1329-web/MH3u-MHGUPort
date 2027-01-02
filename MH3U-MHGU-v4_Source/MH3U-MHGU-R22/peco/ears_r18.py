"""Exercise the MHGU 1.4 Kut-Ku ear pose writer on a model's joint table."""

import math
from struct import pack, unpack_from

import numpy as np
from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm_const import (
    UC_ARM_REG_C1_C0_2,
    UC_ARM_REG_FPEXC,
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_S0,
    UC_ARM_REG_SP,
)

ACTOR = 0x1A00000
GEAR = 0x1A20000
JOINTS = 0x1A30000
REMAP = 0x1A40000
STACK = 0x1F00000
DONE = 0x1F00100
VIRTUAL = 0x17A1A48
EARS = 0xD53F64
STRIDE = 160


class EarPose:
    """Run the actor-specific path with synthetic joints. Stub engine services only."""

    def __init__(self, image):
        self.cpu = c = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        c.mem_map(0, 0x2000000)
        c.mem_write(0, image)
        c.reg_write(UC_ARM_REG_C1_C0_2, 0xF00000)
        c.reg_write(UC_ARM_REG_FPEXC, 0x40000000)
        assert unpack_from("<I", image, VIRTUAL + 0x57C)[0] == EARS
        assert unpack_from("<I", image, VIRTUAL + 0xD8)[0] == 0x53AB88
        for addr, value in [
            (ACTOR, VIRTUAL),
            (ACTOR + 0xCAC0, GEAR),
            (ACTOR + 0x1428, GEAR + 0x200),
            (ACTOR + 0x494, JOINTS),
            (ACTOR + 0x498, REMAP),
        ]:
            c.mem_write(addr, pack("<I", value))
        # The identity constant is in BSS and normally initialized on boot.
        identity = unpack_from("<I", image, 0x1839BD0)[0]
        assert identity == 0x191E950
        c.mem_write(identity, np.eye(4, dtype="<f4").tobytes())
        for addr in [0x6FF44, 0x72708, 0x72128, 0x13EFDE8, 0x13EFDF4, 0x72438]:
            c.hook_add(UC_HOOK_CODE, self.service, begin=addr, end=addr)

    def service(self, c, pc, size, ctx):
        if pc == 0x72438:
            self.writes.append(c.reg_read(UC_ARM_REG_R1))
            return
        if pc == 0x6FF44:
            c.reg_write(UC_ARM_REG_R0, self.fold)
        elif pc in (0x13EFDE8, 0x13EFDF4):
            fn = math.sin if pc == 0x13EFDE8 else math.cos
            val = unpack_from("<f", pack("<I", c.reg_read(UC_ARM_REG_S0)))[0]
            c.reg_write(UC_ARM_REG_S0, unpack_from("<I", pack("<f", fn(val)))[0])
        else:
            # Hold the timer at the requested value instead of integrating it.
            assert pc == (0x72708 if self.fold else 0x72128)
        c.reg_write(UC_ARM_REG_PC, c.reg_read(UC_ARM_REG_LR))

    def apply(self, model, timer, seed=None):
        assert 0 <= timer <= 60
        self.writes = []
        self.fold = int(timer > 0)
        c = self.cpu
        joints = np.zeros((model["bones"], STRIDE // 4), "<f4")
        joints[:, 27] = 1.0
        if seed is not None:
            joints[:, 24:28] = seed
        joints[:, 32:35] = np.array([b["pos"] for b in model["bone_list"]])
        c.mem_write(REMAP, bytes(model["remap"]))
        c.mem_write(JOINTS, joints.tobytes())
        c.mem_write(GEAR + 12, pack("<f", timer))
        c.reg_write(UC_ARM_REG_R0, ACTOR)
        c.reg_write(UC_ARM_REG_SP, STACK)
        c.reg_write(UC_ARM_REG_LR, DONE)
        c.emu_start(EARS, DONE, count=3000)
        assert self.writes == [132, 133, 134] and c.reg_read(UC_ARM_REG_PC) == DONE
        after = np.frombuffer(c.mem_read(JOINTS, joints.nbytes), "<f4").reshape(
            joints.shape
        )
        assert np.array_equal(after[:, :24], joints[:, :24])
        assert np.array_equal(after[:, 28:], joints[:, 28:])
        slots = [model["remap"][i] for i in self.writes]
        assert set(np.where((after[:, 24:28] != joints[:, 24:28]).any(1))[0]) <= set(
            slots
        )
        assert np.allclose(np.linalg.norm(after[slots, 24:28], axis=1), 1)
        return {i: after[i, 24:28].copy() for i in slots}
