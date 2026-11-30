"""Build the Spec Builds circuit offline from its attributed venue data and the upstream CC0 scans."""

import itertools
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from geometry import Scene
from layout import GRID_SLOTS, LAT_PROFILE, LENGTH, OUT, ROOT, SECTORS, Layout, unit
from materials import materials
from road import pits, roadwork
from venue import buildings, landmarks, terrain


def rounded(a, digits=3):
    return np.asarray(a).round(digits).tolist()


def track_data(layout, pit, lights):
    stations = np.linspace(0, LENGTH, 1122, endpoint=False)

    def sector(s):
        return int(np.searchsorted(SECTORS[1:-1], s, side="right")) + 1

    def forward(s):
        return unit(layout.pt(s + 0.5) - layout.pt(s - 0.5))

    def gate(s):
        w = layout.at(layout.half, s)
        return {
            "s": round(s, 3),
            "left": rounded(layout.pt(s, -w)),
            "right": rounded(layout.pt(s, w)),
            "normal": rounded(forward(s), 6),
        }

    def sample(s):
        i = layout.index(s)
        p = layout.pt(s)
        k = layout.curv[i]
        # An in-bounds seed for both physics classes. The upstream optimiser refines and drives each line.
        ro = float(np.tanh(k * 75) * layout.half[i] * 0.40)
        wr = layout.wall[1][i]
        if not layout.pit_clear[i]:
            # First wall in the grid zone is between the pit fast lane and the circuit.
            lane_m = layout.pit_dist[layout.pit_tree.query(layout.xy[i])[1]]
            wr = (
                max(layout.half[i] + 1, layout.pit_tree.query(layout.xy[i])[0] - 4.96)
                if pit["limitStartM"] - 12 < lane_m < pit["limitEndM"] + 26
                else 65.0
            )
        return {
            "s": round(s, 4),
            "p": rounded(p),
            "r": rounded(layout.pt(s, ro)),
            "t": rounded(forward(s), 6),
            "yProf": rounded(layout.pt(s, LAT_PROFILE)[:, 1]),
            "ro": round(ro, 4),
            "roGt3": round(ro * 0.85, 4),
            "w": round(float(2 * layout.half[i]), 3),
            "b": round(float(np.arctan(layout.bank[i])), 6),
            "g": 1,
            "v": round(min(325, 3.6 * np.sqrt(19 / max(abs(k), 0.0001))), 1),
            "gas": 1,
            "brk": 0,
            "sec": sector(s),
            "turn": int(layout.turn[i]),
            "zone": "main_straight",
            "kL": int(layout.kerbs[-1][i] > 0.5),
            "kR": int(layout.kerbs[1][i] > 0.5),
            "rL": round(layout.runoffs[-1][i], 2),
            "rR": round(layout.runoffs[1][i], 2),
            "gL": round(layout.gravel[-1][i], 2),
            "gR": round(layout.gravel[1][i], 2),
            "wL": round(layout.wall[-1][i], 2),
            "wR": round(wr, 2),
        }

    samples = [sample(s) for s in stations]
    turns = []
    for n, apex in enumerate(layout.apex, 1):
        i = layout.index(apex)
        active = layout.turn == n
        k = layout.curv[i]
        speed = samples[round(apex / LENGTH * len(samples)) % len(samples)]["v"]
        turns.append(
            {
                "number": n,
                "name": f"Turn {n}",
                "complexName": "Four-apex right" if 12 <= n <= 15 else "",
                "sector": sector(apex),
                "elevationM": round(layout.y[i], 2),
                "bankingDeg": round(np.degrees(np.arctan(layout.bank[i])), 2),
                "apexSpeedKmh": speed,
                "gear": int(np.clip(round(speed / 42), 2, 8)),
                "direction": "right" if k > 0 else "left",
                "radiusM": round(1 / max(0.0001, abs(k))),
                "angleDeg": round(np.degrees(abs(layout.curv[active]).sum() * layout.ds)),
                "description": "",
                "sApprox": round(apex, 2),
            }
        )
    # Game grid and light gantry use the same line as lap timing. All slots lie on the grid straight.
    grid = []
    for j in range(GRID_SLOTS):
        s = LENGTH - 7 - 8 * j
        d = 2.8 if j % 2 == 0 else -2.8
        fw = forward(s)
        grid.append(
            {
                "slot": j + 1,
                "s": s,
                "lateral": d,
                "position": rounded(layout.pt(s, d)),
                "yawRad": round(np.arctan2(fw[0], fw[2]), 6),
                "forward": rounded(fw, 6),
            }
        )
    cams = []
    cuts = [
        0,
        310,
        810,
        1450,
        1725,
        2040,
        2390,
        2640,
        2960,
        3280,
        3530,
        3800,
        4070,
        4390,
        4750,
        5210,
        LENGTH,
    ]
    for j, (a, b) in enumerate(itertools.pairwise(cuts)):
        station = a + (b - a) * 0.62
        i = layout.index(station)
        side = -1 if j % 3 else 1
        offset = side * max(layout.half[i] + 1.5, layout.wall[side][i] - 2.0)
        pos = layout.pt(station, offset, 7.8 if j % 3 else 12.5)
        target = layout.pt(station - 67, 0, 1.0)
        cams.append(
            {
                "name": [
                    "Pit straight",
                    "Turn 1",
                    "Drag straight",
                    "Turn 2",
                    "North chicane",
                    "Northern bowl",
                    "Turn 7",
                    "Return esses",
                    "Turn 10",
                    "Sector two",
                    "Four-apex entry",
                    "Four-apex exit",
                    "Infield",
                    "Turn 18",
                    "Back straight",
                    "Turn 20",
                ][j],
                "position": rounded(pos),
                "forward": rounded(unit(target - pos), 6),
                "up": [0, 1, 0],
                "minFov": 12,
                "maxFov": 52,
                "inPoint": round(a / LENGTH, 6),
                "outPoint": round(b / LENGTH, 6),
            }
        )
    bsta = stations[::2]
    bd = {"spacingM": round(stations[2], 4)}
    for name, side in [("Left", -1), ("Right", 1)]:
        bd[name.lower()] = rounded(layout.pt(bsta, side * layout.at(layout.half, bsta)), 2)
        wall = np.array([s["w" + name[0]] for s in samples[::2]])
        bd["wall" + name] = rounded(layout.pt(bsta, side * wall), 2)
    meta = {
        "name": "Kuwait Motor Town",
        "shortName": "Kuwait GP",
        "description": "The original Grand Prix circuit in Ahmadi. Independent Spec Builds reconstruction.",
        "country": "Kuwait",
        "city": "Ahmadi",
        "lengthMeters": LENGTH,
        "widthMeters": "12–15 m (estimated)",
        "pitboxes": 32,
        "direction": "anticlockwise",
        "author": "Spec Builds",
        "geotags": ["lat 28.929", "lon 48.141"],
        "aiWetPaceMargin": 0.22,
        "solarSite": {"latitudeDeg": 28.929, "longitudeDeg": 48.141, "northAzimuthDeg": 180},
        "originOffset": [0, 0, 0],
        "latProfileOffsets": LAT_PROFILE.tolist(),
        "sampleSpacingM": round(stations[1], 6),
        "elevationRangeM": rounded([layout.y.min(), layout.y.max()], 2),
        "baseAltitudeM": layout.base,
        "surfaces": {"roadGrip": 1, "tarmacGrip": 0.75, "kerbGrip": 0.96},
        "nightLighting": {"lamps": lights},
        "mesh": {
            "url": "/tracks/kuwait_motor_town/kuwait_motor_town.glb",
            "scenery": ["/tracks/kuwait_motor_town/scenery/grandstand.glb"],
            "road": "Track_Asphalt_Road",
            "startLights": ["Prop_StartLights_0"],
            "colliders": [
                "Track_Collider_Road",
                "Track_Collider_Wall_Left",
                "Track_Collider_Wall_Right",
                "Track_Collider_Wall_Pit",
                "Track_Collider_Wall_PitOuter",
            ],
        },
    }
    return {
        "metadata": meta,
        "drsZones": [],
        "cameras": cams,
        "turns": turns,
        "sectors": [
            {"id": i + 1, "startS": a, "endS": b, "gate": gate(a)}
            for i, (a, b) in enumerate(itertools.pairwise(SECTORS))
        ],
        "checkpoints": [dict(id=i, **gate(s)) for i, s in enumerate(np.arange(0, LENGTH, 200))],
        "spawnGrid": grid,
        "pitLane": pit,
        "boundaries": bd,
        "samples": samples,
    }


