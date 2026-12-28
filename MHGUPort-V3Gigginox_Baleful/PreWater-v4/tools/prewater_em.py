"""Compile the EM sections owned by the imported PreWater v4 packages."""
import argparse
import concurrent.futures
import hashlib
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

import alloc
import paths
from prewater import ROOT, require, tables

# SHA-256 of the v4 sections in address order, with relocated names zeroed.
REFERENCE = 'a56ee7323b95064d2f3117a8634bf0e4cc53ccbfe3894de0fe80c486bcafb6d1'

# Fixed ABI of PreWater v4. (section, offset after the NSO header, exact byte count).
# Registration rows use module/port.h. Tally and shell order come from
# PreviewFix/records.py and Subspecies/code9.py in tools/prewater_src.
REGISTRY = ['em085_02', 'em044_01', 'em049_01', 'em046_01']
NOTES = ['em085_13', 'em047_13', 'ems034_13', 'em037_02', None,
         'em045_12', 'em037_12', 'em055_12', 'em042_12']
TALLIES = [('em037_02', 1), ('em037_12', 1), ('em045_12', 1), ('em047_13', 1),
           ('em055_12', 1), ('em042_12', 1), ('em085_13', 2), ('ems034_13', 16),
           ('em012_01', 2)]
SHELLS = {'em045_12': (1, 13, 32), 'em037_12': (0, 1), 'em055_12': (1,), 'em042_12': (0, 1)}
ARM = {
    'em012_01': [
        (0x28c, 4), (0x12cc, 4), (0x7ba4, 4), (0x1538f4, 4),
        (0x176440, 24), (0x176460, 24), (0x176480, 28), (0x176500, 104),
        (0x1765a0, 132), (0x17a004, 4), (0x17fa24, 4), (0x17fa44, 4),
        (0x17fbbc, 4), (0x17fc00, 4), (0x17fcac, 4), (0x17fe80, 4),
        (0x181f98, 4), (0x183280, 32), (0x183e20, 16), (0x183e50, 60),
    ],
    'em037_02': [
        (0x3d04, 4), (0x6ddc, 4), (0x176000, 344), (0x176200, 52),
        (0x176250, 12), (0x176280, 424), (0x178834, 52), (0x178a20, 4),
        (0x178a40, 248), (0x178c4c, 4), (0x178c54, 4), (0x178c60, 4),
        (0x178cb8, 4), (0x178e40, 152), (0x179050, 196), (0x179130, 44),
        (0x179170, 44), (0x1792a0, 48), (0x179300, 24), (0x179340, 32),
        (0x179380, 16), (0x179650, 32), (0x180b60, 540), (0x181bb8, 4),
        (0x181c20, 88), (0x181f10, 4), (0x181f28, 16),
    ],
    'ems040_13': [(0x17c908, 52)],
    'em047_13': [(0x17f220, 20)], 'em085_13': [(0x17f234, 40)],
    'em045_12': [(0x180704, 12), (0x18214c, 8)], 'em037_12': [
        (0x176e00, 304), (0x176fc0, 72), (0x177020, 44), (0x177800, 36),
        (0x177900, 152), (0x177a00, 104), (0x178c44, 4),
        (0x180710, 36)],
    'em055_12': [(0x182100, 16)], 'em042_12': [(0x182110, 16)],
    'em085_02': [(0x182120, 44)], 'ems034_13': [
        (0x176d00, 56), (0x176d50, 56), (0x17d800, 12),
        (0x182a60, 24), (0x182a80, 24)]}


def layout():
    for i, actor in enumerate(REGISTRY):
        yield actor, 'registry', 0x1bb0e4 + i * 208, 208
    for i, actor in enumerate(NOTES):
        if actor:  # The fifth row belongs to G Crimson Fatalis.
            yield actor, 'notes', 0x180100 + i * 16, 16
    # Ashen takes the old end markers and appends new terminators.
    yield 'em012_01', 'notes', 0x180190, 32
    yield 'em012_01', 'unlock', 0x17a084, 2
    yield 'em012_01', 'probe', 0x1832a0, 110
    yield 'em012_01', 'board', 0x183e14, 12
    address = 0x176c00  # active tally table, including the final zero record
    for actor, count in TALLIES:
        yield actor, 'tallies', address, 6 * count
        address += 6 * count
    address = 0x181d80
    for actor, families in SHELLS.items():
        yield actor, 'shells', address, 16 * len(families)
        address += 16 * len(families)
    for actor, blocks in ARM.items():
        for address, length in blocks:
            yield actor, f'arm.{address:#x}', address, length


