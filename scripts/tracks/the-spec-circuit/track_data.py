"""Export the track data the LibreCorsa player, AI and worker read."""

from itertools import pairwise

import numpy as np
from scipy.ndimage import gaussian_filter1d


LAT_PROFILE = np.array([-12, -8, -5, -2.5, 0, 2.5, 5, 8, 12])
GRID_SLOTS = 20
MIN_CHECKPOINT_SPACING_M = 50


def rounded(value, digits=3):
    return np.asarray(value).round(digits).tolist()


def at_offset(frame, offset, lift=0):
    right = (frame.right - frame.left) / np.expand_dims(frame.width, -1)
    return frame.centre + np.expand_dims(offset, -1) * right + np.array([0, lift, 0])


def gate(blueprint, station):
    frame = blueprint.frames(station)
    return {"s": round(float(station), 3), "left": rounded(frame.left), "right": rounded(frame.right),
            "normal": rounded(frame.forward, 6)}


def turn_positions(blueprint):
    names, points = zip(*blueprint.config["turnReferencePx"].items())
    apexes = blueprint.arc_distance[blueprint.tree_px.query(points)[1]]
    if len(names) != 10 or not np.all(np.diff(apexes) > 0):
        raise ValueError("The ten numbered sketch turns must follow the driving order")
    return names, apexes


def checkpoint_stations(length, apexes, sector_starts):
    # Cover each feature as well as the long straights. Keep distinct gates far enough apart to be tested one at a time.
    stations = [0]
    for group in (sector_starts[1:], apexes, np.arange(200, length, 200)):
        for station in group:
            delta = np.abs(np.asarray(stations) - station)
            if np.min(np.minimum(delta, length - delta)) >= MIN_CHECKPOINT_SPACING_M:
                stations.append(float(station))
    return sorted(stations)


def cameras(blueprint, edges, apexes):
    # Keep cuts between stations around the track, including the uninterrupted pit straight before the timing line.
    cuts = [0, *[(a + b) / 2 for a, b in pairwise(apexes)], (apexes[-1] + blueprint.length) / 2, blueprint.length]
    result = []
    for index, (start, end) in enumerate(pairwise(cuts)):
        station = start + 0.65 * (end - start)
        side = 1 if index % 3 == 1 else -1
        distance = min(42, edges.at(side, station).wall_offset_m + 3)
        pos = at_offset(blueprint.frames(station), side * distance, 9 + 3 * (index % 2))
        target = at_offset(blueprint.frames(station - 50), 0, 1.2)
        forward = (target - pos) / np.linalg.norm(target - pos)
        result.append({"name": "Pit straight" if index == len(cuts) - 2 else f"Turn {index + 1}",
                       "position": rounded(pos), "forward": rounded(forward, 6), "up": [0, 1, 0],
                       "minFov": 15, "maxFov": 56, "inPoint": round(start / blueprint.length, 6),
                       "outPoint": round(end / blueprint.length, 6)})
    return result


