"""Race surface, pit lane, runoff and collision geometry for The Spec Circuit."""

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree

from build_blueprint import sampled_distance, side_right, smoothstep

ASPHALT = "Spec asphalt"
PIT_ASPHALT = "Spec pit asphalt"
RUNOFF = "Spec runoff asphalt"
GRAVEL = "Spec gravel"
VERGE = "Spec verge"
WHITE = "Spec line paint"
DARK_PAINT = "Spec black paint"
KERB = "Spec red and white kerb"
WALL = "Spec wall concrete"
RAIL = "Spec guardrail steel"
FENCE = "Spec fence wire"
TYRE = "Spec rubber barrier"
BOARD = "Spec braking board"

ROAD_STEP_M = 2.5
PIT_STEP_M = 2.0
PIT_BOX_COUNT = 28


def road_point(blueprint, station, lateral=0.0, lift=0.0):
    """Position at a signed lateral offset in the same cross-section used by physics."""
    station, lateral, lift = np.broadcast_arrays(station, lateral, lift)
    xz, tangent, _ = blueprint.plan_at(station)
    xz += side_right(tangent) * lateral[..., None]
    height = (blueprint.height_spline(station) - blueprint.height_min) * blueprint.height_scale
    height = height - blueprint.bank_spline(station) * lateral + lift
    return np.stack([xz[..., 0], height, xz[..., 1]], axis=-1)


def planar_distance(points):
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(points[:, [0, 2]], axis=0), axis=1))]


class PitLayout:
    """An open branch with continuous entry, segregated fast lane, apron and merge."""

    side = 1
    lane_offset_m = 17.0
    divider_offset_m = 10.9
    lane_half_m = 4.0
    apron_width_m = 7.2

    def __init__(self, blueprint):
        self.blueprint = blueprint
        start, end = blueprint.straight
        self.entry_s = start - blueprint.length + 21.0
        self.exit_s = end - 50.0
        length = self.exit_s - self.entry_s
        if length < 500.0:
            raise ValueError("Pit lane requires at least 500 m along the pit straight")
        self.entry_taper = min(130.0, length * 0.24)
        self.exit_taper = min(148.0, length * 0.25)
        self.wall_start_s = self.entry_s + self.entry_taper + 12.0
        self.wall_end_s = self.exit_s - self.exit_taper - 12.0
        self.limit_start_s = self.wall_start_s + 5.0
        self.limit_end_s = self.wall_end_s - 5.0
        keys = np.array([self.wall_start_s, self.wall_end_s, self.limit_start_s, self.limit_end_s])
        grid = np.linspace(self.entry_s, self.exit_s, int(np.ceil(length / PIT_STEP_M)) + 1)
        self.station_m = np.unique(np.r_[grid, keys])
        offset, inner, outer = self.offsets(self.station_m)
        self.centre = road_point(blueprint, self.station_m, offset)
        self.inside = road_point(blueprint, self.station_m, inner)
        self.outside = road_point(blueprint, self.station_m, outer)
        self.distance = planar_distance(self.centre)
        self.box_stations = np.linspace(self.limit_start_s + 27.0, self.limit_end_s - 27.0, PIT_BOX_COUNT)
        boxes = road_point(blueprint, self.box_stations, self.lane_offset_m + 7.45)
        yaw = blueprint.frames(self.box_stations).heading
        self.box_positions = np.column_stack([boxes, yaw])

    def offsets(self, station):
        station = np.asarray(station)
        separation = smoothstep((station - self.entry_s) / self.entry_taper)
        separation *= smoothstep((self.exit_s - station) / self.exit_taper)
        hw = self.blueprint.frames(station).width / 2.0
        # Begin and end on the racing surface; the branch grows continuously from its edge.
        centre = hw - 2.45 + (self.lane_offset_m - hw + 2.45) * separation
        inner = np.maximum(hw, centre - self.lane_half_m)
        apron = smoothstep((station - self.wall_start_s + 16.0) / 16.0)
        apron *= smoothstep((self.wall_end_s + 16.0 - station) / 16.0)
        outside = np.maximum(inner, centre + self.lane_half_m + self.apron_width_m * apron)
        nose = smoothstep((station - self.entry_s) / 16.0) * smoothstep((self.exit_s - station) / 16.0)
        outside = inner + (outside - inner) * nose
        return centre, inner, outside

    def limits(self, lap_stations):
        unwrapped = (lap_stations + self.blueprint.length / 2.0) % self.blueprint.length - self.blueprint.length / 2.0
        _, inner, outside = self.offsets(unwrapped)
        has_lane = (unwrapped >= self.entry_s) & (unwrapped <= self.exit_s) & (outside > inner + 0.03)
        has_divider = (unwrapped >= self.wall_start_s) & (unwrapped <= self.wall_end_s)
        return has_lane, has_divider, inner, outside

    def data(self):
        offset, _, _ = self.offsets(self.station_m)
        past = offset - self.blueprint.frames(self.station_m).width / 2.0
        detached = np.where(past >= 2.0)[0]
        lo, hi = int(detached[0]), int(detached[-1])
        leave = np.interp(2.0, past[lo - 1:lo + 1], self.distance[lo - 1:lo + 1])
        rejoin = np.interp(2.0, past[hi:hi + 2][::-1], self.distance[hi:hi + 2][::-1])
        limit = np.interp([self.limit_start_s, self.limit_end_s], self.station_m, self.distance)
        return {"v": 2, "entryS": round(self.entry_s % self.blueprint.length, 3), "exitS": round(self.exit_s, 3),
                "widthM": self.lane_half_m * 2.0, "centerline": self.centre.round(4).tolist(),
                "leaveM": round(float(leave), 3), "rejoinM": round(float(rejoin), 3),
                "limitStartM": round(float(limit[0]), 3), "limitEndM": round(float(limit[1]), 3),
                "limitKmh": 60, "boxes": self.box_positions.round(5).tolist()}


