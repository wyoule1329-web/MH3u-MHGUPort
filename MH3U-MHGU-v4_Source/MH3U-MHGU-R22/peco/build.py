"""Build and validate the Qurupeco increment against the original V3."""

from scan import *
import flight, equipment, models, runtime, loot, hunt, bird, check
import test_routes as routes, test_gear as gear
import json, subprocess

DEST = OUT / "Qurupeco"
PATCH = DEST / "Qurupeco-G1-V3-patch.zip"


def compile_renderer():
    folder = ROOT / "work/peco"
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-shared",
            "-fPIC",
            str(ROOT / "peco/render.cpp"),
            "-o",
            str(folder / "tri.so"),
        ],
        check=True,
    )


def assemble():
    compile_renderer()
    data, stats = equipment.make()
    parts = hunt.questfiles() | bird.portraits() | models.models()
    banks, report = flight.build_banks()
    actor, choices = bird.enemy(banks)
    ns = runtime.module()
    parts.update(
        {
            NX + bird.BOSS: actor,
            runtime.NS: ns,
            runtime.IPS: runtime.ips(),
            NX + loot.RESULT: loot.results(actor),
            NX + equipment.TUNDRA: data,
        }
    )
    assert len(parts) == 44 and set(parts) & files == {
        runtime.NS,
        runtime.IPS,
        NX + loot.RESULT,
        NX + equipment.TUNDRA,
    }
    assert not (parts.keys() - files) & stock
    stats["checks"] = check.verify(parts, report)
    routes.board_test(ns, parts[NX + ext(Q)])
    for f in [
        routes.routes,
        gear.verify_map,
        gear.verify_loot,
        gear.verify_history,
        gear.verify_selection,
    ]:
        f(ns)
    writezip(PATCH, parts)
    stats.update(
        sha256=sha(PATCH.read_bytes()),
        quest=Q,
        source_clips=len({a for b, i, ids, g, c in report for a in ids}),
        motion_slots=report,
        decisions=choices,
        files={
            k: dict(sha256=sha(v), size=len(v), replace=k in files)
            for k, v in sorted(parts.items())
        },
    )
    (DEST / "build.json").write_text(json.dumps(stats, indent=2) + "\n")
    print("PATCH", PATCH, len(parts), len(choices), stats["sha256"])


if __name__ == "__main__":
    assemble()
