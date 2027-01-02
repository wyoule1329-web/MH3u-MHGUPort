"""Targeted static-model fixes to three v16 room archives."""
from formats import MOD, MRL, np, rows, readmodel, model_bytes, repack, faces

def cave(ms):
    # The last face of the strip belongs to a different overlay batch.
    # All three solid corners are present, including one built by v16.
    top, base = ms[66], ms[69]
    assert top['tex'] == base['tex'] == 'jimenA'
    corners = top['pos'][top['tri'][160]]
    fill = np.array([926, 927, 1474])
    assert np.array_equal(base['pos'][fill, ::2], corners[:, ::2])
    assert np.all(base['pos'][fill, 1] == 8) and np.all(corners[:, 1] > 8.6)
    base['ids'] = np.r_[base['ids'], 65535, fill]
    assert np.array_equal(faces(base['ids'])[-1], fill)

    # The west wall near the rib bones shares its triangular faces with
    # two decals. The floor's previous vertical offset cannot separate a
    # vertical wall. Move the earth coating slightly toward the room and
    # taper the pale glaze away from the foot of the cliff.
    for j, tx in ((10, 'bA'), (63, 'jimenA')):
        layer = ms[j]
        assert layer['tex'] == tx and layer['mat'][3] == 0x23baf188
        x, y, z = layer['pos'].astype(float).T
        def fade(t):
            a = np.clip(t, 0, 1)
            return a*a*(3-2*a)
        weight = fade((abs(x)-1540)/290)*fade((1030-abs(z+570))/405)*fade((700-y)/370)
        if j == 10:
            layer['v'][:, 23] = np.rint(layer['v'][:, 23]*(1-weight))
        else:
            layer['pos'][:, 0] += 1.25*weight
            layer['expand'] = 1.5

def ledge(ms):
    # This single cap in the distant ice pass can draw by itself when
    # the adjacent rock in pass 25 is hidden. Collapse the middle index
    # between strip degenerates. No other triangle or vertex changes.
    h = ms[55]
    assert h['tex'] == 'b11' and np.array_equal(h['tri'][12], [16,17,18])
    assert list(h['ids'][29:34]) == [16,16,17,18,18]
    h['ids'][31] = 16
    assert np.array_equal(faces(h['ids']), np.delete(h['tri'], 12, axis=0))

def valley(ms):
    # Reuse the cutout pines in this room. UVs, transforms, atlas and
    # individual vertex tints stay as authored.
    donor = ms[26]
    assert donor['tex'] == 'ki' and donor['mat'][7] >> 24 == 0x8d
    for h in ms[27:36]:
        assert h['tex'] == 'ki' and h['fmt'] == donor['fmt']
        assert h['mat'][7] >> 24 == 0x8c
        h['material'] = donor['material']

    # Keep the cloud cap and haze wholly inside the underlying dome.
    # Scale about the dome's origin, preserving UVs, angles, and the
    # transparent lower edge of the cloud cap.
    assert [h['tex'] for h in ms[57:60]] == ['sora','kiri1','sora2']
    for j, scale in ((58, .984), (59, .945)):
        h = ms[j]
        h['pos'][:] *= scale
        h['expand'] = 470 if j == 58 else 1600

def edit(i,data):
    src = rows(data)
    k, = [j for j,(_,kind,_) in enumerate(src) if kind == MOD]
    lib, = [b for _,kind,b in src if kind == MRL]
    raw = src[k][2]
    model = readmodel(raw,lib)
    assert model_bytes(raw,model) == raw
    {5:cave,7:ledge,8:valley}[i](model['mesh_list'])
    return repack(data,{k:model_bytes(raw,model)})