@dataclass
class SideEdges:
    kerb_width_m: np.ndarray
    runoff_m: np.ndarray
    gravel_m: np.ndarray
    wall_offset_m: np.ndarray
    outer_offset_m: np.ndarray
    wall_present: np.ndarray


class RoadEdges:
    def __init__(self, blueprint):
        self.length = blueprint.length
        self.pit = PitLayout(blueprint)
        grid = sampled_distance(self.length, ROAD_STEP_M)
        tight = abs(blueprint.plan_at(grid)[2]) > 0.035
        curve_rows = grid[tight] + 0.5 * grid[1]
        # Shared pit/road cross-sections keep the lip exactly aligned through both mouths.
        self.stations_m = np.unique(np.r_[grid, curve_rows, np.mod(self.pit.station_m, self.length), self.length])
        self.half_width_m = blueprint.frames(self.stations_m).width / 2.0
        self._side = {side: self._generate(blueprint, grid, side) for side in (-1, 1)}

    def _generate(self, blueprint, grid, side):
        stations = self.stations_m
        frames = blueprint.frames(grid)
        half = frames.width / 2.0
        turn = side * frames.curvature
        sigma = 9.0 / grid[1]
        inside = gaussian_filter1d(smoothstep((turn - 0.0016) / 0.0085), sigma, mode="wrap")
        outside = gaussian_filter1d(smoothstep((-turn - 0.0006) / 0.0078), sigma, mode="wrap")
        # Limit inside shoulders by curvature and any other nearby leg of the circuit.
        cap_local = np.minimum(65.0, 0.87 / np.maximum(turn, 0.0001))
        plan = frames.centre[:, [0, 2]]
        tangent = frames.forward[:, [0, 2]]
        normal = side * side_right(tangent / np.linalg.norm(tangent, axis=1)[:, None])
        i, j = cKDTree(plan).query_pairs(70.0, output_type="ndarray").T
        apart = (j - i) * grid[1]
        other_leg = np.minimum(apart, self.length - apart) > 28.0
        source, other = np.r_[i[other_leg], j[other_leg]], np.r_[j[other_leg], i[other_leg]]
        differences = plan[other] - plan[source]
        toward = np.sum(differences * normal[source], axis=1)
        marked = toward > 0.35
        bisectors = np.sum(differences[marked] ** 2, axis=1) / (2.0 * toward[marked])
        cap_neighbours = np.full(len(grid), 65.0)
        np.minimum.at(cap_neighbours, source[marked], bisectors - 1.0)
        cap = np.maximum(half + 0.75, np.minimum(cap_local, cap_neighbours))

        reach = np.minimum(cap - half, 6.0 + 21.0 * outside + 1.5 * inside)
        runoff = np.minimum(1.8 + 13.0 * outside + 0.4 * inside, np.maximum(0.25, reach - 0.38))
        gravel = np.minimum(10.0 * smoothstep((outside - 0.28) / 0.66), np.maximum(0, reach - runoff - 0.55))
        kerb = 1.24 * smoothstep((inside - 0.18) / 0.58)
        kerb = np.minimum(kerb, runoff * 0.90)

        def resample(values):
            return np.interp(stations, grid, values, period=self.length)

        runoff, gravel, kerb, reach = (resample(values) for values in (runoff, gravel, kerb, reach))
        road_end = self.half_width_m
        verge_end = road_end + reach
        wall = np.minimum(verge_end - 0.22, road_end + runoff + gravel + 1.1)
        wall_active = np.ones(len(stations), bool)
        if side == self.pit.side:
            has_lane, has_divider, pit_inner, pit_outer = self.pit.limits(stations)
            available = np.maximum(0.0, pit_inner - road_end)
            runoff = np.where(has_lane, np.minimum(runoff, available), runoff)
            gravel = np.where(has_lane, 0.0, gravel)
            kerb = np.where(has_lane, 0.0, kerb)
            wall_active &= ~has_lane
            wall = np.where(has_divider, self.pit.divider_offset_m, np.where(has_lane, 65.0, wall))
            verge_end = np.where(has_lane, np.maximum(verge_end, pit_outer + 2.5), verge_end)
        return SideEdges(kerb, runoff, gravel, wall, verge_end, wall_active)

    def at(self, side, stations):
        edge = self._side[side]
        stations = np.mod(stations, self.length)

        def linear(values):
            return np.interp(stations, self.stations_m, values)

        return SideEdges(linear(edge.kerb_width_m), linear(edge.runoff_m), linear(edge.gravel_m),
                         linear(edge.wall_offset_m), linear(edge.outer_offset_m), linear(edge.wall_present) > 0.999)


