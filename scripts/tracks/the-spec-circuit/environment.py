"""Terrain and venue assembly for the fictional Portuguese circuit."""

from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay, cKDTree

from build_blueprint import sampled_distance, side_right, smoothstep
from campus_grading import PitCampusGrade
from road import road_point


def xyz(points, elevation):
    return np.stack([points[..., 0], elevation, points[..., 1]], axis=-1)


@dataclass(frozen=True)
class Pond:
    centre: np.ndarray
    size: np.ndarray
    water_y: float
    phase: float

    def radial(self, points):
        unit = (points - self.centre) / self.size
        angle = np.arctan2(unit[..., 1], unit[..., 0])
        outline = 1.0 + 0.12 * np.sin(3 * angle + self.phase) + 0.055 * np.cos(5 * angle)
        return np.linalg.norm(unit, axis=-1) / outline

    def ring(self, radius, density=48):
        angle = np.linspace(0, 2 * np.pi, density, endpoint=False)
        outline = 1.0 + 0.12 * np.sin(3 * angle + self.phase) + 0.055 * np.cos(5 * angle)
        return self.centre + np.column_stack([np.cos(angle), np.sin(angle)]) * (radius * outline)[:, None] * self.size


class Ground:
    """Track-relative grading near the verges and independent hills beyond them."""

    def __init__(self, blueprint, edges):
        self.blueprint = blueprint
        self.edges = edges
        self.stations = sampled_distance(blueprint.length, 3.2)
        self.plan, self.tangent, _ = blueprint.plan_at(self.stations)
        self.tree = cKDTree(self.plan)
        self.bounds = np.array([self.plan.min(axis=0), self.plan.max(axis=0)])
        self.campus = PitCampusGrade(edges.pit)
        self.ponds = self.choose_ponds()

    def near(self, points):
        distance, index = self.tree.query(points)
        displacement = points - self.plan[index]
        tangent = self.tangent[index]
        s = self.stations[index] + np.clip(np.sum(displacement * tangent, axis=-1), -3.2, 3.2)
        lateral = np.sum(displacement * side_right(tangent), axis=-1)
        return distance, s, lateral

    def verge_margin(self, points):
        distance, s, lateral = self.near(points)
        edge = np.where(lateral < 0, self.edges.at(-1, s).outer_offset_m, self.edges.at(1, s).outer_offset_m)
        return distance - edge

    def grade(self, points):
        distance, s, lateral = self.near(points)
        x, z = np.moveaxis(points, -1, 0)
        edge = np.where(lateral < 0, self.edges.at(-1, s).outer_offset_m, self.edges.at(1, s).outer_offset_m)
        road_y = road_point(self.blueprint, s, np.clip(lateral, -edge, edge))[..., 1]
        bank_limit = distance - edge
        transition = smoothstep(bank_limit / 85.0)
        hills = (41 + 17 * np.sin(x / 218 + z / 305) + 14 * np.cos(z / 204 - x / 348)
                 + 6.5 * np.sin(z / 78) * np.sin(x / 143) + 5 * np.cos((x + z) / 171))
        local = 1.5 * np.sin(x / 43 + z / 56) + 1.0 * np.cos(x / 36 - z / 45)
        base = road_y + (hills + local - road_y) * transition
        # The race and pit surfaces sit just above the terrain at their joins. Recess the
        # underlying centre band further to keep chords in the ground mesh out of the asphalt.
        interior = smoothstep((edge - distance) / np.maximum(edge - 3.0, 4.0))
        return self.campus.apply(points, base - 0.05 - 0.7 * interior)

    def choose_ponds(self):
        # Start within the wooded east infield and only commit a pond if its bank clears the track.
        bounds = self.bounds
        span = bounds[1] - bounds[0]
        candidates = np.stack(np.meshgrid(np.linspace(0.64, 0.88, 24), np.linspace(0.43, 0.79, 25)), -1)
        candidates = bounds[0] + candidates.reshape(-1, 2) * span
        available = self.tree.query(candidates)[0] > 92.0
        ponds = []
        for fraction, radius, phase in [([0.73, 0.59], [44, 29], 1.6), ([0.77, 0.48], [54, 32], 3.1)]:
            target = bounds[0] + np.asarray(fraction) * span
            for index in np.argsort(np.linalg.norm(candidates - target, axis=1)):
                if not available[index]:
                    continue
                centre = candidates[index]
                proposed = Pond(centre, np.asarray(radius), float(self.grade(centre)) - 1.8, phase)
                if self.verge_margin(proposed.ring(1.6)).min() < 18.0:
                    continue
                ponds.append(proposed)
                available &= np.linalg.norm(candidates - centre, axis=1) > 132.0
                break
        return ponds

    def shape(self, points):
        y = self.grade(points)
        for pond in self.ponds:
            radial = pond.radial(points)
            basin = pond.water_y + np.clip((radial - 1) * 5.5, -4.5, 3.0)
            shore = smoothstep((1.55 - radial) / 0.45)
            y = y + (basin - y) * shore
        return y

    def __call__(self, points):
        points = np.asarray(points, dtype=float)
        return self.height(points.reshape(-1, 2)).reshape(points.shape[:-1])


