"""Batched scenery for the mapped service roads, stands, vegetation and shoreline."""

import numpy as np
from layout import right, unit, xyz


def add_scenery(scene, data, road_index, ground, bounds, half_width, key):
    from PIL import Image, ImageDraw

    lo, hi = bounds
    rng = np.random.default_rng(42)
    cell = 12
    size = tuple((np.ceil((hi - lo) / cell).astype(int) + 1).tolist())
    forest = Image.new("L", size)
    water = Image.new("L", size)
    parking = Image.new("L", size)
    sand = Image.new("L", size)
    layers = {
        "wood": forest,
        "forest": forest,
        "water": water,
        "parking": parking,
        "sand": sand,
        "beach": sand,
    }
    for kind, coordinates in data["land"]:
        p = np.asarray(coordinates)
        if kind == "coastline":
            # OSM coastlines run with land on the left. Extend a ribbon seaward.
            delta = unit(np.gradient(p, axis=0))
            across = np.column_stack([-delta[:, 1], delta[:, 0]])
            sea = p + across * 500
            scene.strip(
                "Red Sea",
                "water",
                np.stack(
                    [xyz(p, ground(p) + 0.35), xyz(sea, ground(p) + 0.35)], axis=1
                ),
            )
        elif kind in layers and len(p) > 2 and np.array_equal(p[0], p[-1]):
            ImageDraw.Draw(layers[kind]).polygon(
                [tuple(v) for v in (p - lo) / cell], fill=255
            )
    # Rasterising polygons to a small local grid handles concave shorelines and parking areas.
    z, x = np.indices(size[::-1])
    grid = lo + np.stack([x, z], axis=-1) * cell
    for layer, name, material in [
        (water, "Water", "water"),
        (parking, "Paddock paving", "lanes"),
        (sand, "Sand beds", "sand"),
    ]:
        occupied = np.asarray(layer)[:-1, :-1] > 0
        centres = grid[:-1, :-1][occupied] + cell / 2
        centres = centres[road_index.query(centres)[0] > half_width + cell]
        if len(centres):
            corners = centres[:, None] + cell / 2 * np.array(
                [[-1, -1], [-1, 1], [1, 1], [1, -1]]
            )
            scene.faces(name, material, xyz(corners, ground(corners) + 0.22))
    for road in data["roads"]:
        p = np.array(road)
        p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 0.1]]
        if (
            len(p) < 2
            or (np.min(p, axis=0) > hi).any()
            or (np.max(p, axis=0) < lo).any()
        ):
            continue
        normal = right(unit(np.gradient(p, axis=0)))
        road_strip = np.stack([p - 2.3 * normal, p + 2.3 * normal], axis=1)
        distance = road_index.query(p)[0]
        allow = (distance[:-1] > half_width + 5) & (distance[1:] > half_width + 5)
        scene.strip(
            "Service lanes",
            "lanes",
            xyz(road_strip, ground(road_strip) + 0.26),
            mask=allow,
        )
    # Batch the tree crowns and trunks across the venue in two draw calls.
    pos = grid[np.asarray(forest) > 0]
    individual = np.asarray(data["trees"]).reshape(-1, 2)
    if len(pos):
        pos = pos + rng.uniform(-5, 5, pos.shape)
        dist = road_index.query(pos)[0]
        pos = pos[(dist > half_width + 14) & (dist < 340)]
        if len(pos) > 850:
            pos = pos[rng.choice(len(pos), 850, replace=False)]
    if key == "barbagallo" and len(pos) < 60:
        # Broad scrub and trees beyond the outer shoulders, with approximate individual locations.
        sample = rng.uniform(lo, hi, (1500, 2))
        distance = road_index.query(sample)[0]
        pos = np.concatenate([pos, sample[(distance > 100) & (distance < 255)]])
    crowns = np.concatenate([pos, individual])
    if len(crowns):
        crowns = crowns[road_index.query(crowns)[0] > half_width + 4][:1100]
    if not len(crowns):
        return
    sides = 6
    angles = np.arange(sides) * 2 * np.pi / sides + rng.uniform(
        0, 0.7, (len(crowns), 1)
    )
    directions = np.stack([np.cos(angles), np.sin(angles)], axis=-1)
    radius = rng.uniform(2.5, 5.3, (len(crowns), 1)) * rng.uniform(
        0.8, 1.12, angles.shape
    )
    height = rng.uniform(5, 11, len(crowns))
    base = ground(crowns)
    rng_shift = rng.uniform(-0.8, 0.8, crowns.shape)
    rings = [
        xyz(
            crowns[:, None]
            + radius[..., None] * scale * directions
            + rng_shift[:, None] * rise,
            base[:, None]
            + height[:, None] * (rise + rng.uniform(-0.06, 0.06, angles.shape)),
        )
        for scale, rise in [(0.55, 0.30), (1, 0.54), (0.74, 0.79), (0.23, 0.93)]
    ]
    verts = np.concatenate(rings, axis=1)
    i = np.arange(sides)
    faces = []
    for layer in range(3):
        a = i + layer * sides
        b = np.roll(a, -1)
        faces.extend(np.stack([a, a + sides, b], axis=1))
        faces.extend(np.stack([b, a + sides, b + sides], axis=1))
    for j in range(1, sides - 1):
        faces.append([3 * sides, 3 * sides + j + 1, 3 * sides + j])
    triangles = np.arange(len(crowns))[:, None, None] * (4 * sides) + np.array(faces)
    scene.mesh("Tree canopy", "leaf", verts, triangles)
    for perpendicular in [np.array([0.23, 0.07]), np.array([-0.07, 0.23])]:
        bottom = xyz(crowns - perpendicular, base - 0.2)
        other = xyz(crowns + perpendicular, base - 0.2)
        rise = np.stack(
            [np.zeros_like(height), height * 0.55, np.zeros_like(height)], axis=1
        )
        scene.faces(
            "Tree trunks",
            "bark",
            np.stack([bottom, other, other + rise, bottom + rise], axis=1),
        )