def road_materials(scene):
    rng = np.random.default_rng(373)

    def grain(name, rgb, strength):
        noise = rng.normal(size=(192, 192))
        fine = noise * (strength * 0.46)
        medium = gaussian_filter(noise, 1.35, mode="wrap") * strength
        rough = np.asarray(rgb) + (fine + medium)[..., None]
        image = Image.fromarray(np.clip(rough, 0, 255).astype(np.uint8))
        return scene.texture(name, image, quality=83)

    asphalt = grain("Spec asphalt fine aggregate", (83, 85, 85), 11.5)
    apron = grain("Spec apron fine aggregate", (106, 104, 100), 9.0)
    gravel = grain("Spec gravel aggregate", (168, 141, 107), 23.0)
    scene.material(ASPHALT, "#ffffff", rough=0.91, texture=asphalt)
    scene.material(PIT_ASPHALT, "#c6c7c7", rough=0.93, texture=apron)
    scene.material(RUNOFF, "#ffffff", rough=0.94, texture=apron)
    scene.material(GRAVEL, "#ffffff", texture=gravel)
    scene.material(VERGE, "#687346", rough=1.0)
    scene.material(WHITE, "#e9e9df", rough=0.84)
    scene.material(DARK_PAINT, "#1d2526", rough=0.91)
    scene.material(WALL, "#bbb8af", rough=0.94)
    scene.material(RAIL, "#a2aaab", rough=0.76, metal=0.25)
    scene.material(TYRE, "#252323", rough=1.0)

    # The track UV advances by one period every 4.8 m, keeping alternating blocks equal through curves.
    kerb = Image.new("RGB", (96, 12), "#bc2e24")
    ImageDraw.Draw(kerb).rectangle([48, 0, 95, 11], fill="#eee9d9")
    scene.material(KERB, "#ffffff", texture=scene.texture("Spec kerb blocks", kerb, png=True))

    wire = Image.new("RGBA", (32, 32), (144, 150, 148, 0))
    draw = ImageDraw.Draw(wire)
    for offset in (-32, 0, 32):
        draw.line((offset, 0, offset + 32, 32), fill=(144, 150, 148, 255), width=2)
        draw.line((offset, 32, offset + 32, 0), fill=(144, 150, 148, 255), width=2)
    scene.material(FENCE, "#ffffff", rough=0.82, texture=scene.texture("Spec mesh fence", wire, png=True), alpha=True)


