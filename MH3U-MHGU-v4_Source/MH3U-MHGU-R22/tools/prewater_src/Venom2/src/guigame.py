import struct
def u32(d, o): return struct.unpack_from('<I', d, o)[0]
# H[12] instances @H[43] (36 B: +0x10 name, +0x18 first param), H[17] objects @H[47] (36 B: +0x14 name, +0x1c first
# param), H[14] params @H[45] (20 B: +4 type, +0xc name, +0x10 value; type 2 = f32 at H[68] + value), strings @H[65].

def gui_items(d):
    H = struct.unpack_from('<72I', d, 0)
    S = H[65]
    name = lambda o: d[S + o:d.index(b'\0', S + o)].decode('latin1')
    items = [(name(u32(d, H[43] + 36 * i + 0x10)), u32(d, H[43] + 36 * i + 0x18)) for i in range(H[12])]
    items += [(name(u32(d, H[47] + 36 * i + 0x14)), u32(d, H[47] + 36 * i + 0x1c)) for i in range(H[17])]
    starts = sorted(set(s for _, s in items)) + [H[14]]
    out = {}
    for n, s in items:
        e = starts[starts.index(s) + 1]
        out[n] = {name(u32(d, H[45] + 20 * i + 0xc)): (i, u32(d, H[45] + 20 * i + 4), u32(d, H[45] + 20 * i + 0x10))
                  for i in range(s, e)}
    return H, out


def gui_set_floats(d, edits):
    """edits {instance: {param: value}} (f32 params): new values appended to the float pool, the params repointed."""
    H, items = gui_items(d)
    vals = [v for ps in edits.values() for v in ps.values()]
    pool = struct.pack('<%df' % len(vals), *vals)
    pool += b'\0' * (-len(pool) % 16)
    end = H[69]                         # float pool ends where the vector pool starts
    d = bytearray(d[:end] + pool + d[end:])
    k = 0
    for inst, ps in edits.items():
        for pn in ps:
            i, t, _ = items[inst][pn]
            assert t == 2, (inst, pn, t)
            struct.pack_into('<I', d, H[45] + 20 * i + 0x10, end - H[68] + 4 * k)
            k += 1
    for j in [2] + list(range(38, 71)):  # file size + section offsets behind the insertion point (vectors, strings)
        if H[j] >= end: struct.pack_into('<I', d, 4 * j, H[j] + len(pool))
    assert u32(d, 8) == len(d)
    return bytes(d)


def gui_set_pos(d, edits):
    """edits {instance: (x, y)}: PosX / PosY (gui_set_floats)."""
    return gui_set_floats(d, {inst: {'PosX': x, 'PosY': y} for inst, (x, y) in edits.items()})


def gui_set_vec(d, edits):
    """edits {instance: {param: 4 floats}} (vector params, type 4): overwritten in place in the vector pool @H[69];
    each edited vector must be used by that one param only."""
    H, items = gui_items(d)
    users = {}
    for ps in items.values():
        for i, t, v in ps.values():
            if t == 4: users[v] = users.get(v, 0) + 1
    d = bytearray(d)
    for inst, ps in edits.items():
        for pn, vec in ps.items():
            i, t, v = items[inst][pn]
            assert t == 4 and users[v] == 1, (inst, pn, t, users.get(v))
            struct.pack_into('<4f', d, H[69] + v, *vec)
    return bytes(d)