def markings(scene, layout, data):
    def paint(s0, s1, d0, d1):
        scene.strip(
            "Grid markings",
            "White paint",
            np.array(
                [
                    [layout.pt(s0, d0, 0.018), layout.pt(s0, d1, 0.018)],
                    [layout.pt(s1, d0, 0.018), layout.pt(s1, d1, 0.018)],
                ]
            ),
            decal=True,
        )

    paint(-0.18, 0.18, -7.4, 7.4)
    for slot in data["spawnGrid"]:
        s = slot["s"]
        d = slot["lateral"]
        for side in [-1, 1]:
            paint(s - 1.9, s + 2.45, d + side * 1.3 - 0.065, d + side * 1.3 + 0.065)
        paint(s + 2.35, s + 2.49, d - 1.34, d + 1.34)


def optimize_line(line, *options):
    subprocess.run(
        [
            "node",
            "--import",
            "tsx",
            "scripts/ai/optimize-lines.ts",
            "--track",
            "kuwait_motor_town",
            "--line",
            line,
            "--no-mintime",
            "--write",
            "--strict",
            *options,
        ],
        cwd=ROOT,
        check=True,
    )


def refine_turn_eleven():
    """Reserve 65 cm at the fast left apex for the player-style steering controller's tracking error."""
    raw = json.loads((OUT / "track_data.json").read_text())
    centre = raw["turns"][10]["sApprox"] - 8.0
    offsets = [
        sample["ro"] + 0.65 * np.exp(-(((sample["s"] - centre) / 55) ** 2)) for sample in raw["samples"]
    ]
    with TemporaryDirectory() as folder:
        seed = Path(folder) / "turn-11.json"
        seed.write_text(json.dumps(offsets))
        # Keep the checked shape while the upstream solver drives both car models at both grip levels.
        optimize_line("f1", "--seed", str(seed), "--lock", f"0:{LENGTH}", "--iters", "0")