def sources(only=None):
    actors = {}
    packages = alloc.load()['prewater']
    for field in ('actors', 'stage_actors'):
        for key, spec in packages.items():
            directory = Path(paths.package_dir(key)) / 'module'
            for actor in spec.get(field, []):
                require(actor not in actors, f'{actor} has multiple packages')
                actors[actor] = directory / (actor + '.c')
        if field == 'actors':
            require(set(actors) == {r[0] for r in layout()}, 'EM layout differs from allocations.toml')
    if only:
        actors = {a: p for a, p in actors.items() if p.parents[1].name == only}
        require(actors, f'no EM sources for {only}')
    return actors


def header():
    lines = []
    for key, spec in alloc.load()['prewater'].items():
        if 'registry_index' not in spec:
            continue
        code = spec['actors'][0]
        ident = int(code[2:5]) | int(code[-2:]) << 8
        require(REGISTRY.index(code) + 177 == spec['registry_index'], f'{key}: moved registry entry')
        quests = spec['registry_quests']
        require(quests[0] == spec['quests'][0] and len(quests) <= 12, f'{key}: registry quest mismatch')
        size, = paths.package_toml(key)['size'][key]
        fields = dict(ID=ident, INDEX=spec['registry_index'], DONOR=spec['donor_index'],
                      NAME=spec['name_entry'], NOTES=spec['notes_entry'], STAGE=spec['stage_index'],
                      STAGE_MASK=(1 << len(quests)) - 1 if spec['stage_index'] else 0,
                      QUESTS=', '.join(map(str, quests)), SIZE=f'{size}f')
        lines.extend(f'#define {code.upper()}_{k} {v}' for k, v in fields.items())
    # GU indexes the two resources by their path CRC, never by the shell number alone.
    for actor, families in SHELLS.items():
        base = actor[:5] + '_00'
        for family in families:
            def path_id(stem):
                path = f'shell/em/{stem}_shell{family:02}/{stem}_{family:02}'
                return zlib.crc32(path.replace('/', chr(92)).encode()) ^ 0xffffffff
            lines.append(f'#define {actor.upper()}_SHELL{family:02} {path_id(base):#x}u, {path_id(actor):#x}u')
    return '\n'.join(lines) + '\n'


def run(args, folder):
    proc = subprocess.run(args, cwd=folder, capture_output=True, text=True)
    require(proc.returncode == 0, f'{args[0]} failed:\n{proc.stdout}{proc.stderr}')


def compile_em(folder, flags, only=None):
    actors = sources(only)
    (folder / 'alloc.h').write_text(alloc.header(), encoding='utf-8')
    (folder / 'prewater_ids.h').write_text(header(), encoding='utf-8')

    def compile_one(actor):
        run(['clang', *flags, '-Werror', '-I', str(ROOT / 'module'), '-I', str(folder),
             '-c', str(actors[actor]), '-o', actor + '.o'], folder)

    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(actors))) as pool:
        list(pool.map(compile_one, actors))
    print(f'{len(actors)} PreWater EM sources compiled for ARMv7')
    return actors


