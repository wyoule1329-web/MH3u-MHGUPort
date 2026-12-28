"""Link the five MH3uV3 actor modules against the final Hunts v18 layout.

The V3 quest board reuses offsets occupied by earlier releases. Keep its
link map separate from the original PreWater v4 link in prewater_em.py.
"""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import tempfile
import tomllib

import alloc
import paths
from prewater import ROOT, require
from prewater_em import run

PACKAGES = {
    "jhen_mohran": "em092_12",
    "hallowed_jhen_mohran": "em092_13",
    "gigginox": "em003_12",
    "baleful_gigginox": "em003_13",
    "giggi": "ems044_12",
}

# SHA-256 of each actor’s sorted (address, length, payload) records in V3.
REFERENCE = {
    "em092_12": "5c54682c695cd9d1259019df5bf1eedd7ec1a9c580366f79abbc70036a9dde2b",
    "em092_13": "b12fb2a5dfc5f96777f0a626b6d829a916dc7fc53e5b7d7e5879c2a3ac90f5d4",
    "em003_12": "b290781e33529d901423cbab7dff79bc3e253042dadf9c8a49dad5291bb68dc9",
    "em003_13": "fb33091fe95e8215b3373eb63748e61d60277ce6ebc1f74e253c7932152c9b5b",
    "ems044_12": "aea8d3d9028b3e300b25b87be2baa915d1f89c2304e2e05309c8fc9b4e03ac7e",
}

# Branch destinations and shared data addresses, relative to the module base.
SYMBOLS = {
    "pw_deck_lookup": 0xfa08,
    "pw_current_quest": 0x108c0,
    "pw_draw_icon": 0x1c0e0,
    "pw_hatch": 0x171200,
    "pw_hatch_dispatch": 0x171208,
    "pw_wake": 0x171900,
    "pw_commit_body": 0x171e00,
    "pw_other_attack": 0x172358,
    "pw_attack_window": 0x172380,
    "pw_ashen_relocated": 0x172940,
    "pw_check_pair": 0x1729e8,
    "pw_electric": 0x172d40,
    "pw_hit_profile": 0x172d98,
    "pw_baleful_zones": 0x173200,
    "pw_lightning": 0x173250,
    "pw_active_hunt": 0x173280,
    "pw_tundra_request": 0x1732e0,
    "pw_land": 0x174900,
    "pw_other_names": 0x176440,
    "pw_caller": 0x176480,
    "pw_other_icons": 0x176500,
    "pw_other_draw": 0x1765a0,
    "pw_tundra_host": 0x1766e0,
    "pw_host_return": 0x1766e8,
    "pw_small_name": 0x1767d4,
    "pw_other_small_name": 0x1767f0,
    "pw_other_small": 0x176d00,
    "pw_result_quest": 0x177200,
    "pw_siege_host": 0x177be0,
    "pw_deck": 0x178650,
    "pw_night": 0x1786a0,
    "pw_siege_request": 0x178890,
    "pw_dispatch_return": 0x178d80,
    "pw_stage_return": 0x17a460,
    "pw_host_lookup": 0x17a900,
    "pw_reserve_fit": 0x17ae00,
    "pw_scale_small": 0x17ae34,
    "pw_is_tundra": 0x17ae90,
    "pw_check_variant": 0x17af20,
    "pw_resident": 0x17af40,
    "pw_name_return": 0x17fc48,
    "pw_small_archive": 0x180724,
    "pw_apply_hitzones": 0x180f88,
    "pw_ashen_entry": 0x183e50,
    "pw_ashen_check": 0x183e58,
    "pw_game_base": 0x1bd454,
    "pw_reserves": 0x251e00,
    "pw_clutch": 0x251f00,
}

# All four large monsters have one row in each of the five tables.
# Each site in ARM is (address, exact linked length).
LARGE = ("em092_12", "em092_13", "em003_12", "em003_13")
TABLES = (("unlock", 0x17a086, 2), ("board", 0x183e20, 12), ("notes", 0x1801a0, 16),
          ("tallies", 0x176c96, 6), ("portrait", 0x177740, 8))
ARM = {
    "em092_12": [
        (0x1696cc, 4), (0x177be0, 24), (0x1784c0, 112), (0x178650, 36),
        (0x178890, 68),
    ],
    "em092_13": [
        (0x1786a0, 52), (0x178900, 128), (0x1794a0, 184), (0x17a45c, 4),
    ],
    "em003_12": [
        (0x28c, 4), (0x10908, 4), (0x171e00, 84), (0x173280, 68),
        (0x1732e0, 84), (0x1766e0, 16), (0x180e6c, 4), (0x180ee8, 4),
    ],
    "em003_13": [
        (0x172354, 4), (0x172940, 12), (0x1729e8, 24), (0x172d40, 72),
        (0x172d98, 36), (0x180f84, 4),
    ],
    "ems044_12": [
        (0x170800, 4), (0x171044, 4), (0x171200, 892), (0x171900, 252),
        (0x1767a0, 24), (0x1767d0, 4), (0x1767d4, 4), (0x1767d8, 8),
        (0x17adc4, 4), (0x17add0, 4), (0x17ae90, 136), (0x17af20, 16),
        (0x17af40, 44),
    ],
}