def strip(scene, blueprint, stations, name, material, offsets, lift=0.0, mask=None, uv_scale=4.5, **extras):
    lateral = np.column_stack([np.broadcast_to(offset, stations.shape) for offset in offsets])
    points = road_point(blueprint, stations[:, None], lateral, lift)
    uv = np.stack(np.broadcast_arrays(stations[:, None] / uv_scale, lateral / uv_scale), axis=-1)
    emit_strip(scene, name, material, points, uv, mask=mask, **extras)


def emit_strip(scene, name, material, points, uv=None, mask=None, **extras):
    if mask is None:
        scene.strip(name, material, points, uv, **extras)
        return
    # Emit only the rows that a continuous run of faces actually references.
    cuts = np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)
    for low, high in cuts:
        active = slice(low, high + 1)
        scene.strip(name, material, points[active], None if uv is None else uv[active], **extras)


def covered(inner, outer):
    return np.maximum((outer - inner)[:-1], (outer - inner)[1:]) > 0.015


def wall_strips(scene, blueprint, stations, lateral, mask, collider, visible, material, height):
    points = road_point(blueprint, stations, lateral)
    vertical = np.array([0.0, height, 0.0])
    polyline = np.stack([points - [0, 0.28, 0], points + vertical], axis=1)
    emit_strip(scene, collider, WALL, polyline, mask=mask, up=False, collider="wall", hidden=True)
    if material == RAIL:
        profile = np.stack([points + [0, 0.25, 0], points + [0, 0.35, 0], points + vertical], axis=1)
    else:
        back = road_point(blueprint, stations, lateral + 0.42 * np.sign(lateral))
        profile = np.stack([points, points + vertical, back + vertical, back], axis=1)
    emit_strip(scene, visible, material, profile, mask=mask, up=False, castShadow=False)


def draw_fences(scene, blueprint, edges, side, label):
    stations = edges.stations_m
    edge = edges.at(side, stations)
    valid = edge.wall_present[:-1] & edge.wall_present[1:]
    offset = edge.wall_offset_m * side + side * 0.48
    posts = np.arange(0.0, blueprint.length, 9.0)
    post_edge = edges.at(side, posts)
    # Raised catch top leans toward the racing surface.
    points = np.stack([road_point(blueprint, stations, offset, 0.22),
                       road_point(blueprint, stations, offset, 2.43),
                       road_point(blueprint, stations, offset - side * 0.54, 3.06)], axis=1)
    uv = np.stack(np.broadcast_arrays(stations[:, None] / 0.92, np.array([[0.0, 2.4, 3.15]])), axis=-1)
    cuts = np.linspace(0, blueprint.length, 13)
    for group, (start, end) in enumerate(zip(cuts[:-1], cuts[1:])):
        sector_mask = valid & (stations[:-1] >= start) & (stations[:-1] < end)
        emit_strip(scene, f"Spec catch fence {label} {group}", FENCE, points, uv, sector_mask, up=False, castShadow=False)
        present = (posts >= start) & (posts < end) & post_edge.wall_present
        feet = road_point(blueprint, posts[present], side * (post_edge.wall_offset_m[present] + 0.48))
        for foot in feet:
            scene.beam(f"Spec catch fence posts {label} {group}", RAIL, foot, foot + [0, 2.50, 0], 0.09,
                       castShadow=False)