def link(folder, flags):
    actors = compile_em(folder, flags)
    # Tundra resolves small Baggi through a stage archive, outside the NSO.
    import prewater_baggi
    prewater_baggi.profile(folder)
    del actors['ems034_00']
    rows = sorted(layout(), key=lambda r: r[2])
    lines = [
        'pw_default_actor = 0xe0d8;',
        'pw_current_quest = 0x108c0;',
        'pw_draw_icon = 0x1c0e0;',
        'pw_ashen_name = 0x176440;',
        'pw_ashen_host = 0x176460;',
        'pw_ashen_caller = 0x176480;',
        'pw_ashen_icon = 0x176500;',
        'pw_ashen_draw = 0x1765a0;',
        'pw_other_quests = 0x17a100;',
        'pw_slot_done = 0x17ab24;',
        'pw_other_slots = 0x17cb00;',
        'pw_name_done = 0x17fc48;',
        'pw_other_draw = 0x180200;',
        'pw_other_names = 0x180780;',
        'pw_other_icons = 0x180900;',
        'pw_other_hosts = 0x180980;',
        'pw_completion_probe = 0x181414;',
        'pw_ashen_gate = 0x183280;',
        'pw_ashen_slot = 0x183e20;',
        'pw_ashen_spawn = 0x183e50;',
        'pw_quill_tail = 0x176300;',
        'pw_quill_angle = 0x176340;',
        'pw_wroggi_spawn_cv = 0x176d00;',
        'pw_wroggi_name_cv = 0x176d50;',
        'pw_green_action = 0x176e00;',
        'pw_green_request = 0x176fc0;',
        'pw_green_result = 0x177020;',
        'pw_green_fan = 0x177800;',
        'pw_green_close = 0x177818;',
        'pw_green_sample = 0x177900;',
        'pw_green_aim = 0x177a00;',
        'pw_lucent_continue = 0x178c48;',
        'pw_motion_done = 0x178d80;',
        'pw_lucent_quest_id = 0x108c0;',
        'pw_lucent_ai_next = 0x2deb0;',
        'pw_lucent_attack_ex = 0x92cb8;',
        'pw_lucent_release = 0x176000;',
        'pw_lucent_profile = 0x176200;',
        'pw_lucent_save_request = 0x176250;',
        'pw_lucent_aim = 0x176280;',
        'pw_lucent_tail_hit = 0x178a40;',
        'pw_lucent_cloak_exit = 0x178d48;',
        'pw_lucent_motion = 0x179050;',
        'pw_lucent_motion_return = 0x17910c;',
        'pw_lucent_begin_shot = 0x179130;',
        'pw_lucent_confirm_shot = 0x179170;',
        'pw_lucent_bind = 0x1792a0;',
        'pw_lucent_detach = 0x179300;',
        'pw_lucent_tick = 0x179340;',
        'pw_lucent_clear_stamps = 0x179380;',
        'pw_lucent_spin_hit = 0x179650;',
        'pw_lucent_launch = 0x180b60;',
        'pw_lucent_lookup = 0x181c20;',
        'pw_lucent_shell_cleanup = 0x181cd0;',
        'pw_lucent_preload = 0x181f28;',
        'pw_request_done = 0x17a45c;',
        'pw_check_uroktor = 0x17c908;',
        'pw_check_wroggi = 0x17f218;',
        'pw_select_13 = 0x17f24c;',
        'pw_wroggi_name = 0x17f334;',
        'pw_check_subspecies = 0x180700;',
        'pw_check_steel = 0x180704;',
        'pw_select_12 = 0x180724;',
        'pw_check_subspecies_name = 0x1807c0;',
        'pw_load_steel_quest = 0x18214c;',
        'pw_volcano_quest = 0x17cc00;', 'SECTIONS {']
    end = 0
    for i, (actor, label, loc, length) in enumerate(rows):
        require(loc >= end, f'{actor}: overlapping EM regions')
        end = loc + length
        lines += [f' .em{i} {loc:#x} : {{ {actor}.o(.pw.{label}) }}',
                  f' ASSERT(SIZEOF(.em{i}) == {length}, "{actor} {label} size mismatch")']
    lines += [' .extra : { *(.pw.*) *(.text*) *(.rodata*) *(.data*) *(.bss*) }',
              ' ASSERT(SIZEOF(.extra) == 0, "unassigned EM code or data")', '}']
    (folder / 'em.ld').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    run(['ld.lld', '--oformat=binary', '-T', 'em.ld', '-o', 'em.bin',
         *(k + '.o' for k in actors)], folder)
    raw = (folder / 'em.bin').read_bytes()
    first = rows[0][2]
    require(len(raw) == end - first, 'unexpected EM linker output size')
    return [(actor, label, loc, raw[loc-first:loc-first+length]) for actor, label, loc, length in rows]