def main():
    layout = Layout()
    scene = Scene()
    cells = materials(scene)
    print("Building track and venue", flush=True)
    lights = roadwork(scene, layout, cells)
    pit = pits(scene, layout, cells)
    terrain(scene, layout)
    seats = buildings(scene, layout, cells)
    landmarks(scene, layout)
    data = track_data(layout, pit, lights)
    markings(scene, layout, data)
    path = OUT / "kuwait_motor_town.glb"
    scene.write(path)
    target = OUT / "track_data.json"
    old = json.loads(target.read_text()) if "--keep-lines" in sys.argv else None
    if old is not None:
        for a, b in zip(data["samples"], old["samples"], strict=True):
            if any(a[key] != b[key] for key in ("p", "w", "b", "yProf", "kL", "kR")):
                raise ValueError("Road geometry changed. Regenerate the racing lines.")
            for key in ("r", "ro", "roGt3", "v", "gas", "brk"):
                a[key] = b[key]
        for turn, previous in zip(data["turns"], old["turns"], strict=True):
            for key in ("apexSpeedKmh", "gear"):
                turn[key] = previous[key]
        for key in ("racingLine", "racingLineGt3", "aiPlans", "aiPlansByLine"):
            if key in old["metadata"]:
                data["metadata"][key] = old["metadata"][key]
    if old != data:
        target.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n")
    print(
        f"{layout.unscaled:.2f} m mapped spline; scale {layout.scale:.7f}; {seats} seats, {len(lights)} floodlights.",
        flush=True,
    )
    subprocess.run(["node", "scripts/tracks/compress-track-glb.mjs", str(path)], cwd=ROOT, check=True)
    if "--lines" in sys.argv:
        optimize_line("f1")
        refine_turn_eleven()
        optimize_line("gt3")


if __name__ == "__main__":
    main()
