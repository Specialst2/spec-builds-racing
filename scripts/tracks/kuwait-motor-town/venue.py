"""As-built grandstand / pit complex, paddock, club facilities and the surrounding Kuwait landscape."""

import numpy as np
from geometry import Scene, linear
from layout import LENGTH, OUT, interpolate_way, right, unit, xyz
from materials import sign
from scipy.spatial import Delaunay


def terrain(scene, layout):
    rng = np.random.default_rng(2018)
    # Fine beside the racing surface, progressively coarser across the complex and beyond its boundary.
    a, b = np.meshgrid(np.arange(-1080, 1121, 36), np.arange(-1600, 1521, 36))
    points = np.stack([a.ravel(), b.ravel()], -1) + rng.uniform(-5, 5, (a.size, 2))
    bands = [points]
    for side in [-1, 1]:
        for dist in [0, 8, 20, 38, 65]:
            band = layout.pt(layout.s[::4], side * (layout.wall[side][::4] + dist))[:, [0, 2]]
            bands.append(band)
    for radius, count in [(1850, 130), (2600, 140), (3500, 100), (5100, 85), (6500, 80)]:
        angle = np.linspace(0, 2 * np.pi, count, endpoint=False)
        bands.append(np.column_stack([np.cos(angle), np.sin(angle)]) * radius)
    xy = np.unique(np.round(np.vstack(bands), 2), axis=0)
    h = layout.ground(xy)
    dist, ix = layout.tree.query(xy)
    side = np.sign(((xy - layout.xy[ix]) * layout.r[ix]).sum(1))
    rim = np.where(side < 0, layout.wall[-1][ix], layout.wall[1][ix])
    relief = np.clip((dist - rim) / 95, 0, 1)
    h += relief * (0.36 * np.sin(xy[:, 0] / 58) * np.cos(xy[:, 1] / 74) + 0.20 * np.sin(xy[:, 1] / 27))
    # Seal the graded apron onto a slightly recessed earth surface, including narrow infield islands.
    h -= np.where(dist < rim + 8, 0.42, 0.14)
    p = xyz(xy, h)
    f = Delaunay(xy).simplices[:, ::-1]
    noise = (
        0.89
        + 0.09 * np.sin(xy[:, 0] / 71 + xy[:, 1] / 93)
        + 0.04 * np.cos(xy[:, 0] / 34) * np.sin(xy[:, 1] / 19)
    )
    color = np.clip(noise[:, None] * np.array([1, 0.99, 0.967]), 0.7, 1)
    scene.mesh("Desert terrain", "Desert", p, f, xy / 15, color=color, castShadow=False)
    # Vegetated islands visible in the 2022 aerial. Their outlines and planting are approximate.
    for n, along, across, side, mat in [
        (5, 69, 48, -1, "Irrigated turf"),
        (20, 56, 15, -1, "Irrigated turf"),
        (2, 43, 15, -1, "Clay"),
    ]:
        s = layout.apex[n - 1]
        i = layout.index(s)
        cen = layout.pt(s, side * (across + 18))[[0, 2]]
        angles = np.linspace(0, 2 * np.pi, 35, endpoint=False)
        pts = (
            cen
            + np.cos(angles)[:, None] * layout.t[i] * along
            + np.sin(angles)[:, None] * layout.r[i] * across
        )
        pts = np.vstack([cen, pts])
        verts = xyz(pts, layout.ground(pts) + 0.025)
        faces = [[0, 1 + (j + 1) % 35, j + 1] for j in range(35)]
        # Avoid covering any asphalt under the foreshortened headland.
        ok = np.all(layout.tree.query(pts[np.array(faces)])[0] > 11, axis=1)
        scene.mesh("Planted island " + str(n), mat, verts, np.array(faces)[ok], pts / 3.2, castShadow=False)
    # Terraced landscaped shoulder opposite the garages, visible in the organizer's grid photograph.
    # Keep the venue service road between the catch fence and the inner foot of the embankment.
    sta = np.arange(-125, 267, 4.0)
    taper = np.sin(np.pi * (sta - sta[0]) / (sta[-1] - sta[0])) ** 0.65
    verge = layout.at(layout.wall[-1], sta) + 11.4
    cross = np.array([0, 0.18, 0.47, 0.78, 1])
    widths = 4 + 12 * taper
    offset = -(verge[:, None] + widths[:, None] * cross)
    xy = layout.pt(sta[:, None], offset)[:, :, [0, 2]]
    raised = (np.sin(np.pi * cross) * 1.35)[None, :] * taper[:, None]
    scene.strip(
        "Landscaped pit straight",
        "Irrigated turf",
        xyz(xy, layout.ground(xy) + 0.07 + raised),
        xy / 3.2,
        castShadow=False,
    )
    for ix in range(4, len(sta) - 3, 3):
        for k in range(rng.integers(2, 5)):
            location = (
                xy[ix, 2]
                + layout.t[layout.index(sta[ix])] * rng.uniform(-4, 4)
                + layout.r[layout.index(sta[ix])] * rng.uniform(-1.2, 1.2)
            )
            g = layout.ground(location) + raised[ix, 2] + 0.12
            size = rng.uniform(0.45, 1.05)
            angles = np.arange(7) * 2 * np.pi / 7 + rng.uniform(0, 0.8)
            ring = np.stack([np.cos(angles), np.sin(angles)], 1)
            bottom = xyz(location + ring * size, g)
            top = xyz(location + ring * size * 0.61, g + 0.54 * size)
            scene.strip(
                "Low planting",
                "Palm fronds",
                np.stack([np.vstack([bottom, bottom[:1]]), np.vstack([top, top[:1]])], 1),
                castShadow=False,
            )
            scene.mesh(
                "Low planting tops",
                "Grass",
                np.vstack([top, xyz(location, g + 0.74 * size)]),
                [[7, j, (j + 1) % 7] for j in range(7)],
                castShadow=False,
            )
    for key, w in layout.ways.items():
        ident = int(key)
        if ident in (807928916, 807928887, 807928897) or w["kind"] not in (
            "raceway",
            "service",
            "parking",
        ):
            continue
        p = layout.way(key) * layout.scale
        closed = np.array_equal(p[0], p[-1])
        if w["kind"] == "parking" or w["name"] in ("Drift Arena", "Offroad 4x4"):
            xy = p[:-1] if closed else p
            # Use the surveyed polygon perimeter, triangulating concavities with earcut.
            polygon(
                scene,
                "Venue hardstanding " + key,
                "Service asphalt" if w["name"] != "Offroad 4x4" else "Clay",
                xy,
                layout.ground(xy) - 0.055,
            )
            continue
        if len(p) < 2:
            continue
        width = 5.5 if w["kind"] == "service" else 7 if w["sport"] == "karting" else 10.5
        if w["name"] == "Drag Strip":
            width = 17
        track = interpolate_way(p, closed, 5)
        if closed:
            track = np.vstack([track, track[:1]])
        r = right(unit(np.gradient(track, axis=0)))
        xy = np.stack([track - r * width / 2, track + r * width / 2], 1)
        v = xyz(xy, layout.ground(xy) - 0.057)
        mat = (
            "Clay" if w["sport"] in ("motocross", "rallycross") or "Dune" in w["name"] else "Service asphalt"
        )
        scene.strip("Other facilities " + mat, mat, v, castShadow=False)
        if w["name"] == "Drag Strip":
            for off in [-8.4, 0, 8.4]:
                v = track + r * off
                ed = np.stack([v, v + r * 0.14], 1)
                scene.strip(
                    "Drag strip lanes",
                    "White paint",
                    xyz(ed, layout.ground(ed) - 0.035),
                    castShadow=False,
                )
    # Gravel berms and a parallel service road are on the desert side of the full GP lap.
    s = np.r_[layout.s[::7], LENGTH]
    line = layout.at(layout.wall[-1], s) + 5.8
    lateral = np.stack([-line, -line - 3.6], 1)
    p = layout.pt(s[:, None], lateral)
    xy = p[:, :, [0, 2]]
    p = xyz(xy, layout.ground(xy) - 0.035)
    scene.strip("Perimeter service road", "Service asphalt", p, castShadow=False)