def meadow_colors(points, ponds):
    x, z = points.T
    dry = np.clip(0.42 + 0.26 * np.sin(x / 89 + z / 53) + 0.24 * np.cos(x / 59 - z / 116), 0, 1)
    greens = np.array([0.105, 0.157, 0.043]) + dry[:, None] * np.array([0.107, 0.046, 0.020])
    for pond in ponds:
        radial = pond.radial(points)
        damp = smoothstep((1.17 - radial) / 0.22)
        greens += (np.array([0.060, 0.077, 0.032]) - greens) * damp[:, None]
    return greens


def limit_terrain_grade(points, heights, faces):
    """Blend steep banks between adjacent track legs by propagating lower grades."""
    edges = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    a, b = edges.T
    rise = 0.95 * np.linalg.norm(points[a] - points[b], axis=1)

    # A virtual source starts each vertex at its authored height. Shortest paths
    # propagate lower grades into nearby higher ground at the allowed slope.
    point_count = len(points)
    datum = float(heights.min()) - 1.0
    rows = np.r_[a, b, np.full(point_count, point_count)]
    columns = np.r_[b, a, np.arange(point_count)]
    graph = coo_matrix((np.r_[rise, rise, heights - datum], (rows, columns)),
                       shape=(point_count + 1, point_count + 1)).tocsr()
    return dijkstra(graph, indices=point_count)[:point_count] + datum


def recess_under_pavement(triangles, heights, pavement):
    """Grade whole terrain faces to clear the banked pavement they underlie."""
    plan = pavement[:, [0, 2]]
    faces = triangles.find_simplex(plan)
    vertices = triangles.simplices[faces]
    transforms = triangles.transform[faces]
    weights = np.einsum("nij,nj->ni", transforms[:, :2], plan - transforms[:, 2])
    weights = np.column_stack([weights, 1.0 - weights.sum(axis=1)])
    face_height = np.sum(heights[vertices] * weights, axis=1)
    lowering = np.maximum(0.0, face_height - pavement[:, 1] + 0.1)
    np.minimum.at(heights, vertices, heights[vertices] - lowering[:, None])