def layout():
    for index, actor in enumerate(LARGE):
        for label, start, size in TABLES:
            yield actor, label, start + index * size, size
    yield "em003_13", "lightning", 0x173250, 24
    for actor, sites in ARM.items():
        for pc, length in sites:
            yield actor, f"arm.{pc:#x}", pc, length


def sources():
    with (ROOT / "allocations.toml").open("rb") as stream:
        reg = tomllib.load(stream)
    result = {}
    for name, actor in PACKAGES.items():
        package = paths.package_toml(name)
        key = "prewater_jhen" if actor.startswith("em092_") else "prewater_mh3uv3"
        require(package["code"] == actor and reg[key][name]["actors"] == [actor],
                f"Wrong actor for {name}")
        src = ROOT / "monsters/3u" / name / "module" / (actor + ".c")
        require(src.is_file(), f"Missing module {src}")
        result[actor] = src
    require(result.keys() == ARM.keys() == REFERENCE.keys(), "Incomplete V3 module list")
    return result


def link(folder, flags, only=None):
    actors = sources()
    if only:
        actors = {PACKAGES[only]: actors[PACKAGES[only]]}
    (folder / "alloc.h").write_text(alloc.header(), encoding="utf-8")
    (folder / "prewater_ids.h").write_text("/* V3 uses its own quest tables. */\n", encoding="utf-8")
    for actor, src in actors.items():
        run(["clang", *flags, "-Werror", "-I", str(ROOT / "module"), "-I", str(folder),
             "-c", str(src), "-o", actor + ".o"], folder)

    script = [f"{name} = {address:#x};" for name, address in SYMBOLS.items()]
    script.append("SECTIONS {")
    records = []
    end = 0
    for actor, label, address, size in sorted(layout(), key=lambda row: row[2]):
        require(address >= end and size > 0, f"Invalid section at {address:#x}")
        end = address + size
        if actor not in actors:
            continue
        name = f".em{len(records)}"
        records.append((actor, label, address, size))
        script.extend([f" {name} {address:#x} : {{ {actor}.o(.pw.{label}) }}",
                       f' ASSERT(SIZEOF({name}) == {size}, "{actor} {label} size mismatch")'])
    script.extend([" .extra : { *(.pw.*) *(.text*) *(.rodata*) *(.data*) *(.bss*) }",
                   ' ASSERT(SIZEOF(.extra) == 0, "unassigned code or data")', "}"])
    (folder / "v3.ld").write_text("\n".join(script) + "\n", encoding="utf-8")
    run(["ld.lld", "--oformat=binary", "-T", "v3.ld", "-o", "v3.bin",
         *(actor + ".o" for actor in actors)], folder)
    image = (folder / "v3.bin").read_bytes()
    first = records[0][2]
    require(len(image) == records[-1][2] + records[-1][3] - first, "Bad V3 link length")
    return [(actor, label, pc, image[pc-first:pc-first+size]) for actor, label, pc, size in records]


def verify(blocks, only=None):
    """Check every compiled section, including the address and byte count."""
    actors = [PACKAGES[only]] if only else PACKAGES.values()
    hashes = {actor: sha256() for actor in actors}
    for actor, _, pc, payload in blocks:
        hashes[actor].update(struct.pack("<II", pc, len(payload)) + payload)
    return [actor for actor, h in hashes.items() if h.hexdigest() != REFERENCE[actor]]


def build(options, flags):
    from prewater_em import apply
    require(not options.baggi, "Small Baggi belongs to the PreWater v4 profile")
    require(not options.only or options.only in PACKAGES, "Expected an MH3uV3 package")
    require(not options.compile_only or not (options.input or options.output),
            "Omit --input and --output with --compile-only")
    require(not options.output or options.input, "--output requires a V3 --input")
    with tempfile.TemporaryDirectory() as tmp:
        blocks = link(Path(tmp).resolve(), flags, options.only)
    changed = verify(blocks, options.only)
    require(not changed or options.allow_edits, "Modified V3 sections in " + ", ".join(changed))
    print(f"Linked {len(blocks)} ARM sections for {options.only or 'all five MH3uV3 actors'}.")
    if changed:
        print("Changed modules:", ", ".join(changed))
    else:
        print("All selected sections match MH3uV3 through Hunts v18.")
    if options.input:
        manifest = ROOT / "tools/prewater_src/mh3uv3/release.json"
        _, size, checksum = json.loads(manifest.read_text(encoding="utf-8"))["changes"]["exefs/subsdk1"]
        core = options.input.read_bytes()
        require(len(core) == size and sha256(core).hexdigest() == checksum,
                "Expected the original MH3uV3 exefs/subsdk1")
        result = apply(core, blocks, options.allow_edits)
        require(bool(changed) == (result != core), "Core comparison disagrees with section fingerprints")
        if result == core:
            print("Rebuilt core is byte-identical to the supplied V3 core.")
        if options.output:
            options.output.parent.mkdir(parents=True, exist_ok=True)
            with options.output.open("xb") as f:
                f.write(result)
            require(options.output.read_bytes() == result, "V3 output readback failed")
            print("Wrote", options.output)
    return 0


def package_step(name, args):
    """Route the same explicit em step from each package to the central build."""
    import subprocess
    return subprocess.call([sys.executable, str(ROOT / "module/build.py"),
                            "prewater", "em", "--only", name, *args])