def polygon(scene, name, mat, xy, h):
    """Ear clipping for the few small simple OSM hardstanding footprints."""
    p = np.asarray(xy)
    remaining = list(range(len(p)))
    faces = []

    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    if sum(cross(a, b) for a, b in zip(p, np.roll(p, -1, 0))) < 0:
        remaining.reverse()
    while len(remaining) > 2:
        for k, b in enumerate(remaining):
            a = remaining[k - 1]
            c = remaining[(k + 1) % len(remaining)]
            if cross(p[b] - p[a], p[c] - p[a]) <= 1e-8:
                continue
            if any(
                all(cross(p[v] - p[u], p[j] - p[u]) >= -1e-6 for u, v in [(a, b), (b, c), (c, a)])
                for j in remaining
                if j not in (a, b, c)
            ):
                continue
            faces.append([c, b, a])
            remaining.pop(k)
            break
        else:
            break
    scene.mesh(name, mat, xyz(p, h), faces, castShadow=False)


def buildings(scene, layout, cells):
    center, t, r, length, width = layout.garage()
    # A viewer on the pit straight looks across the building's axis toward its positive lateral side.
    facade_text_right = -t

    # The building is level along each structural bay. The shallow longitudinal grade follows the pit apron.
    def at(u, v, h=0):
        xy = center + t * u + r * v
        return xyz(xy, layout.ground(center + t * u)) + [0, h, 0]

    def box(n, mat, u, v, h, le, w, he, **extra):
        scene.box(n, mat, at(u, v, h), t, le, w, he, **extra)

    def panel(n, mat, u, v, h, span, hei, repeat=1):
        pts = [
            at(u - span / 2, v, h + hei / 2),
            at(u + span / 2, v, h + hei / 2),
            at(u + span / 2, v, h - hei / 2),
            at(u - span / 2, v, h - hei / 2),
        ]
        scene.faces(n, mat, [pts], uv=[(0, 0), (repeat, 0), (repeat, 1), (0, 1)], castShadow=False)

    for u in np.arange(-length / 2 + 7.44, length / 2, 14.88):
        box("Pit building bays", "Ivory", u, 0, 3.1, 14.9, width, 6.6)
        box("Hospitality glazing", "Glass", u, -width / 2 - 0.4, 6.55, 14.9, 0.74, 2.2)
        box("Hospitality shade", "Concrete", u, -width / 2, 8.04, 14.94, 3.6, 0.52)
        panel("Gallery windows", "Glazed bay", u, -width / 2 - 0.79, 6.55, 14.72, 2.07, 3)
        box("Gallery sill", "Steel", u, -width / 2 - 1.08, 5.48, 14.90, 0.64, 0.16, castShadow=False)
        for d in np.linspace(-6.8, 6.8, 6):
            box(
                "Hospitality mullions",
                "Steel",
                u + d,
                -width / 2 - 0.82,
                6.55,
                0.09,
                0.22,
                2.28,
                castShadow=False,
            )
    # Numbered garage openings, shutter blades and a shaded reveal inside each portal.
    for j in range(32):
        u = ((j + 0.5) / 32 - 0.5) * length
        box("Garage reveals", "Charcoal", u, -width / 2 - 0.06, 2.27, 6.48, 0.32, 4.34)
        front = -width / 2 - 0.28
        if j % 5 not in (1, 2):
            panel("Closed roller shutters", "Rolled steel", u, front, 2.25, 5.99, 3.94)
        else:
            panel("Raised roller shutters", "Rolled steel", u, front, 3.73, 5.99, 0.99)
            box(
                "Garage workbenches",
                "Garage doors",
                u - 0.5,
                front - 0.02,
                0.83,
                3.28,
                0.11,
                0.78,
                castShadow=False,
            )
            box(
                "Garage cabinets",
                "Safety red",
                u + 1.75,
                front - 0.03,
                0.90,
                0.88,
                0.12,
                1.62,
                castShadow=False,
            )
            box(
                "Garage ceiling lights",
                "Signal",
                u,
                front - 0.025,
                2.90,
                3.3,
                0.09,
                0.08,
                castShadow=False,
            )
        for side in [-1, 1]:
            box("Door jambs", "Steel", u + 3.12 * side, front, 2.2, 0.14, 0.18, 4.36, castShadow=False)
        sign(
            scene,
            cells,
            "Garage identifiers",
            "box" + str(j + 1),
            at(u + 2.62, -width / 2 - 0.42, 4.45),
            facade_text_right,
            1.05,
            0.65,
        )
    # Concrete stepped bowl over the garages. Longitudinal aisles break the warm-coloured seating into sections.
    steps = 17
    seating = Scene()
    seat_mats = ["Red seat", "Orange seat", "Amber seat", "Yellow seat"]
    colors = ["bd3933", "e56325", "ef9a22", "edb633"]
    seat_shell = seating.material("Seat shell", "ffffff")
    palette = [linear(color) for color in colors]
    rng = np.random.default_rng(56)
    inst = {}
    count = 0
    for row in range(steps):
        v = -13.0 + row * 0.97
        h = 8.32 + row * 0.46
        for bay in range(24):
            u = (bay + 0.5) * length / 24 - length / 2
            span = length / 24
            box(
                "Stepped precast bowl",
                "Concrete",
                u,
                v,
                h - 0.26,
                span + 0.03,
                1.0,
                0.51,
                castShadow=False,
            )
            tint = int(np.clip((row / steps) * 3.5 + 0.78 * np.sin(bay * 0.57 + row * 0.63), 0, 3))
            mat = seat_mats[tint]
            # Colour on the riser keeps the pattern legible beyond the seat-detail LOD.
            box("Seat risers " + mat, mat, u, v, h + 0.055, span - 1.05, 0.78, 0.11, castShadow=False)
            for j in range(17):
                along = u + (j - 8) * 0.5
                col = np.clip(tint + (rng.choice([-1, 0, 1]) if rng.random() < 0.14 else 0), 0, 3)
                inst.setdefault(bay // 6, []).append((at(along, v, h + 0.15), int(col)))
                count += 1
    # Local X follows the rows, local Z faces the rear of the seats.
    yaw = np.arctan2(-t[1], t[0])
    # All shells face the same way. Bake this one rotation into the shared shape.
    c, s = np.cos(yaw), np.sin(yaw)
    rotation = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    for tile, chairs in inst.items():
        name = f"Seats_{tile}"
        uvkey = f"seat-{tile}"
        # Small folded pan and inclined back, eight triangles per chair including the sides of the back.
        v = np.array(
            [
                [-0.21, 0.16, -0.26],
                [0.21, 0.16, -0.26],
                [0.22, 0.12, 0.12],
                [-0.22, 0.12, 0.12],
                [-0.20, 0.43, 0.22],
                [0.20, 0.43, 0.22],
                [0.215, 0.14, 0.16],
                [-0.215, 0.14, 0.16],
            ]
        )
        seating.mesh(
            name,
            seat_shell,
            v @ rotation,
            [[0, 3, 1], [1, 3, 2], [3, 4, 2], [2, 4, 5], [4, 7, 5], [5, 7, 6], [4, 3, 7], [2, 5, 6]],
            tile=uvkey,
            level=0,
            **{"from": 0, "until": 230, "shadow": False},
        )
        # A uniformly mixed prefix lets reduced density keep every section and colour represented.
        order = rng.permutation(len(chairs))
        seating.instances[name] = {
            "TRANSLATION": [chairs[i][0] for i in order],
            "_COLOR_0": [palette[chairs[i][1]] for i in order],
        }
    (OUT / "scenery").mkdir(exist_ok=True)
    seating.write(OUT / "scenery/grandstand.glb")
    # Deep cantilever roof. Front and rear edges are pitched independently, with a shallow crown along the length.
    u = np.linspace(-length / 2 - 3, length / 2 + 3, 33)

    def edge(u, v, h):
        crest = 1.4 * np.cos(np.pi * u / (length + 6))
        return np.stack([at(float(x), v, float(y) + h) for x, y in zip(u, crest)])

    roof = np.stack([edge(u, -18.8, 21.1), edge(u, -6.3, 21.95), edge(u, 11.3, 21.0), edge(u, 21.1, 18.4)], 1)
    scene.strip("Grandstand canopy", "Roof aluminium", roof, castShadow=True)
    under = roof - [0, 0.64, 0]
    scene.strip("Grandstand soffit", "Soffit", under, castShadow=True)
    uv = np.stack(np.broadcast_arrays(u[:, None] / 4.5, [[0, 1]]), -1)
    scene.strip(
        "Canopy leading fascia", "Folded screen", np.stack([roof[:, 0], under[:, 0]], 1), uv, up=False
    )
    for j in (0, -1):
        cheek = np.stack([roof[j], under[j] - [0, 0.43, 0]], 1)
        uv_end = np.stack(np.broadcast_arrays(np.arange(4)[:, None] * 2.5, [[0, 1]]), -1)
        scene.strip("Folded roof ends", "Folded screen", cheek, uv_end, up=False)
        x = u[j] * 0.98
        for v in [-7.0, 3.0, 12.1]:
            scene.beam("End frames", "Ivory", at(x, v, 7.7), at(x, v, 18.0 + min(3, abs(v) / 4)), 0.31)
        for level in range(4):
            h = 1.0 + level * 3.23
            box("Stairwell landings", "Concrete", x, 14.4, h, 2.25, 6.9, 0.31)
            scene.beam("Stairwell stringers", "Steel", at(x, 11.2, h), at(x, 17.5, h + 3.22), 1.85, 0.18)
            scene.beam(
                "Stairwell handrails",
                "Rails",
                at(x - 1.0, 11.2, h + 1),
                at(x - 1.0, 17.5, h + 4.23),
                0.065,
            )
    for j, x in enumerate(np.linspace(-length / 2, length / 2, 25)):
        roofh = 21.45 + 1.4 * np.cos(np.pi * x / (length + 6))
        scene.beam("Canopy columns", "Ivory", at(x, 12.7, 7), at(x, 11.8, roofh - 0.75), 0.39, 0.51)
        scene.beam(
            "Cantilever ribs", "Ivory", at(x, 12, roofh - 0.91), at(x, -18.3, roofh - 0.37), 0.30, 0.40
        )
        scene.beam("Roof braces", "Steel", at(x, 12.7, 16.3), at(x, 2.1, roofh - 0.85), 0.2)
        for v in [6.6, 12.1]:
            box("Upper hospitality windows", "Glass shade", x, v, 16.1, 9.4, 0.23, 1.49, castShadow=False)
        # A staggered diamond lattice backs the upper row in the Tilke photograph.
        for row in range(3):
            for delta in [-2.6, 1.8]:
                b = x + delta + row % 2
                scene.beam(
                    "Rear mashrabiya",
                    "Ivory",
                    at(b, 13.6, 16.6 + row * 0.87),
                    at(b + 1.2, 13.6, 17.45 + row * 0.87),
                    0.11,
                    castShadow=False,
                )
                scene.beam(
                    "Rear mashrabiya",
                    "Ivory",
                    at(b + 1.2, 13.6, 17.45 + row * 0.87),
                    at(b + 2.4, 13.6, 16.6 + row * 0.87),
                    0.11,
                    castShadow=False,
                )
        if j % 2 == 0:
            box("Canopy downlights", "Signal", x, -17.4, roofh - 0.49, 0.85, 0.3, 0.10, castShadow=False)
    sign(
        scene, cells, "Grandstand name", "venue", at(8, -width / 2 - 1.86, 7.99), facade_text_right, 32, 1.48
    )
    # Distinct mapped race control footprint at the T20 end.
    p = layout.way(807928892)[:-1] * layout.scale
    c = p.mean(0)
    base = layout.ground(c)
    le = np.linalg.norm(p[1] - p[0])
    w = np.linalg.norm(p[2] - p[1])

    def ctrl(u, v, h):
        return xyz(c + t * u + r * v, base + h)

    for h, hei, mat, over in [
        (2.35, 4.8, "Concrete", 0),
        (6.45, 3.4, "Ivory", -0.5),
        (9.15, 2.0, "Glass shade", 1.3),
        (10.45, 0.55, "Ivory", 2.1),
    ]:
        scene.box("Race control " + mat, mat, ctrl(0, 0, h), t, le + over, w + over, hei)
    sign(
        scene,
        cells,
        "Control lettering",
        "control",
        ctrl(0, -w / 2 - 0.28, 6.3),
        facade_text_right,
        le * 0.88,
        1.7,
    )
    for j in np.linspace(-le / 2, le / 2, 11):
        scene.box(
            "Control glazing frames",
            "Steel",
            ctrl(j, -w / 2 - 0.7, 9.2),
            t,
            0.11,
            0.2,
            2.1,
            castShadow=False,
        )
    scene.beam("Race control aerial", "Steel", ctrl(-6, 1, 10.5), ctrl(-6, 1, 15), 0.10)
    # Paddock apron behind the main building plus low ancillary buildings on mapped footprints.
    corners = np.array(
        [
            center + t * u + r * v
            for u, v in [
                (-length * 0.68, -20),
                (length * 0.68, -20),
                (length * 0.68, 39),
                (-length * 0.68, 39),
            ]
        ]
    )
    polygon(scene, "Paddock concrete", "Concrete", corners, layout.ground(corners) - 0.06)
    # Service side of the garages and the transporter apron visible beyond the canopy.
    for j in range(32):
        u = ((j + 0.5) / 32 - 0.5) * length
        panel("Paddock shutters", "Rolled steel", u, width / 2 + 0.12, 2.35, 5.85, 4.15)
        if j % 2 == 0:
            xy = center + t * u + r * 30.5
            corners = np.array(
                [xy + t * a + r * b for a, b in [(-0.065, -5.5), (0.065, -5.5), (0.065, 5.5), (-0.065, 5.5)]]
            )
            scene.faces(
                "Paddock service bay markings",
                "White paint",
                [xyz(corners, layout.ground(corners) + 0.045)],
                castShadow=False,
            )
    for key, w in layout.ways.items():
        if w["kind"] != "yes" or int(key) == 807928892:
            continue
        p = layout.way(key)[:-1] * layout.scale
        if len(p) < 3:
            continue
        c = p.mean(0)
        t2 = unit(p[1] - p[0])
        le = np.ptp(p @ t2)
        wd = np.ptp(p @ right(t2))
        g = layout.ground(c)
        height = 6 if w["name"] == "Drag Building" else 3.8
        scene.box("Support buildings", "Ivory", xyz(c, g + height / 2), t2, le, wd, height)
        scene.box("Parapets", "Roof aluminium", xyz(c, g + height), t2, le + 0.7, wd + 0.7, 0.35)
    # Simple arrowed gantry crossing the entire grid, with an independently named light pack for the racing controller.
    s = 0
    mid = layout.pt(s, 0)
    t0 = layout.t[0]
    for d in [-10.2, 10.2]:
        scene.beam("Timing gantry supports", "Steel", layout.pt(s, d), layout.pt(s, d, 6.85), 0.49, 0.62)
    scene.beam("Timing gantry beam", "Steel", layout.pt(s, -10.4, 6.82), layout.pt(s, 10.4, 6.82), 0.82, 0.90)
    scene.box("Prop_StartLights_0", "Charcoal", mid + [0, 5.8, 0], t0, 0.54, 3.50, 0.77)
    for d in [-1.3, -0.65, 0, 0.65, 1.3]:
        scene.box("Signal hoods", "Charcoal", layout.pt(s - 0.22, d, 5.83), t0, 0.31, 0.48, 0.54)
    for s0, d in [
        (layout.apex[1] - 47, -1),
        (layout.apex[6] - 62, 1),
        (layout.apex[14] - 30, -1),
        (layout.apex[-1] - 55, 1),
    ]:
        i = layout.index(s0)
        pos = layout.pt(s0, d * (layout.wall[d][i] + 3))
        scene.box("Marshal huts", "Ivory", pos + [0, 1.3, 0], layout.t[i], 4.4, 2.8, 2.6)
        scene.box("Marshal hut glazing", "Glass shade", pos + [0, 2.05, 0], layout.t[i], 4.5, 2.87, 0.67)
        scene.box("Marshal hut roofs", "Roof aluminium", pos + [0, 2.72, 0], layout.t[i], 5.1, 3.4, 0.21)
    return count


def landmarks(scene, layout):
    def frond_section(f, crown, direction, across):
        arch = np.sin(np.pi * f)
        axis = crown + direction * f * 3.15 + [0, 1.3 * arch - 0.76 * f, 0]
        return axis, across * (0.38 * arch + 0.025)

    # A row of date palms along the drag facility and planting behind the grandstand.
    rng = np.random.default_rng(2022)
    palms = []
    line = layout.way(807928917) * layout.scale
    t = unit(line[1] - line[0])
    r = right(t)
    for d in np.arange(70, 1080, 28):
        palms.append(line[0] + t * d + r * 20)
    c, t, r, _le, w = layout.garage()
    palms += [c + t * d + r * 49 for d in np.arange(-155, 164, 18)]
    for j, xy in enumerate(palms):
        h = rng.uniform(5.5, 8.2)
        foot = xyz(xy, layout.ground(xy) - 0.18)
        crown = foot + [0.24, h, 0.14]
        scene.beam("Date palm trunks", "Date bark", foot, crown, 0.42, castShadow=False)
        for a in np.arange(10) * 2 * np.pi / 10 + rng.uniform(0, 1):
            v = np.array([np.cos(a), 0, np.sin(a)])
            per = np.array([-v[2], 0, v[0]])
            for seg in range(4):
                a0 = seg / 4
                a1 = (seg + 1) / 4

                b0, w0 = frond_section(a0, crown, v, per)
                b1, w1 = frond_section(a1, crown, v, per)
                scene.faces(
                    "Date palm crowns",
                    "Palm fronds",
                    [[b0 - w0, b1 - w1, b1 + w1, b0 + w0]],
                    castShadow=False,
                )
                if seg in (1, 2):
                    for sg in [-1, 1]:
                        scene.mesh(
                            "Date palm leaflets",
                            "Palm fronds",
                            [b0, b1, b1 + w1 * sg * 1.8 - v * 0.32 - [0, 0.20, 0]],
                            [[0, 1, 2]],
                            castShadow=False,
                        )
    # Infield calligraphy between the long straight and drag strip, with Kuwaiti flags at its ends.
    # Original strokes spelling كويت, drawn in the local orientation and laid over an irrigated bed.
    s = layout.apex[0] + 590
    i = layout.index(s)
    origin = layout.pt(s, 61)[[0, 2]]
    t = layout.t[i]
    r = layout.r[i]

    def patch(name, mat, points, raise_m=0.14):
        xy = np.array([origin + t * a + r * b for a, b in points])
        polygon(scene, name, mat, xy, layout.ground(xy) + raise_m)

    a = np.linspace(-87, 88, 40)
    w = np.clip(np.minimum(a + 87, 88 - a) * 1.3, 0.1, 11)
    xy = np.stack([origin + t * x + r * np.array([-wi, 0, wi])[:, None] for x, wi in zip(a, w)])
    scene.strip(
        "Long straight planting",
        "Irrigated turf",
        xyz(xy, layout.ground(xy) + 0.06),
        xy / 3.2,
        castShadow=False,
    )
    for d in [-65, 65]:
        for j, mat in enumerate(["Green paint", "White paint", "Kerb red"]):
            v = -5 + j * 3.35
            patch(
                "National colours " + mat,
                mat,
                [(d - 9, v), (d + 9, v), (d + 9, v + 3.32), (d - 9, v + 3.32)],
            )
        patch("Flag hoist", "Black paint", [(d - 9, -5), (d - 4, -1.8), (d - 4, 1.8), (d - 9, 5)], 0.17)
    strokes = [
        [(42, -7), (32, 0), (40, 2), (36, 5), (29, 5)],
        [(29, 5), (20, 5), (17, 3), (20, 0), (24, 1), (23, 5), (16, 9), (11, 10)],
        [(7, 0), (7, 4), (1, 5), (-8, 5), (-10, 3)],
        [(-10, 3), (-12, 5), (-23, 5), (-29, 3), (-29, -1)],
        [(-3, 8), (-2, 8)],
        [(-7, 8), (-6, 8)],
        [(-20, -2), (-19, -2)],
        [(-24, -2), (-23, -2)],
    ]
    for stroke in strokes:
        xy = np.array([origin + t * a + r * b for a, b in stroke])
        rr = right(unit(np.gradient(xy, axis=0))) * 0.83
        edges = np.stack([xy - rr, xy + rr], 1)
        scene.strip(
            "Infield lettering", "White paint", xyz(edges, layout.ground(edges) + 0.13), castShadow=False
        )
    # Red and white impact blocks front the guardrail at major braking areas.
    for n in [2, 7, 15, 18, 19, 20]:
        apex = layout.apex[n - 1]
        side = -1 if layout.curv[layout.index(apex)] > 0 else 1
        for j in range(15):
            s0 = apex + (j - 7) * 2.5
            i = layout.index(s0)
            if side == 1 and not layout.pit_clear[i]:
                continue
            p = layout.pt(s0, side * (layout.wall[side][i] + 0.5), 0.47)
            scene.box(
                "Impact barriers " + str(j // 3 % 2),
                "Safety red" if j // 3 % 2 else "Ivory",
                p,
                layout.t[i],
                2.48,
                0.85,
                0.9,
                castShadow=False,
            )