def draw_tyre_stacks(scene, blueprint, edges):
    def raised_cylinder(foot):
        angle = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        footprint = np.stack([np.cos(angle), np.zeros(8), np.sin(angle)], axis=1)
        profile = [(0.29, 0.0), (0.32, 0.12), (0.285, 0.24), (0.32, 0.35),
                   (0.285, 0.47), (0.31, 0.59), (0.19, 0.59), (0.19, 0.49)]
        rings = np.stack([foot + footprint * radius + [0, h, 0] for radius, h in profile])
        along = np.roll(rings, -1, axis=1)
        return np.stack([along[:-1], rings[:-1], rings[1:], along[1:]], axis=2).reshape(-1, 4, 3)

    for name in ("T1", "T4", "T5", "T7", "T10"):
        reference = blueprint.config["turnReferencePx"][name]
        apex = blueprint.arc_distance[blueprint.tree_px.query(reference)[1]]
        side = -1 if blueprint.plan_at(apex)[2] > 0 else 1
        stations = np.arange(apex - 12.0, apex + 17.0, 0.70)
        profile = edges.at(side, stations)
        active = profile.wall_present & (profile.runoff_m >= 3.2)
        positions = road_point(blueprint, stations[active], side * (profile.wall_offset_m[active] + 0.24))
        if len(positions):
            tiles = np.concatenate([raised_cylinder(foot) for foot in positions])
            scene.faces(f"Spec stacked tyres {name}", TYRE, tiles, castShadow=False)


def braking_boards(scene, blueprint, edges):
    labels = ("150", "100", "50", "60")
    cell_width, canvas_height = 96, 64
    bitmap = Image.new("RGB", (cell_width * len(labels), canvas_height), "#f1efe5")
    painter = ImageDraw.Draw(bitmap)
    font = ImageFont.load_default(size=34)
    for index, text in enumerate(labels):
        left = index * cell_width
        painter.rectangle([left + 5, 5, left + cell_width - 6, canvas_height - 6], outline="#252826", width=2)
        painter.text((left + cell_width / 2, canvas_height / 2), text, "#202522", font=font, anchor="mm")
    texture = scene.texture("Spec braking and pit boards", bitmap, png=True)
    scene.material(BOARD, "#ffffff", texture=texture)

    def place(station, offset, text):
        _, tangent, _ = blueprint.plan_at(station)
        tangent = np.array([tangent[0], 0, tangent[1]])
        right = np.array([-tangent[2], 0, tangent[0]])
        foot = road_point(blueprint, station, offset)
        mid = foot + [0, 1.38, 0]
        front = mid - tangent * 0.076
        points = np.stack([front - right * 0.66 + [0, 0.44, 0], front + right * 0.66 + [0, 0.44, 0],
                           front + right * 0.66 - [0, 0.44, 0], front - right * 0.66 - [0, 0.44, 0]])
        first = (labels.index(text) + 0.02) / len(labels)
        last = (labels.index(text) + 0.98) / len(labels)
        uv = [[first, 0.02], [last, 0.02], [last, 0.98], [first, 0.98]]
        scene.mesh("Spec distance sign faces", BOARD, points, [[0, 1, 2], [0, 2, 3]], uv, castShadow=False)
        scene.box("Spec distance sign backs", WALL, mid, tangent[[0, 2]], 0.14, 1.32, 0.88, castShadow=False)
        for shift in [-0.47, 0.47]:
            base = foot + right * shift
            scene.beam("Spec distance sign posts", RAIL, base, base + [0, 1.1, 0], 0.07, castShadow=False)

    for corner in ("T1", "T2", "T4", "T5", "T7", "T10"):
        reference = blueprint.config["turnReferencePx"][corner]
        apex = blueprint.arc_distance[blueprint.tree_px.query(reference)[1]]
        outer = -1 if blueprint.plan_at(apex)[2] > 0 else 1
        for metres in map(int, labels[:3]):
            station = apex - 34.0 - metres
            side = outer if edges.at(outer, station).wall_present else -outer
            edge = edges.at(side, station)
            half = float(blueprint.frames(station).width / 2.0)
            position = min(half + float(edge.runoff_m) + 1.0, float(edge.wall_offset_m) - 0.12)
            place(station, side * max(half + 0.85, position), str(metres))
    for station in (edges.pit.limit_start_s, edges.pit.limit_end_s):
        place(station, edges.pit.lane_offset_m + 4.6, "60")