def build_track_data(blueprint, pit_data, edge_data):
    length = blueprint.length
    stations = np.linspace(0, length, round(length / 5), endpoint=False)
    spacing = stations[1]
    frame = blueprint.frames(stations)
    left = edge_data.at(-1, stations)
    right = edge_data.at(1, stations)
    names, apexes = turn_positions(blueprint)
    sectors = np.r_[blueprint.sectors, length]
    sample_sectors = np.searchsorted(sectors, stations, side="right")
    turns = np.zeros(len(stations), dtype=int)
    for number, apex in enumerate(apexes, 1):
        before = (apex - apexes[number - 2]) % length
        after = (apexes[number % len(apexes)] - apex) % length
        distance = abs((stations - apex + length / 2) % length - length / 2)
        turns[distance <= min(65, 0.4 * min(before, after))] = number

    # In-bounds initial line. The same sample order is used for class-specific optimisation and benchmarking.
    line = gaussian_filter1d(np.tanh(frame.curvature * 70) * frame.width * 0.18, 16 / spacing, mode="wrap")
    race_line = at_offset(frame, line)
    profile = frame.centre[:, 1, None] - np.tan(frame.bank[:, None]) * LAT_PROFILE
    speeds = np.minimum(325, 3.6 * np.sqrt(15 / np.maximum(abs(frame.curvature), 0.0001)))
    samples = [
        {"s": round(float(s), 4), "p": rounded(frame.centre[i]), "r": rounded(race_line[i]),
         "t": rounded(frame.forward[i], 6), "yProf": rounded(profile[i]),
         "ro": round(float(line[i]), 4), "roGt3": round(float(line[i] * 0.85), 4),
         "w": round(float(frame.width[i]), 3), "b": round(float(frame.bank[i]), 6), "g": 1,
         "v": round(float(speeds[i]), 1), "gas": 1, "brk": 0, "sec": int(sample_sectors[i]), "turn": int(turns[i]),
         "zone": "main_straight", "kL": int(left.kerb_width_m[i] > 0.15), "kR": int(right.kerb_width_m[i] > 0.15),
         "rL": round(float(left.runoff_m[i]), 2), "rR": round(float(right.runoff_m[i]), 2),
         "gL": round(float(left.gravel_m[i]), 2), "gR": round(float(right.gravel_m[i]), 2),
         "wL": round(float(left.wall_offset_m[i]), 2), "wR": round(float(right.wall_offset_m[i]), 2)}
        for i, s in enumerate(stations)
    ]

    turn_data = []
    for number, (name, apex) in enumerate(zip(names, apexes), 1):
        peak = blueprint.frames(apex)
        active = turns == number
        curvature = peak.curvature
        speed = speeds[round(apex / spacing) % len(speeds)]
        turn_data.append({"number": number, "name": f"Turn {number}", "complexName": str(name),
                          "sector": int(np.searchsorted(sectors, apex, side="right")),
                          "elevationM": round(float(peak.centre[1]), 2), "bankingDeg": round(float(np.degrees(peak.bank)), 2),
                          "apexSpeedKmh": round(float(speed), 1), "gear": int(np.clip(round(speed / 42), 2, 8)),
                          "direction": "right" if curvature > 0 else "left",
                          "radiusM": round(float(1 / max(0.0001, abs(curvature))), 1),
                          "angleDeg": round(float(np.degrees(abs(frame.curvature[active]).sum() * spacing)), 1),
                          "description": "", "sApprox": round(float(apex), 2)})

    grid = []
    for index in range(GRID_SLOTS):
        station = length - 7 - 8 * index
        lateral = 2.85 if index % 2 == 0 else -2.85
        slot = blueprint.frames(station)
        grid.append({"slot": index + 1, "s": station, "lateral": lateral, "position": rounded(at_offset(slot, lateral)),
                     "yawRad": round(float(slot.heading), 6), "forward": rounded(slot.forward, 6)})

    boundary_stations = stations[::2]
    bounds = blueprint.frames(boundary_stations)
    bleft = edge_data.at(-1, boundary_stations).wall_offset_m
    bright = edge_data.at(1, boundary_stations).wall_offset_m
    boundaries = {"spacingM": round(2 * spacing, 4), "left": rounded(bounds.left, 2), "right": rounded(bounds.right, 2),
                  "wallLeft": rounded(at_offset(bounds, -bleft), 2), "wallRight": rounded(at_offset(bounds, bright), 2)}
    return {
        "metadata": {
            "name": "The Spec Circuit", "shortName": "The Spec Circuit", "country": "Portugal", "city": "Beltein",
            "description": "A fictional Portuguese circuit from the hand-drawn layout, with a long main straight and ten numbered turns.",
            "lengthMeters": length, "widthMeters": "12–16 m", "pitboxes": len(pit_data["boxes"]),
            "direction": "anticlockwise", "author": "Spec Builds", "geotags": ["Portugal"],
            "solarSite": {"latitudeDeg": 39.72, "longitudeDeg": -8.22, "northAzimuthDeg": 180},
            "originOffset": [0, 0, 0], "latProfileOffsets": LAT_PROFILE.tolist(), "sampleSpacingM": round(spacing, 6),
            "elevationRangeM": [0, blueprint.config["targetReliefM"]], "baseAltitudeM": 130,
            "requireCheckpoints": True,
            "surfaces": {"roadGrip": 1, "tarmacGrip": 0.75, "kerbGrip": 0.96},
            "mesh": {"url": "/tracks/the_spec_circuit/the_spec_circuit.glb", "road": "Track_Asphalt_Road",
                     "startLights": ["Prop_StartLights_0"],
                     "colliders": ["Track_Collider_Road", "Track_Collider_Wall_Left", "Track_Collider_Wall_Right",
                                   "Track_Collider_Wall_Pit", "Track_Collider_Wall_PitOuter"]},
        },
        "drsZones": [], "cameras": cameras(blueprint, edge_data, apexes), "turns": turn_data,
        "sectors": [{"id": i, "startS": round(a, 3), "endS": round(b, 3), "gate": gate(blueprint, a)}
                    for i, (a, b) in enumerate(pairwise(sectors), 1)],
        "checkpoints": [dict(gate(blueprint, station), id=i) for i, station in
                        enumerate(checkpoint_stations(length, apexes, blueprint.sectors))],
        "spawnGrid": grid, "pitLane": pit_data, "boundaries": boundaries, "samples": samples,
    }
