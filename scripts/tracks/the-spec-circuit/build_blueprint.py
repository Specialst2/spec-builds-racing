"""Build the metric circuit plan and profile from the editable sketch trace."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicHermiteSpline, CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

SAMPLES_STEP_M = 5.0
CHECK_STEP_M = 1.0
BEND_RADIUS_WINDOW_M = 20.0
NONLOCAL_STATION_GAP_M = 100.0
DEFAULT_LAYOUT = Path(__file__).with_name("layout.json")


def chord_distances(points):
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def side_right(tangent):
    return np.stack([-tangent[..., 1], tangent[..., 0]], axis=-1)


def smoothstep(value):
    value = np.clip(value, 0.0, 1.0)
    return value**3 * (value * (value * 6.0 - 15.0) + 10.0)


def sampled_distance(length, step):
    return np.linspace(0.0, length, int(np.ceil(length / step)), endpoint=False)


def fit_plan(anchors, main_straight, length_m, smoothing_m):
    """Interpolate the ordered trace, remove pixel-scale noise and preserve the straight."""
    wrapped = np.vstack([anchors, anchors[0]])
    supported = [wrapped[0]]
    for a, b in zip(wrapped[:-1], wrapped[1:]):
        # Extra collinear knots limit bending across long gaps in the trace.
        if np.linalg.norm(b - a) > 65.0:
            supported.extend([a + (b - a) * 0.18, a + (b - a) * 0.82])
        supported.append(b)
    base_parameter = chord_distances(supported)
    base = CubicSpline(base_parameter, supported, bc_type="periodic")
    dense = np.linspace(0.0, base_parameter[-1], int(np.ceil(base_parameter[-1] / 0.4)) + 1)
    base_distance = chord_distances(base(dense))
    stations_px = sampled_distance(base_distance[-1], 0.5)
    base_points = base(np.interp(stations_px, base_distance, dense))
    scale_guess = length_m / base_distance[-1]
    sigma = smoothing_m / (stations_px[1] * scale_guess)
    if sigma > 0.0:
        raw = gaussian_filter1d(base_points, sigma, axis=0, mode="wrap")
    else:
        raw = base_points.copy()

    # Project the traced straight onto its reference axis with a smooth lead-in at both ends.
    start_i, end_i = cKDTree(base_points).query(main_straight)[1]
    if start_i <= end_i or end_i == 0:
        raise ValueError("Order the straight reference points in the driving direction across station zero")
    straight_start_px, straight_end_px = stations_px[[start_i, end_i]]
    outside_px = np.minimum(np.maximum(stations_px - straight_end_px, 0),
                            np.maximum(straight_start_px - stations_px, 0))
    weight = 1.0 - smoothstep(outside_px / 22.0)
    straight_direction = main_straight[1] - main_straight[0]
    normal = side_right(straight_direction / np.linalg.norm(straight_direction))
    signed_offset = (raw - main_straight[0]) @ normal
    raw -= (signed_offset * weight)[:, None] * normal

    parameter = np.r_[stations_px, base_distance[-1]]
    curve = CubicSpline(parameter, np.vstack([raw, raw[0]]), bc_type="periodic")
    dense_parameter = np.linspace(0, parameter[-1], 2 * len(stations_px) + 1)
    dense_points = curve(dense_parameter)
    arc_distance_px = chord_distances(dense_points)
    scale = length_m / arc_distance_px[-1]
    arc_distance_m = arc_distance_px * scale
    straight_stations = np.interp([straight_start_px, straight_end_px], dense_parameter, arc_distance_m)
    return curve, dense_parameter, arc_distance_m, cKDTree(dense_points[:-1]), scale, straight_stations


@dataclass
class Frames:
    centre: np.ndarray
    left: np.ndarray
    right: np.ndarray
    forward: np.ndarray
    heading: np.ndarray
    width: np.ndarray
    bank: np.ndarray
    grade: np.ndarray
    curvature: np.ndarray


class Blueprint:
    def __init__(self, config):
        self.config = config
        self.length = float(config["targetPlanLengthM"])
        self.sectors = np.asarray(config["sectorsStartM"], dtype=float)
        if (self.sectors.shape != (3,) or self.sectors[0] != 0
                or np.any(np.diff(self.sectors) <= 0) or self.sectors[-1] >= self.length):
            raise ValueError("Supply three ordered sector starts beginning at station zero")
        anchors_px = np.asarray([point for part in config["planSegments"] for point in part["anchorsPx"]], dtype=float)
        straight_px = np.asarray(config["mainStraightReferencePx"], dtype=float)
        if len(np.unique(anchors_px, axis=0)) != len(anchors_px) or np.linalg.norm(straight_px[1] - straight_px[0]) == 0.0:
            raise ValueError("Supply distinct plan anchors and distinct straight endpoints")
        plan = fit_plan(anchors_px, straight_px, self.length, config["planSmoothingM"])
        self.curve, self.parameter, self.arc_distance, self.tree_px, self.scale, self.straight = plan
        self.origin_px = self.curve(0)
        self.width_spline = self.profile(config["widthKnotsM"], preserve_range=True)
        height_spline = self.profile(config["elevationKnotsM"])
        extrema = height_spline.derivative().roots(extrapolate=False)
        extrema = height_spline(np.r_[0, extrema, self.length])
        self.height_min = float(np.min(extrema))
        height_range = float(np.ptp(extrema))
        if height_range <= 0:
            raise ValueError("Supply a varied elevation profile")
        self.height_scale = config["targetReliefM"] / height_range
        self.height_spline = height_spline

        stations = sampled_distance(self.length, 2.0)
        _, _, curvature = self.plan_at(stations)
        banking = config["banking"]
        limit = banking["maximumCrossfallPercent"] / 100.0
        drainage = banking["straightCrossfallPercent"] / 100.0
        crossfall = curvature * 2.8 + drainage * (1.0 - np.clip(abs(curvature) * 150.0, 0.0, 1.0))
        crossfall = gaussian_filter1d(np.clip(crossfall, -limit, limit), 8.0 / stations[1], mode="wrap")
        self.bank_spline = CubicSpline(np.r_[stations, self.length], np.r_[crossfall, crossfall[0]], bc_type="periodic")

    def profile(self, knots, preserve_range=False):
        stations, values = np.asarray(knots, dtype=float).T
        if stations[0] != 0.0 or stations[-1] != self.length or values[0] != values[-1]:
            raise ValueError("Close each profile with matching values at zero and the plan length")
        if preserve_range:
            return CubicHermiteSpline(stations, values, np.zeros_like(values), extrapolate="periodic")
        return CubicSpline(stations, values, bc_type="periodic")

    def plan_at(self, stations):
        parameter = np.interp(np.mod(stations, self.length), self.arc_distance, self.parameter)
        xz = (self.curve(parameter) - self.origin_px) * self.scale
        speed = self.curve(parameter, 1)
        speed_norm = np.linalg.norm(speed, axis=-1)
        tangent = speed / np.expand_dims(speed_norm, -1)
        curvature = cross(speed, self.curve(parameter, 2)) / (speed_norm**3 * self.scale)
        return xz, tangent, curvature

    def frames(self, stations):
        stations = np.mod(stations, self.length)
        xz, tangent, curvature = self.plan_at(stations)
        right = side_right(tangent)
        y = (self.height_spline(stations) - self.height_min) * self.height_scale
        grade = self.height_spline(stations, 1) * self.height_scale
        crossfall = self.bank_spline(stations)
        start, end = self.straight
        distance_outside = np.minimum(np.maximum(stations - end, 0), np.maximum(start - stations, 0))
        straight_weight = 1.0 - smoothstep(distance_outside / self.config["straightWidthTransitionM"])
        width = self.width_spline(stations) * (1.0 - straight_weight) + self.config["mainStraightWidthM"] * straight_weight
        half = width / 2.0
        offset = right * np.expand_dims(half, -1)

        def xyz(plan, elevation):
            return np.stack([plan[..., 0], elevation, plan[..., 1]], axis=-1)

        forward = xyz(tangent, grade) / np.expand_dims(np.hypot(1.0, grade), -1)
        heading = np.arctan2(tangent[..., 0], tangent[..., 1])
        return Frames(xyz(xz, y), xyz(xz - offset, y + half * crossfall), xyz(xz + offset, y - half * crossfall),
                      forward, heading, width, np.arctan(crossfall), grade, curvature)

    def sector_at(self, stations):
        return np.searchsorted(self.sectors, np.mod(stations, self.length), side="right")


def count_intersections(*loops):
    """Count overlapping nonadjacent segments in the closed, sampled plan contours."""
    count = len(loops[0])
    starts = np.vstack(loops)
    ends = np.vstack([np.roll(vertices, -1, axis=0) for vertices in loops])
    max_segment = float(np.max(np.linalg.norm(ends - starts, axis=1)))
    i, j = cKDTree(starts).query_pairs(2 * max_segment + 1e-6, output_type="ndarray").T
    separation = np.abs(i - j)
    keep = (i // count != j // count) | ((separation > 1) & (separation < count - 1))
    i, j = i[keep], j[keep]
    a, b, c, d = starts[i], ends[i], starts[j], ends[j]
    tolerance = 1e-8
    min_corner = np.maximum(np.minimum(a, b), np.minimum(c, d))
    max_corner = np.minimum(np.maximum(a, b), np.maximum(c, d))
    bounded = np.all(min_corner <= max_corner + tolerance, axis=1)
    ab_crosses_cd = cross(d - c, a - c) * cross(d - c, b - c) <= tolerance
    cd_crosses_ab = cross(b - a, c - a) * cross(b - a, d - a) <= tolerance
    return int(np.count_nonzero(bounded & ab_crosses_cd & cd_crosses_ab))


def bend_report(blueprint):
    bends = []
    for name, anchor in blueprint.config["bendReferencePx"].items():
        station = blueprint.arc_distance[blueprint.tree_px.query(anchor)[1]]
        a, b, c = blueprint.plan_at(station + np.array([-BEND_RADIUS_WINDOW_M, 0, BEND_RADIUS_WINDOW_M]))[0]
        cross_product = cross(b - a, c - a)
        radius = np.linalg.norm(b - a) * np.linalg.norm(c - b) * np.linalg.norm(c - a) / (2 * abs(cross_product))
        bends.append({"name": name, "stationM": round(float(station), 1),
                      "radiusM": round(float(radius), 1), "direction": "right" if cross_product > 0 else "left"})
    return sorted(bends, key=lambda bend: bend["stationM"])


def inspect_geometry(blueprint):
    length = blueprint.length
    stations = sampled_distance(length, CHECK_STEP_M)
    frames = blueprint.frames(stations)
    centre, left, right = (p[:, [0, 2]] for p in (frames.centre, frames.left, frames.right))
    crossings = count_intersections(centre, left, right)
    inner_factor = float(np.min(1.0 - abs(frames.curvature) * frames.width / 2.0))
    closure = max(float(np.linalg.norm(blueprint.curve(blueprint.parameter[-1], d, extrapolate=False)
                                       - blueprint.curve(0.0, d))) for d in range(3))
    pairs = cKDTree(centre).query_pairs(NONLOCAL_STATION_GAP_M + 2 * CHECK_STEP_M, output_type="ndarray")
    distance_along = abs(stations[pairs[:, 0]] - stations[pairs[:, 1]])
    i, j = pairs[np.minimum(distance_along, length - distance_along) >= NONLOCAL_STATION_GAP_M].T
    separation = np.linalg.norm(centre[i] - centre[j], axis=1)
    clearance = float(np.min(separation - (frames.width[i] + frames.width[j]) / 2.0))
    widths = (float(frames.width.min()), float(frames.width.max()))
    start, end = blueprint.straight
    straight_segment = (stations >= start) | (stations <= end)
    straight_axis = centre[0] - centre[np.searchsorted(stations, start)]
    straight_error = float(np.max(abs(cross(centre[straight_segment] - centre[0], straight_axis)) / np.linalg.norm(straight_axis)))
    if crossings or inner_factor <= 0.0 or closure > 1e-8 or clearance <= 0 or straight_error > 0.1:
        raise ValueError(f"Invalid plan: {crossings} crossings, inner offset factor {inner_factor:.3f}, "
                         f"closure error {closure:.3g}, clearance {clearance:.3f} m, straight error {straight_error:.3f} m")
    if not np.allclose(frames.width[straight_segment], blueprint.config["mainStraightWidthM"], atol=1e-6):
        raise ValueError("Main straight does not have its nominal width")
    area = float(np.sum(cross(centre, np.roll(centre, -1, axis=0))) / 2)
    tightest_i = int(np.argmax(abs(frames.curvature)))
    bend_radii = bend_report(blueprint)
    nominal_widths = np.asarray(blueprint.config["widthKnotsM"], dtype=float)[:, 1]
    return {
        "direction": "counterclockwise" if area < 0 else "clockwise",
        "startHeadingDeg": round(float(np.rad2deg(frames.heading[0])), 2),
        "planLengthM": length,
        "profileLengthM": round(float(chord_distances(np.vstack([frames.centre, frames.centre[0]]))[-1]), 2),
        "mainStraightLengthM": round(float(length - start + end), 2),
        "mainStraightStationsM": [round(float(start), 2), round(float(end), 2)],
        "mainStraightDeviationM": round(straight_error, 4),
        "extentM": np.ptp(centre, axis=0).round(1).tolist(),
        "referenceOriginPx": blueprint.origin_px.round(5).tolist(),
        "metresPerReferencePixel": round(blueprint.scale, 6),
        "roadWidthM": [round(width, 2) for width in widths],
        "mainStraightWidthM": blueprint.config["mainStraightWidthM"],
        "nominalWidthOutsideStraightM": [float(nominal_widths.min()), float(nominal_widths.max())],
        "elevationRangeM": [0.0, float(blueprint.config["targetReliefM"])],
        "startElevationM": round(float(frames.centre[0, 1]), 2),
        "maximumClimbPercent": round(float(100 * frames.grade.max()), 2),
        "maximumDescentPercent": round(float(-100 * frames.grade.min()), 2),
        "maximumCrossfallPercent": round(float(100 * np.max(abs(np.tan(frames.bank)))), 2),
        "sectorStartsM": blueprint.sectors.tolist(),
        "sampleCount": len(sampled_distance(length, SAMPLES_STEP_M)),
        "validation": {"checkStepM": CHECK_STEP_M, "contourIntersections": crossings,
                       "planClosureError": closure, "minimumInnerOffsetFactor": round(inner_factor, 3),
                       "minimumLocalRadiusM": round(float(1.0 / abs(frames.curvature[tightest_i])), 2),
                       "minimumRadiusStationM": float(stations[tightest_i]),
                       "nonlocalStationGapM": NONLOCAL_STATION_GAP_M,
                       "minimumNonlocalCentreGapM": round(float(separation.min()), 2),
                       "minimumNonlocalPavementGapBoundM": round(clearance, 2)},
        "bendRadiusWindowM": BEND_RADIUS_WINDOW_M,
        "bends": bend_radii,
    }


def sample_geometry(blueprint):
    stations = sampled_distance(blueprint.length, SAMPLES_STEP_M)
    frames = blueprint.frames(stations)
    return {"status": blueprint.config["reference"]["status"], "planLengthM": blueprint.length,
            "sampleSpacingM": float(stations[1]), "samples": [
                {"stationM": round(float(s), 5), "positionM": position.round(5).tolist(),
                 "tangent": forward.round(7).tolist(), "yawRad": round(float(heading), 7),
                 "widthM": round(float(width), 5), "bankRad": round(float(bank), 7),
                 "leftEdgeM": left.round(5).tolist(), "rightEdgeM": right.round(5).tolist(), "sector": int(sector)}
                for s, position, forward, heading, width, bank, left, right, sector in
                zip(stations, frames.centre, frames.forward, frames.heading, frames.width, frames.bank,
                    frames.left, frames.right, blueprint.sector_at(stations))]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", type=Path, default=DEFAULT_LAYOUT, help="Editable layout JSON")
    parser.add_argument("--preview", type=Path, help="Optional path for a top-down SVG and elevation profile")
    parser.add_argument("--samples", type=Path, help="Optional path for metric blueprint sample JSON")
    args = parser.parse_args()
    blueprint = Blueprint(json.loads(args.layout.read_text(encoding="utf-8")))
    report = inspect_geometry(blueprint)
    if args.preview:
        from render_preview import render_svg

        args.preview.write_text(render_svg(blueprint, report), encoding="utf-8")
    if args.samples:
        args.samples.write_text(json.dumps(sample_geometry(blueprint), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