def draw_pit(scene, blueprint, pit):
    stations = pit.station_m
    _, inner, outer = pit.offsets(stations)
    mid = (inner + outer) / 2.0
    strip(scene, blueprint, stations, "Track_Pitlane", PIT_ASPHALT, [inner, mid, outer],
          mask=covered(inner, outer), surface="pitlane", keepShape=True, castShadow=False)

    divider = (stations >= pit.wall_start_s) & (stations <= pit.wall_end_s)
    wall_strips(scene, blueprint, stations, np.full(len(stations), pit.divider_offset_m), divider[:-1] & divider[1:],
                "Track_Collider_Wall_Pit", "Spec main pit wall", WALL, 1.07)

    # Keep the mouths and the working apron open; the separated approaches retain an outer guardrail.
    detached = inner > blueprint.frames(stations).width / 2.0 + 0.45
    rail = detached & ~divider
    wall_strips(scene, blueprint, stations, outer + 0.85, rail[:-1] & rail[1:],
                "Track_Collider_Wall_PitOuter", "Spec pit approach guardrail", RAIL, 0.81)

    centre, _, _ = pit.offsets(stations)
    marker_room = (centre - inner > 3.55) & (outer - centre > 3.5)
    for offset in (-3.79, 2.6):
        marker = centre + offset
        strip(scene, blueprint, stations, "Spec pit lane lines", WHITE, [marker, marker + 0.12], lift=0.012,
              mask=marker_room[:-1] & marker_room[1:], decal=True, castShadow=False)

    for station in (pit.limit_start_s, pit.limit_end_s):
        stripe = np.array([station - 0.18, station + 0.18])
        strip(scene, blueprint, stripe, "Spec pit timing marks", WHITE,
              [pit.lane_offset_m - 3.88, pit.lane_offset_m + 3.88], lift=0.016, decal=True, castShadow=False)
    for station in pit.box_stations:
        paint_box(scene, blueprint, "Spec pit stall paint", station, pit.lane_offset_m + 7.45, 1.52, 2.65)


def paint_box(scene, blueprint, mesh_name, station, lateral, half_width, half_length):
    rows = np.array([station - half_length, station + half_length])
    for side in (-1, 1):
        edge = lateral + side * half_width
        strip(scene, blueprint, rows, mesh_name, WHITE, [edge - 0.065, edge + 0.065],
              lift=0.016, decal=True, castShadow=False)
    bar = np.array([rows[1] - 0.085, rows[1] + 0.045])
    strip(scene, blueprint, bar, mesh_name, WHITE, [lateral - half_width, lateral + half_width],
          lift=0.016, decal=True, castShadow=False)


def mark_grid(scene, blueprint, spawn_grid):
    for slot in spawn_grid:
        paint_box(scene, blueprint, "Spec starting grid paint", slot["s"], slot["lateral"], 1.34, 2.25)


