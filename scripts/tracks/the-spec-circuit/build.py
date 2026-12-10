"""Generate The Spec Circuit's local LibreCorsa track package from layout.json."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from build_blueprint import DEFAULT_LAYOUT, Blueprint, inspect_geometry

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TRACK_ID = "the_spec_circuit"
OUTPUT = ROOT / "public" / "tracks" / TRACK_ID

# Reuse the existing procedural glTF writer, without importing the Kuwait venue builder.
sys.path.append(str(HERE.parent / "kuwait-motor-town"))
from geometry import Scene

NOTICE = """The Spec Circuit · Beltein, Portugal

The circuit is fictional. The route was traced from the project owner's original
hand-drawn sketch. The supplied aerial illustration informed the surroundings.
Road, structures, landscape, signage and vegetation were generated for this
project. See the editable source in scripts/tracks/the-spec-circuit and the build
notes in docs/the-spec-circuit.
"""


def retain_driven_lines(data, previous):
    geometry_fields = ("s", "p", "t", "w", "b", "yProf", "kL", "kR", "rL", "rR", "gL", "gR", "wL", "wR")
    for sample, old in zip(data["samples"], previous["samples"], strict=True):
        if any(sample.get(key) != old.get(key) for key in geometry_fields):
            raise ValueError("The road geometry changed. Build again without --keep-lines and recheck the AI lines.")
        for key in ("r", "ro", "roGt3", "roRoad", "v", "gas", "brk"):
            if key in old:
                sample[key] = old[key]
    old_turns = {turn["number"]: turn for turn in previous["turns"]}
    for turn in data["turns"]:
        old = old_turns.get(turn["number"])
        if old and abs(old["sApprox"] - turn["sApprox"]) < 0.01:
            for key in ("apexSpeedKmh", "gear"):
                turn[key] = old[key]
    for key in ("racingLine", "racingLineGt3", "racingLineRoad", "aiPlans", "aiPlansByLine"):
        if key in previous["metadata"]:
            data["metadata"][key] = previous["metadata"][key]


def main():
    from environment import scenery, terrain
    from road import mark_grid, road
    from track_data import build_track_data

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", type=Path, default=DEFAULT_LAYOUT)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    parser.add_argument("--prototype", action="store_true", help="Build the physical track without venue scenery")
    parser.add_argument("--no-compress", action="store_true", help="Write uncompressed geometry for inspection")
    parser.add_argument("--keep-lines", action="store_true", help="Carry previously checked lines across a scenery-only rebuild")
    args = parser.parse_args()

    layout = Blueprint(json.loads(args.layout.read_text(encoding="utf-8")))
    report = inspect_geometry(layout)
    scene = Scene()
    pit_data, edges = road(scene, layout)
    ground = terrain(scene, layout, edges)
    data = build_track_data(layout, pit_data, edges)
    if not args.prototype:
        scenery(scene, layout, edges, ground, data)
    mark_grid(scene, layout, data["spawnGrid"])

    args.out.mkdir(parents=True, exist_ok=True)
    data_path = args.out / "track_data.json"
    if args.keep_lines:
        retain_driven_lines(data, json.loads(data_path.read_text(encoding="utf-8")))

    with TemporaryDirectory(prefix=".spec-build-", dir=args.out.parent) as folder:
        stage = Path(folder)
        model = stage / f"{TRACK_ID}.glb"
        scene.write(model, asset={"version": "2.0", "generator": "LibreCorsa The Spec Circuit"})
        if not args.no_compress:
            subprocess.run(["node", "scripts/tracks/compress-track-glb.mjs", str(model.resolve())], cwd=ROOT, check=True)
        (stage / "track_data.json").write_text(
            json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n", encoding="utf-8"
        )
        (stage / "NOTICE.txt").write_text(NOTICE, encoding="utf-8")
        for name in (model.name, "NOTICE.txt", "track_data.json"):
            (stage / name).replace(args.out / name)

    print(f"{report['planLengthM']:.0f} m, {len(data['turns'])} turns, {len(data['spawnGrid'])} grid slots, "
          f"{len(pit_data['boxes'])} pit boxes. Wrote {args.out}.")


if __name__ == "__main__":
    main()