def apply(core, compiled, allow_edits):
    # Keep the name pointers and every byte outside of the owned ranges.
    data = bytearray(core)
    changed = []
    for actor, label, address, payload in compiled:
        if label == 'registry':
            require(payload[:4] == bytes(4), f'{actor}: name pointer belongs to the existing module')
            address += 4
            payload = payload[4:]
        start = 256 + address
        if core[start:start + len(payload)] != payload:
            changed.append(f'{actor} {label} at {address:#x}')
        data[start:start + len(payload)] = payload
    if changed:
        require(allow_edits, 'Differences from PreWater v4:\n' + '\n'.join(changed))
        print('Changed sections:', ', '.join(changed))
        for i in range(3):
            off, _, size = struct.unpack_from('<III', data, 16 + i * 16)
            h = 0xa0 + i * 32
            if any(data[h:h + 32]):
                data[h:h + 32] = hashlib.sha256(data[off:off+size]).digest()
    return bytes(data)


def main(args, flags):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compile-only', action='store_true', help='link the EM sections without a local game')
    parser.add_argument('--baggi', action='store_true', help='build Tundra small Baggi in a separate RomFS')
    parser.add_argument('--only', help='compile the EM files of one package without linking')
    parser.add_argument('--allow-edits', action='store_true', help='permit reviewed changes inside the fixed sections')
    parser.add_argument('--mh3uv3', action='store_true', help='link the five V3 additions, including both sieges')
    parser.add_argument('--input', type=Path, help='compare with the original V3 exefs/subsdk1')
    parser.add_argument('--output', type=Path)
    opts = parser.parse_args(args)
    try:
        import prewater_mh3uv3_em as v3
        if opts.mh3uv3 or opts.only in v3.PACKAGES:
            return v3.build(opts, flags)
        require(not opts.input, '--input requires a V3 actor or --mh3uv3')
        if opts.output is None:
            opts.output = ROOT / 'module/out/prewater-em/subsdk1'
        _, files = tables()
        with tempfile.TemporaryDirectory() as tmp:
            if opts.baggi:
                import prewater_baggi
                require(not (opts.only or opts.compile_only) and opts.output == ROOT / 'module/out/prewater-em/subsdk1',
                        '--baggi takes only the optional --allow-edits flag')
                folder = Path(tmp).resolve()
                compile_em(folder, flags, 'great_baggi')
                prewater_baggi.build(folder, files, opts.allow_edits)
                return 0
            if opts.only:
                compile_em(Path(tmp).resolve(), flags, opts.only)
                return 0
            blocks = link(Path(tmp).resolve(), flags)
        print(f'Linked {len(blocks)} EM sections')
        if opts.compile_only:
            digest = hashlib.sha256()
            for _, _, address, payload in blocks:
                digest.update(struct.pack('<II', address, len(payload)) + payload)
            if digest.hexdigest() == REFERENCE:
                print('All linked EM sections match PreWater v4.')
            else:
                require(opts.allow_edits, 'EM sections differ from PreWater v4. Review your changes first.')
                print('Modified EM sections linked.')
            return 0
        _, original, size, checksum = files['exefs/subsdk1']
        core = original.read_bytes()
        require(len(core) == size and hashlib.sha256(core).hexdigest() == checksum,
                'Expected the original PreWater v4 core. Restore it before rebuilding.')
        result = apply(core, blocks, opts.allow_edits)
        require(opts.output.resolve() != original.resolve(), 'Choose a separate output file')
        if opts.output.exists():
            require(opts.output.read_bytes() == result, f'{opts.output} exists. Choose another --output path.')
        else:
            opts.output.parent.mkdir(parents=True, exist_ok=True)
            with opts.output.open('xb') as f:
                f.write(result)
        require(opts.output.read_bytes() == result, 'EM output readback failed')
        print('Byte-identical to the shipped core.' if result == core else 'Built a modified core.', opts.output)
    except (KeyError, OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0
