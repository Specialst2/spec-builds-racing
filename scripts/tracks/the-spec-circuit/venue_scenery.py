"""Procedural pit campus, landscape and planting for The Spec Circuit."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

from build_blueprint import side_right
from environment import xyz
from road import road_point


COURSE_AXIS = (1.0, 0.0)
BUILDING = "Building_White"
CANOPY = "Grandstand_Canopy"
DARK = "Spec anthracite"
CONCRETE = "Spec concrete"
GLASS = "Spec smoked glazing"
METAL = "Spec silver metal"
RED = "Spec oxblood"
PALE = "Spec warm ivory"
TEAL = "Spec deep green"
TIMBER = "Spec oak slats"
SERVICE = "Spec service tarmac"
MARK = "Spec campus paint"
SIGNS = "Spec lettering"


def materials(scene, boxes):
    for name, color, roughness, metal in [
        (BUILDING, "#dbd7c6", 0.82, 0), (CANOPY, "#7c8b8b", 0.59, 0.28),
        (DARK, "#253137", 0.62, 0.16), (CONCRETE, "#97978a", 0.94, 0),
        (GLASS, "#324952", 0.26, 0.16), (METAL, "#a7b1ae", 0.46, 0.52),
        (RED, "#8e3731", 0.72, 0), (PALE, "#e2d9b9", 0.85, 0), (TEAL, "#2e5147", 0.8, 0),
        (TIMBER, "#896346", 0.91, 0), (SERVICE, "#50544f", 0.98, 0), (MARK, "#dedbc8", 0.91, 0),
        ("Lake_Water", "#304d4a", 0.27, 0.05), ("Tree_Canopy", "#ffffff", 0.98, 0),
        ("Tree_Trunk", "#6a5340", 0.98, 0),
    ]:
        scene.material(name, color, rough=roughness, metal=metal)

    atlas = Image.new("RGB", (1024, 512), "#29363b")
    draw = ImageDraw.Draw(atlas)
    cells = {}

    def label(key, text, bounds, size, bg, fg="#efe8d1"):
        x, y, width, height = bounds
        draw.rectangle((x, y, x + width - 1, y + height - 1), fill=bg)
        draw.text((x + width / 2, y + height / 2), text, font=ImageFont.load_default(size=size),
                  anchor="mm", fill=fg, stroke_width=1, stroke_fill=fg)
        cells[key] = np.array([x + 2, y + 2, x + width - 2, y + height - 2]) / [1024, 512, 1024, 512]

    label("venue", "THE SPEC CIRCUIT", (0, 0, 1024, 118), 73, "#26383d")
    label("control", "CORRIDA  /  RACE CONTROL", (0, 128, 680, 86), 47, "#3d524d")
    label("paddock", "PADDOCK  •  BELTEIN", (688, 128, 336, 86), 31, "#394447")
    label("pit", "BOXES  /  PIT LANE", (0, 224, 540, 64), 39, "#394447")
    for number in range(boxes):
        col, row = number % 14, number // 14
        label(number, f"{number + 1:02d}", (col * 72, 304 + row * 66, 69, 61), 41, "#404b4c")
    scene.material(SIGNS, "#ffffff", rough=0.78, texture=scene.texture("Original circuit wayfinding", atlas, 92))
    return cells


def sign(scene, cells, key, centre, tangent, width, height):
    centre = np.asarray(centre)
    across = np.asarray(tangent) * width / 2
    rise = np.array([0.0, height / 2, 0.0])
    u, v, r, b = cells[key]
    scene.faces("Spec venue lettering", SIGNS,
                [[centre - across + rise, centre + across + rise, centre + across - rise, centre - across - rise]],
                [(u, v), (r, v), (r, b), (u, b)], castShadow=False)


def pit_complex(scene, boxes, ground, cells):
    grade = ground.campus
    x_left, x_right, garage_edge = grade.left, grade.right, grade.front
    span = (x_right - x_left) / len(boxes)
    terrace_y = float(np.max(boxes[:, 1])) + 5.25
    for number, (x, _, _, _) in enumerate(boxes):
        floor = float(grade.pavement([x, garage_edge])) + 0.02
        # An open recess and the rear shutter read as separate faces from the pit lane.
        scene.box("Spec pit garage interiors", DARK, [x, floor + 1.95, garage_edge + 10.0], COURSE_AXIS,
                  span - 0.54, 1.2, 3.9)
        scene.box("Spec pit garage floors", CONCRETE, [x, floor - 0.22, garage_edge + 5.4], COURSE_AXIS,
                  span, 10.8, 0.46, castShadow=False)
        scene.box("Spec pit garage columns", BUILDING, [x - span / 2 + 0.22, floor + 2.0, garage_edge + 5.3],
                  COURSE_AXIS, 0.44, 10.6, 4.0)
        scene.box("Spec pit building fascia", BUILDING, [x, (floor + 3.98 + terrace_y) / 2, garage_edge + 0.24],
                  COURSE_AXIS, span, 0.48, terrace_y - floor - 3.98)
        scene.box("Spec pit building band", RED, [x, terrace_y - 0.28, garage_edge - 0.06], COURSE_AXIS,
                  span, 0.24, 0.24)
        sign(scene, cells, number, [x, floor + 4.32, garage_edge - 0.205], [-1, 0, 0], 1.5, 0.64)
    apron_x = np.r_[x_left, grade.box_x, x_right]
    apron = np.stack(np.meshgrid(apron_x, [grade.apron + 0.055, garage_edge - 1.7, garage_edge + 0.28]), -1)
    approach = np.maximum(grade.pavement(apron), ground(apron) + 0.064)
    scene.strip("Spec garage approach", CONCRETE, xyz(apron, approach), castShadow=False)
    centre = (x_left + x_right) / 2
    width = x_right - x_left
    scene.box("Spec terraces structural deck", CONCRETE, [centre, terrace_y - 0.19, garage_edge + 6.6], COURSE_AXIS,
              width, 13.4, 0.42)
    scene.box("Spec pit building rear", BUILDING, [centre, terrace_y - 2.5, garage_edge + 12.7], COURSE_AXIS,
              width, 0.5, 4.9)
    return x_left, x_right, garage_edge, terrace_y


def grandstand(scene, campus, cells):
    x_left, x_right, front, floor = campus
    # Touring cars approach from the western end. The grandstand faces the straight
    # from above the pit block, with repeated access aisles and a cantilever roof.
    x_left += 8.0
    x_right = min(x_right - 42.0, x_left + 253.0)
    centre, width = (x_left + x_right) / 2, x_right - x_left
    north = front + 1.5
    for row in range(9):
        z = north + 0.94 * row
        y = floor + 0.39 * row
        scene.box("Spec grandstand tiers", CONCRETE, [centre, floor + (0.39 * row - 0.24) / 2, z + 0.34], COURSE_AXIS,
                  width, 0.99, 0.39 * row + 0.24)
        for block, start in enumerate(np.arange(x_left + 6.0, x_right - 6.0, 19.0)):
            length = min(15.2, x_right - start - 2.0)
            if length < 1.0:
                continue
            tone = (RED, RED, PALE, TEAL, RED, RED, TEAL)[(block + (row // 3 if block % 4 == 2 else 0)) % 7]
            scene.box("Spec grandstand benches", tone, [start + length / 2, y + 0.36, z + 0.48], COURSE_AXIS,
                      length, 0.52, 0.18, castShadow=False)
            scene.box("Spec grandstand seat backs", tone, [start + length / 2, y + 0.58, z + 0.72], COURSE_AXIS,
                      length, 0.09, 0.36, castShadow=False)
    for step in np.arange(x_left + 2, x_right + 1, 19):
        scene.beam("Spec grandstand aisle handrails", METAL,
                   [step, floor + 0.86, north - 0.58], [step, floor + 4.17, north + 8.96], 0.068, castShadow=False)
    for x in np.linspace(x_left + 0.65, x_right - 0.65, int(np.ceil(width / 10)) + 1):
        rear = [x, floor + 8.3, north + 11.9]
        scene.beam("Spec grandstand supports", DARK, [x, floor + 3.5, north + 11.9], rear, 0.44)
        scene.beam("Spec grandstand roof trusses", METAL, rear, [x, floor + 7.53, north - 2.2], 0.26)
        scene.beam("Spec grandstand roof trusses", METAL, [x, floor + 5.1, north + 11.9],
                   [x, floor + 7.53, north - 2.2], 0.16)
    canopy = [[x_left - 1.0, floor + 7.7, north - 2.5], [x_right + 1.0, floor + 7.7, north - 2.5],
              [x_right + 1.0, floor + 8.53, north + 12.4], [x_left - 1.0, floor + 8.53, north + 12.4]]
    scene.faces("Spec main grandstand canopy", CANOPY, [canopy[::-1]])
    scene.box("Spec canopy leading edge", DARK, [centre, floor + 7.7, north - 2.55], COURSE_AXIS,
              width + 2.2, 0.24, 0.52)
    scene.box("Spec grandstand front rail", METAL, [centre, floor + 0.98, north - 1.12], COURSE_AXIS,
              width, 0.07, 0.08, castShadow=False)
    sign(scene, cells, "venue", [centre, floor + 7.7, north - 2.69], [-1, 0, 0], 7.8, 0.76)


def paddock(scene, campus, ground, cells):
    x_left, x_right, front, floor = campus
    grade = ground.campus
    footprint = np.r_[np.arange(x_left - 18, x_right + 18, 6), x_right + 18]
    edges = np.stack(np.meshgrid(footprint, front + np.array([12.4, 21, 36, 45, 54, 64, 73, 84])), -1)
    scene.strip("Spec paddock plaza", SERVICE, xyz(edges, grade.pavement(edges)), castShadow=False)

    view = x_right - 20.5
    scene.box("Spec race control tower", BUILDING, [view, floor + 3.7, front + 6.8], COURSE_AXIS, 33, 12.3, 7.7)
    scene.box("Spec race control glazing", GLASS, [view, floor + 4.6, front + 0.59], COURSE_AXIS, 31.2, 0.22, 4.35)
    scene.box("Spec race control glazing", GLASS, [view + 16.55, floor + 4.6, front + 6.8], COURSE_AXIS, 0.16, 11.4, 4.35)
    scene.box("Spec race control roof", CANOPY, [view, floor + 7.84, front + 6.8], COURSE_AXIS, 35.2, 13.6, 0.82)
    scene.box("Spec race control awning", RED, [view, floor + 2.1, front - 0.48], COURSE_AXIS, 31.5, 2.5, 0.27)
    for x in np.linspace(view - 15.4, view + 15.4, 11):
        scene.box("Spec race control mullions", DARK, [x, floor + 4.6, front + 0.46], COURSE_AXIS, 0.10, 0.12, 4.4)
    for y in (floor + 3.5, floor + 5.62):
        scene.box("Spec race control mullions", DARK, [view, y, front + 0.45], COURSE_AXIS, 31.2, 0.12, 0.11)
    scene.beam("Spec race control mast", METAL, [view + 10, floor + 8.1, front + 9],
               [view + 10, floor + 14.5, front + 9], 0.1, castShadow=False)
    sign(scene, cells, "control", [view, floor + 7.8, front - 0.05], [-1, 0, 0], 8.8, 0.9)
    sign(scene, cells, "pit", [x_left + 10.3, floor - 0.74, front - 0.04], [-1, 0, 0], 5.6, 0.6)

    for x in np.linspace(x_left + 27, x_right - 27, 4):
        z = front + 63.0
        level = float(grade.pavement([x, z]))
        scene.box("Spec paddock workshops", BUILDING, [x, level + 2.8, z], COURSE_AXIS, 38, 17, 6.0)
        scene.box("Spec paddock workshop roofs", CANOPY, [x, level + 6.1, z], COURSE_AXIS, 40, 18.4, 0.56)
        scene.box("Spec workshops glazed frontage", GLASS, [x, level + 3.72, z - 8.57], COURSE_AXIS, 33.4, 0.19, 2.3)
        for offset in np.arange(-16.0, 16.1, 4.0):
            scene.box("Spec workshop mullions", DARK, [x + offset, level + 3.72, z - 8.69], COURSE_AXIS,
                      0.095, 0.12, 2.3)
        for offset in (-8.0, 8.0):
            scene.box("Spec paddock bay doors", DARK, [x + offset, level + 1.15, z + 8.56], COURSE_AXIS, 6.7, 0.14, 2.8)

    for i, x in enumerate(np.arange(x_left + 18, x_right - 20, 16.0)):
        z = front + 44.0
        g = float(grade.pavement([x, z]))
        scene.box("Spec paddock trucks", (PALE, DARK, RED, TEAL)[i % 4], [x, g + 1.91, z], (0, 1),
                  10.9, 2.62, 2.7, castShadow=False)
        scene.box("Spec paddock truck cabs", BUILDING, [x, g + 1.48, z + 6.25], (0, 1),
                  2.8, 2.57, 2.32, castShadow=False)
        scene.box("Spec paddock truck windscreens", GLASS, [x, g + 2.15, z + 7.67], (0, 1),
                  0.12, 2.31, 0.77, castShadow=False)
        for wd in (-4.4, -3.0, 6.7):
            for side in (-1, 1):
                scene.box("Spec paddock truck wheels", DARK, [x + side * 1.05, g + 0.45, z + wd], (0, 1),
                          0.83, 0.52, 0.88, castShadow=False)
    x, z = x_right + 29.0, front + 81.0
    g = float(ground([x, z]))
    scene.box("Spec paddock wayfinding", DARK, [x, g + 1.68, z], COURSE_AXIS, 5.8, 0.21, 1.3, castShadow=False)
    sign(scene, cells, "paddock", [x, g + 1.68, z - 0.12], [-1, 0, 0], 5.6, 0.98)
    for lateral in (-2.68, 2.68):
        scene.beam("Spec paddock wayfinding posts", METAL, [x + lateral, g, z], [x + lateral, g + 2.4, z], 0.10)


def gantry(scene, blueprint, edges, ground, cells):
    s = 14.0
    centre = road_point(blueprint, s)
    _, tangent, _ = blueprint.plan_at(s)
    right = side_right(tangent)
    left_offset = -max(13.6, float(edges.at(-1, s).wall_offset_m) + 1.4)
    right_offset = edges.pit.divider_offset_m
    poles = road_point(blueprint, s, [left_offset, right_offset])
    poles[0, 1] = ground(poles[0, [0, 2]])
    ends = poles.copy()
    ends[:, 1] = centre[1] + 8.1
    for pole, end in zip(poles, ends):
        scene.beam("Spec timing gantry structure", DARK, pole, end, 0.78)
    for shift in (-0.48, 0.48):
        top = ends + np.array([shift * tangent[0], 0, shift * tangent[1]])
        beam_low = top - [0.0, 1.16, 0.0]
        scene.beam("Spec timing gantry structure", DARK, *top, 0.25)
        scene.beam("Spec timing gantry structure", DARK, *beam_low, 0.22)
        panels = np.linspace(0, 1, 11)[:, None]
        upper = top[0] + panels * (top[1] - top[0])
        lower = beam_low[0] + panels * (beam_low[1] - beam_low[0])
        for i in range(len(panels) - 1):
            a, b = (upper[i], lower[i + 1]) if i % 2 == 0 else (lower[i], upper[i + 1])
            scene.beam("Spec timing gantry structure", DARK, a, b, 0.10)
    midpoint = centre + [0, 7.63, 0]
    scene.box("Spec timing gantry nameplate", DARK, midpoint, tangent, 1.25, 9.2, 1.22)
    sign(scene, cells, "venue", midpoint - np.array([tangent[0], 0, tangent[1]]) * 0.64,
         [right[0], 0, right[1]], 8.96, 1.04)
    scene.box("Prop_StartLights_0", DARK, centre + [0, 6.49, 0], tangent, 0.54, 3.45, 0.70)


def service_network(scene, campus, ground):
    x_left, x_right, front, _ = campus
    routes = [
        [[x_left - 183, front + 72], [x_left - 72, front + 91], [x_left - 24, front + 84],
         [x_left + 36, front + 79], [x_right - 12, front + 79], [x_right + 89, front + 71],
         [x_right + 156, front + 109], [x_right + 266, front + 118]],
        [[x_left - 58, front + 87], [x_left - 28, front + 68], [x_left - 31, front + 39], [x_left - 16, front + 22]],
        [[x_right + 15, front + 77], [x_right + 24, front + 62], [x_right + 22, front + 39], [x_right + 16, front + 25]],
    ]
    paths = []
    for path in routes:
        points = np.asarray(path)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        stations = np.linspace(0, d[-1], int(np.ceil(d[-1] / 3.2)) + 1)
        fit = PchipInterpolator(d, points, axis=0)
        centres = fit(stations)
        forward = fit(stations, 1)
        normal = side_right(forward / np.linalg.norm(forward, axis=-1)[:, None])
        edges = centres[:, None, :] + normal[:, None, :] * np.array([-3.25, 3.25])[None, :, None]
        dry = (ground.verge_margin(edges) > 2.1).all(axis=1)
        scene.strip("Spec venue service roads", SERVICE, xyz(edges, ground(edges) + 0.15),
                    mask=(dry[:-1] & dry[1:])[:, None], castShadow=False)
        paths.append(centres[dry])
    for x in np.arange(x_left + 1.0, x_right, 8.0):
        band = np.array([[[x, front + 29], [x + 0.13, front + 29]], [[x, front + 35], [x + 0.13, front + 35]]])
        scene.strip("Spec paddock stall paint", MARK, xyz(band, ground.campus.pavement(band) + 0.019), castShadow=False)
    return np.concatenate(paths)


def ponds(scene, ground):
    for pond in ground.ponds:
        points = np.vstack([pond.centre, pond.ring(1.01, 56)])
        triangles = [[0, j % 56 + 1, j] for j in range(1, 57)]
        scene.mesh("Spec heathland ponds", "Lake_Water", xyz(points, np.full(len(points), pond.water_y)),
                   triangles, castShadow=False)


def trees(scene, ground, campus, service):
    rng = np.random.default_rng(234098)
    bounds = ground.bounds + [[-208, -195], [231, 193]]
    grid = np.stack(np.meshgrid(np.arange(bounds[0, 0], bounds[1, 0], 12.8),
                               np.arange(bounds[0, 1], bounds[1, 1], 12.8)), -1).reshape(-1, 2)
    grid += rng.uniform(-5.9, 5.9, grid.shape)
    x, z = grid.T
    left, right, front, _ = campus
    planted = (ground.verge_margin(grid) > 8.5) & (cKDTree(service).query(grid)[0] > 9.8)
    planted &= ~((x > left - 25) & (x < right + 29) & (z > -4.0) & (z < front + 91))
    openness = np.clip(0.32 + 0.28 * np.sin(x / 76 + z / 124) + 0.23 * np.cos(x / 138 - z / 72), 0.07, 0.78)
    planted &= rng.random(len(grid)) < openness
    for pond in ground.ponds:
        planted &= pond.radial(grid) > 1.12
    plan = grid[planted]
    choices = rng.random(len(plan)) >= 0.39
    ground_y = ground(plan)
    # Coarse spatial chunks preserve view-frustum culling while each species' crown and
    # trunk use a shared buffer. Avoid individual meshes or per-tree materials.
    quadrants = (plan[:, 0] > ground.bounds.mean(axis=0)[0]) + 2 * (plan[:, 1] > ground.bounds.mean(axis=0)[1])
    for species, label in enumerate(("Holm oaks", "Stone pines")):
        for quadrant in range(4):
            in_tile = (quadrants == quadrant) & (choices == species)
            amount = int(in_tile.sum())
            if amount == 0:
                continue
            angle = rng.uniform(0, 2 * np.pi, amount)
            rot = np.column_stack([np.zeros(amount), np.sin(angle * 0.5), np.zeros(amount), np.cos(angle * 0.5)])
            height = rng.uniform(0.69, 1.48, amount)
            width = rng.uniform(0.72, 1.30, amount)
            instance = {"TRANSLATION": xyz(plan[in_tile], ground_y[in_tile] - 0.07), "ROTATION": rot,
                        "SCALE": np.column_stack([width, height, width])}
            trunk = f"Spec {label} trunks {quadrant}"
            scene.box(trunk, "Tree_Trunk", [0, 2.14, 0], COURSE_AXIS, 0.37, 0.40, 4.3, castShadow=False)
            scene.instances[trunk] = instance
            crown = f"Spec {label} crowns {quadrant}"
            add_crown(scene, crown, species)
            scene.instances[crown] = instance


def add_crown(scene, name, species):
    # Umbrella pines and more rounded broadleaf canopies, each with an asymmetric outline.
    sides = 9
    angles = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    outline = 1.0 + 0.17 * np.sin(3 * angles + species) + 0.12 * np.cos(angles * 2 + 0.3)
    if species:
        layers = [(3.1, 1.1), (4.35, 2.55), (5.7, 3.34), (6.95, 2.27), (7.48, 0.94)]
        tone = np.array([0.067, 0.112, 0.047])
    else:
        layers = [(2.0, 1.52), (3.45, 3.08), (4.9, 3.35), (6.07, 2.51), (6.65, 1.12)]
        tone = np.array([0.097, 0.155, 0.054])
    vertices = [[0.0, layers[0][0] - 0.25, 0.0]]
    for i, (level, radius) in enumerate(layers):
        turn = angles + 0.08 * i
        points = np.column_stack([np.cos(turn), np.sin(turn)]) * (radius * outline)[:, None]
        vertices.extend(xyz(points, level + np.cos(turn * 3) * 0.21).tolist())
    peak = len(vertices)
    vertices.append([0.22, layers[-1][0] + 0.33, -0.21])
    faces = []
    for index in range(sides):
        next_index = (index + 1) % sides
        faces.extend([[0, index + 1, next_index + 1], [peak, peak - sides + next_index, peak - sides + index]])
        for row in range(len(layers) - 1):
            a, b = (row * sides + 1) + np.array([index, next_index])
            faces.extend([[a, a + sides, b], [b, a + sides, b + sides]])
    vertices = np.asarray(vertices)
    brightness = np.interp(vertices[:, 1], [vertices[0, 1], vertices[-1, 1]], [0.68, 1.43])
    brightness *= 1 + 0.09 * np.sin(vertices[:, 0] * 2.6 + vertices[:, 2] * 1.7)
    scene.mesh(name, "Tree_Canopy", vertices, faces, color=brightness[:, None] * tone, castShadow=False)


def build_scenery(scene, blueprint, edges, ground, track_data):
    boxes = np.asarray(track_data["pitLane"]["boxes"])
    cells = materials(scene, len(boxes))
    campus = pit_complex(scene, boxes, ground, cells)
    grandstand(scene, campus, cells)
    paddock(scene, campus, ground, cells)
    gantry(scene, blueprint, edges, ground, cells)
    service = service_network(scene, campus, ground)
    ponds(scene, ground)
    trees(scene, ground, campus, service)