def terrain(scene, blueprint, edges):
    ground = Ground(blueprint, edges)
    rng = np.random.default_rng(2075)
    bounds = np.around(ground.bounds + np.array([[-285.0, -275.0], [285.0, 290.0]]), 3)
    grid = np.stack(np.meshgrid(np.arange(bounds[0, 0], bounds[1, 0], 24.0),
                                np.arange(bounds[0, 1], bounds[1, 1], 24.0)), -1).reshape(-1, 2)
    grid = np.clip(grid + rng.uniform(-3.5, 3.5, grid.shape), bounds[0] + 2.0, bounds[1] - 2.0)
    corners = np.array([bounds[0], [bounds[1, 0], bounds[0, 1]], bounds[1], [bounds[0, 0], bounds[1, 1]]])
    border = np.concatenate([np.linspace(a, b, int(np.ceil(np.linalg.norm(b - a) / 44.0)), endpoint=False)
                             for a, b in zip(corners, np.roll(corners, -1, axis=0))])
    border = np.around(border, 3)
    points = [grid, border, ground.campus.support_points()]
    seam_points = []
    seam_heights = []
    pavement_points = []
    pavement_heights = []
    pavement_profiles = []
    for side in (-1, 1):
        s = ground.stations[::2]
        paved_edge = blueprint.frames(s).width / 2 + edges.at(side, s).runoff_m
        # Continue the low grade into the shoulder so triangles between support
        # stations cannot roll the terrain over the tarmac edge on tight curves.
        shoulder = road_point(blueprint, s, side * (paved_edge + 0.35))
        shoulder_plan = shoulder[:, [0, 2]]
        pavement_points.append(shoulder_plan)
        pavement_heights.append(shoulder[:, 1] - 0.16)
        points.append(shoulder_plan)
        s = sampled_distance(blueprint.length, 1.6)
        half = blueprint.frames(s).width / 2
        runoff = edges.at(side, s).runoff_m
        offsets = half[:, None] + runoff[:, None] * np.array([0.0, 0.5, 0.8, 1.0])
        pavement_profiles.append(road_point(blueprint, s[:, None], side * offsets).reshape(-1, 3))
        for delta, step in [(-0.65, 2), (0.0, 1), (2.7, 3), (15.0, 6)]:
            s = ground.stations[::step]
            lateral = side * (edges.at(side, s).outer_offset_m + delta)
            band = road_point(blueprint, s, lateral)
            points.append(band[:, [0, 2]])
            if delta <= 0:
                _, nearest, _ = ground.near(band[:, [0, 2]])
                apart = np.abs((s - nearest + blueprint.length / 2) % blueprint.length - blueprint.length / 2)
                # Each seam keys off its own station; where the band grazes another
                # ribbon keep the underlying terrain no higher than that ribbon.
                keep = apart < 55.0
                seam_points.append(band[keep][:, [0, 2]])
                seam_heights.append(band[keep, 1] - 0.045)
    points.append(ground.plan[::4])
    for pond in ground.ponds:
        for radius in (0.1, 0.66, 0.95, 1.1, 1.35, 1.6):
            points.append(pond.ring(radius, density=36))
    points = np.unique(np.around(np.vstack(points), 3), axis=0)
    heights = ground.shape(points)
    point_tree = cKDTree(points)
    exact = np.around(np.vstack(seam_points), 3)
    indices = point_tree.query(exact)[1]
    heights[indices] = np.inf
    np.minimum.at(heights, indices, np.concatenate(seam_heights))
    paved = np.around(np.vstack(pavement_points), 3)
    pavement_indices = point_tree.query(paved)[1]
    np.minimum.at(heights, pavement_indices, np.concatenate(pavement_heights))
    triangles = Delaunay(points)
    recess_under_pavement(triangles, heights, np.vstack(pavement_profiles))
    heights = limit_terrain_grade(points, heights, triangles.simplices)
    ground.height = LinearNDInterpolator(triangles, heights, fill_value=18.0)

    fine = rng.normal(0.0, 1.0, (192, 192))
    grain = gaussian_filter(fine, 1.9, mode="wrap") * 43 + fine * 5
    value = np.clip(np.round(227 + grain), 0, 255).astype(np.uint8)
    texture = scene.texture("Spec meadow grain", Image.fromarray(value).convert("RGB"), quality=75)
    material = scene.material("Spec meadow grass", "#ffffff", texture=texture)
    scene.mesh("Terrain_SpecCountryside", material, xyz(points, heights), triangles.simplices[:, ::-1],
               points / 5.2, color=meadow_colors(points, ground.ponds), castShadow=False, keepShape=True, surface="grass")

    # The regional hills are outside the drivable venue. Their geometry meets the
    # same boundary but never expands the physics engine's 4 m cell grid.
    centre = bounds.mean(axis=0)
    outward = border - centre
    outward /= np.linalg.norm(outward, axis=1)[:, None]
    rings = np.stack([border, *(centre + outward * radius for radius in (1560, 2190, 3150, 4610, 5600))], axis=1)
    far_points = rings.reshape(-1, 2)
    far_y = ground.grade(far_points).reshape(rings.shape[:-1])
    far_y[:, 0] = ground(border)
    rows, columns = rings.shape[:2]
    first = np.arange(rows)[:, None] * columns + np.arange(columns - 1)[None, :]
    next_row = (first + columns) % (rows * columns)
    faces = np.stack([first, next_row, first + 1, first + 1, next_row, next_row + 1], axis=-1).reshape(-1, 3)
    scene.mesh("Spec distant hills", material, xyz(rings, far_y), faces, far_points / 5.2,
               color=meadow_colors(far_points, ()), castShadow=False)
    return ground


def scenery(scene, blueprint, edges, ground, track_data):
    from venue_scenery import build_scenery

    build_scenery(scene, blueprint, edges, ground, track_data)