def mark_start_finish(scene, blueprint):
    width = float(blueprint.frames(0).width)
    lateral = np.linspace(-width / 2 + 0.17, width / 2 - 0.17, 37)
    for index, (left, right) in enumerate(zip(lateral[:-1], lateral[1:])):
        for across, rows in enumerate((np.array([-0.44, 0.0]), np.array([0.0, 0.44]))):
            material = (WHITE, DARK_PAINT)[(index + across) % 2]
            strip(scene, blueprint, rows, "Spec timing line " + material, material, [left, right],
                  lift=0.015, decal=True, castShadow=False)


def road(scene, blueprint):
    """Build the circuit and return pit data and the shared widths used for track serialization."""
    road_materials(scene)
    edges = RoadEdges(blueprint)
    stations = edges.stations_m
    half = edges.half_width_m
    strip(scene, blueprint, stations, "Track_Asphalt_Road", ASPHALT, [-half, 0.0, half],
          surface="road", keepShape=True, castShadow=False)
    strip(scene, blueprint, stations, "Track_Collider_Road", ASPHALT, [-half, 0.0, half],
          lift=-0.006, collider="road", hidden=True)

    for side, label in ((-1, "Left"), (1, "Right")):
        edge = edges.at(side, stations)
        apron_outer = half + edge.runoff_m
        stones_outer = apron_outer + edge.gravel_m
        verge_outer = edge.outer_offset_m
        if side == edges.pit.side:
            has_pit, _, inner, outer = edges.pit.limits(stations)
            verge_outer = np.where(has_pit, inner, verge_outer)
            far_inner = np.where(has_pit, outer, edge.outer_offset_m)
            strip(scene, blueprint, stations, "Spec grass outside pit", VERGE, [far_inner, edge.outer_offset_m],
                  mask=covered(far_inner, edge.outer_offset_m), surface="grass", castShadow=False)

        strip(scene, blueprint, stations, "Track_Runoff_" + label, RUNOFF, [side * half, side * apron_outer],
              mask=covered(half, apron_outer), surface="runoff", keepShape=True, castShadow=False)
        strip(scene, blueprint, stations, "Ground_Gravel_" + label, GRAVEL, [side * apron_outer, side * stones_outer],
              mask=covered(apron_outer, stones_outer), surface="gravel", keepShape=True, castShadow=False)
        strip(scene, blueprint, stations, "Track_Grass_Verge_" + label, VERGE, [side * stones_outer, side * verge_outer],
              mask=covered(stones_outer, verge_outer), surface="grass", keepShape=True, castShadow=False)

        road_edge = side * half
        strip(scene, blueprint, stations, "Spec white edge " + label, WHITE,
              [road_edge - side * 0.16, road_edge - side * 0.018], lift=0.011, decal=True, castShadow=False)
        kerb = edge.kerb_width_m
        kerb_offsets = [road_edge + side * kerb * ratio for ratio in (-0.065, 0.03, 0.43, 0.78, 1.0)]
        kerb_height = kerb[:, None] * np.array([0.006, 0.018, 0.029, 0.022, 0.002])
        strip(scene, blueprint, stations, "Track_Kerb_" + label, KERB, kerb_offsets, lift=kerb_height,
              mask=covered(half, half + kerb), uv_scale=4.8, surface="kerb", keepShape=True, castShadow=False)

        barrier = side * edge.wall_offset_m
        closed = edge.wall_present[:-1] & edge.wall_present[1:]
        wall_strips(scene, blueprint, stations, barrier, closed,
                    "Track_Collider_Wall_" + label, "Spec guardrail " + label, RAIL, 0.84)
        draw_fences(scene, blueprint, edges, side, label)

    draw_pit(scene, blueprint, edges.pit)
    mark_start_finish(scene, blueprint)
    draw_tyre_stacks(scene, blueprint, edges)
    braking_boards(scene, blueprint, edges)
    return edges.pit.data(), edges
