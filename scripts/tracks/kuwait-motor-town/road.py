"""Driveable road, kerbs, runoff fans, guardrails, marshal lighting and pit lane."""

import numpy as np
from layout import LENGTH, xyz
from materials import sign


def roadwork(scene, layout, cells):
    s = np.r_[layout.s, LENGTH]
    idx = np.arange(len(s)) % len(layout.s)
    hw = layout.half[idx]

    def strip(name, mat, edges, up=0, mask=None, uvscale=4, **extras):
        lat = np.stack(np.broadcast_arrays(*[np.broadcast_to(e, s.shape) for e in edges]), axis=1)
        elev = np.broadcast_to(up, lat.shape) if np.ndim(up) != 1 else up[:, None]
        p = layout.pt(s[:, None], lat, elev)
        uv = np.stack(np.broadcast_arrays(s[:, None] / uvscale, lat / uvscale), -1)
        scene.strip(name, mat, p, uv, mask, **extras)

    def paint_point(station, fraction, inner, outer):
        start = np.interp(station % LENGTH, s, inner)
        end = np.interp(station % LENGTH, s, outer)
        return layout.pt(station, start * (1 - fraction) + end * fraction, 0.026)

    strip("Track_Asphalt_Road", "Asphalt", [-hw, 0, hw], surface="road", keepShape=True, castShadow=False)
    strip("Track_Collider_Road", "Asphalt", [-hw, 0, hw], up=-0.009, collider="road", hidden=True)
    lights = []
    for side, letter in [(-1, "Left"), (1, "Right")]:
        k = layout.kerbs[side][idx]
        painted = layout.runoffs[side][idx]
        wall = layout.wall[side][idx]
        kerbmask = (k[:-1] + k[1:]) > 0.15
        shoulder = side * (hw + 1.3 * k)
        strip(
            "Track_Runoff_" + letter,
            "Apron",
            [side * hw, side * (hw + painted)],
            surface="runoff",
            keepShape=True,
            castShadow=False,
        )
        strip(
            "Ground_Gravel_" + letter,
            "Aggregate",
            [side * (hw + painted), side * (wall + 1.4)],
            surface="gravel",
            keepShape=True,
            castShadow=False,
        )
        strip(
            "Track_Edge_" + letter,
            "White paint",
            [side * (hw - 0.17), side * (hw - 0.015)],
            0.012,
            decal=True,
        )
        # Physical 32 mm crown, feathered at kerb ends. Alternate two-metre blocks.
        kerbed = [side * (hw + v * k) for v in [-0.12, 0.08, 0.45, 0.94, 1.35]]
        h = k[:, None] * np.array([0.012, 0.021, 0.034, 0.029, 0.010])
        for phase, mat in enumerate(["Kerb red", "Kerb white"]):
            strip(
                "Track_Kerb_" + letter + str(phase),
                mat,
                kerbed,
                h,
                kerbmask & ((idx[:-1] % 2) == phase),
                surface="kerb",
                keepShape=True,
                castShadow=False,
            )
        strip(
            "Track_EscapeGreen_" + letter,
            "Green paint",
            [shoulder, shoulder + side * 0.94],
            0.014,
            decal=True,
        )
        # The wedges change motif on the pit straight: salmon fans on a dark blue field.
        pit = layout.window(s, LENGTH - 95, layout.apex[0] - 90, 32)
        navy = (pit[:-1] > 0.5) & (side == -1)
        wide = (painted[:-1] > 7) & ~navy
        outer = side * (hw + painted - 0.24)
        inner = shoulder + side * 1.1
        strip("Paint_PitStraight_" + letter, "Apron navy", [inner, outer], 0.018, navy, decal=True)
        for mask, nm, period in [(wide, "Circuit", 37), (navy, "Straight", 65)]:
            for start in np.arange(0, LENGTH, period):
                i = layout.index(start + period / 2)
                if not mask[i]:
                    continue
                # Tapered blades with a common focal point, as in the venue aerial.
                for f0, f1 in [(0, 0.15), (0.27, 0.43), (0.59, 0.74)]:
                    pts = [
                        paint_point(start + period * f0, 0.98, inner, outer),
                        paint_point(start + period * f1, 0.98, inner, outer),
                        paint_point(start + 0.78 * period, 0.035, inner, outer),
                    ]
                    mat = "Apron coral" if nm == "Straight" or f0 != 0.27 else "Apron ochre"
                    scene.mesh(
                        "Paint_" + nm + mat,
                        mat,
                        pts,
                        [[0, 1, 2]],
                        np.array(pts)[:, [0, 2]] / 3.5,
                        decal=True,
                    )
        # Armco on the outer edge. Mouths remain clear along the pit route.
        valid = np.ones(len(layout.s), bool) if side == -1 else layout.pit_clear
        # An inside offset must stay smaller than the radius of the bend.
        lane = side * wall
        base = layout.pt(s, lane)
        vert = np.array([0, 1, 0])
        scene.strip(
            "Track_Collider_Wall_" + letter,
            "Concrete",
            np.stack([base - vert * 0.38, base + vert * 1.0], 1),
            mask=valid,
            up=False,
            collider="wall",
            hidden=True,
            side=letter.lower(),
        )
        # Corrugated guardrail cross-section in a single draw per side.
        profile = [(0, 0.18), (-0.12, 0.31), (0, 0.44), (-0.12, 0.57), (0, 0.70), (-0.1, 0.81)]
        rail = np.stack([layout.pt(s, lane + side * off, h) for off, h in profile], axis=1)
        scene.strip("Barrier_" + letter, "Rails", rail, mask=valid, up=False, castShadow=False)
        # Safety fence with a leaning catch top and support posts. Split wire runs for distance culling.
        for tile in range(8):
            chunk = valid & (np.floor(layout.s / (LENGTH / 8)) == tile)
            if not chunk.any():
                continue
            p = np.stack(
                [
                    layout.pt(s, lane + side * 0.55, 0.20),
                    layout.pt(s, lane + side * 0.55, 3.25),
                    layout.pt(s, lane + side * 0.14, 3.85),
                ],
                1,
            )
            uv = np.stack(np.broadcast_arrays(s[:, None] / 1.35, np.array([[0, 2.26, 2.79]])), -1)
            ids = np.flatnonzero(chunk)
            lo, hi = ids[0], ids[-1] + 2
            scene.strip(
                f"Fence_{letter}_{tile}",
                "Catch fence",
                p[lo:hi],
                uv[lo:hi],
                chunk[lo : hi - 1],
                False,
                castShadow=False,
            )
        for station in np.arange(0, LENGTH, 7.2):
            i = layout.index(station)
            if not valid[i]:
                continue
            offset = side * (layout.wall[side][i] + 0.57)
            scene.beam(
                "FencePosts_" + letter,
                "Steel",
                layout.pt(station, offset),
                layout.pt(station, offset, 3.37),
                0.10,
                castShadow=False,
            )
        for n, apex in enumerate(layout.apex, 1):
            i = layout.index(apex)
            if n not in (2, 5, 7, 12, 15, 18, 19, 20) or np.sign(layout.curv[i]) == side:
                continue
            for metres in [150, 100, 50]:
                station = apex - metres - 18
                j = layout.index(station)
                d = side * (layout.half[j] + layout.runoffs[side][j] + 0.7)
                p = layout.pt(station, d, 1.55)
                t = layout.t[j]
                scene.box("Board backs", "Charcoal", p, t, 0.12, 2.2, 1.27, castShadow=False)
                sign(
                    scene,
                    cells,
                    "Distance boards",
                    str(metres),
                    p - xyz(t, 0) * 0.073,
                    layout.r[j],
                    2.13,
                    1.18,
                )
                for post in [-0.68, 0.68]:
                    scene.beam(
                        "Board legs",
                        "Steel",
                        layout.pt(station, d + post),
                        layout.pt(station, d + post, 1.1),
                        0.075,
                        castShadow=False,
                    )
    for station in np.arange(30, LENGTH, 79):
        side = (
            -1
            if station < layout.pit_exit_s or station > layout.apex[-1]
            else (1 if int(station / 79) % 2 else -1)
        )
        i = layout.index(station)
        d = side * (layout.wall[side][i] + 2.9)
        foot = layout.pt(station, d)
        toward = -side * layout.r[i]
        # The renderer instances the masts and light pools from the same positions.
        lights.append(np.round([*foot, 15.45, *toward], 4).tolist())
    return lights


def pits(scene, layout, cells):
    m = layout.pit_dist
    p, _t, r = layout.pit_frame(m)
    dist = layout.tree.query(p)[0]
    # The fast lane includes the approach to T20 and a long exit taper after T1. Only the garage section is speed limited.
    center, gt, _, length, _ = layout.garage()
    pitmid = m[layout.pit_tree.query(center)[1]]
    start, end = pitmid - 213, pitmid + 213
    plateau = np.clip(np.minimum((m - start + 22) / 26, (end + 22 - m) / 26), 0, 1)
    widths = (-4.0 - np.zeros_like(m), 4.0 + plateau * 10.7)

    def surf(offset, up=0):
        xy = p + r * np.broadcast_to(offset, m.shape)[:, None]
        sub = layout.tree.query(xy)[0]
        # Main road wins where the two surfaces meet; paint fades at the mouth.
        return xyz(xy, layout.ground(xy) + np.clip((sub - 8) / 4, 0, 1) * 0.055 - 0.018 + up)

    uv = np.stack(np.broadcast_arrays(m[:, None] / 4, np.stack(widths, 1) / 4), -1)
    scene.strip(
        "Track_Pitlane",
        "Pit paving",
        np.stack([surf(widths[0]), surf(widths[1])], 1),
        uv,
        surface="pitlane",
        keepShape=True,
        castShadow=False,
    )
    separate = dist[:-1] > 11.8
    for offset, n, mat in [(-3.8, "Pit edge", "White paint"), (2.2, "Fast lane divider", "White paint")]:
        scene.strip(
            n,
            mat,
            np.stack([surf(offset, 0.023), surf(offset + 0.14, 0.023)], 1),
            mask=separate,
            castShadow=False,
            decal=True,
        )
    for station, text in [(start, "pit entry"), (end, "pit exit")]:
        edge_points = []
        for advance in [-0.15, 0.15]:
            xy, forward, outward = layout.pit_frame(station + advance)
            edges = xy + outward * np.array([[-3.95], [3.95]])
            edge_points.append(xyz(edges, layout.ground(edges) + 0.075))
        scene.strip("Pit timing stripes", "White paint", np.array(edge_points), decal=True)
        xy, forward, outward = layout.pit_frame(station)
        foot = xy + outward * 5.2
        base = xyz(foot, layout.ground(foot))
        scene.beam("Pit sign poles", "Steel", base, base + [0, 1.9, 0], 0.09, castShadow=False)
        board = base + [0, 1.9, 0]
        scene.box("Pit sign backs", "Charcoal", board, forward, 0.12, 1.64, 0.98, castShadow=False)
        sign(scene, cells, "Pit speed boards", text, board - xyz(forward, 0) * 0.067, outward, 1.57, 0.91)
    # A concrete pit wall lives between the fast lane and track. Profile and collision share the front face.
    pm = np.flatnonzero((m >= start - 12) & (m <= end + 26))
    a = surf(-4.4)[pm]
    b = surf(-4.96)[pm]
    v = np.array([0, 1.1, 0])
    scene.strip("Pit wall concrete", "Concrete", np.stack([a, a + v, b + v, b], 1), up=False)
    scene.strip(
        "Track_Collider_Wall_Pit",
        "Concrete",
        np.stack([b - [0, 0.3, 0], b + v], 1),
        up=False,
        collider="wall",
        hidden=True,
    )
    mesh = np.stack([a + v, a + [0, 2.45, 0]], 1)
    uv = np.stack(np.broadcast_arrays(m[pm, None] / 1.65, [[0, 0.86]]), -1)
    scene.strip("Pit lane fence", "Catch fence", mesh, uv, up=False, castShadow=False)
    for foot in a[::2]:
        scene.beam("Pit fence uprights", "Steel", foot + v, foot + [0, 2.5, 0], 0.095, castShadow=False)
    # Outer containment follows the detached approaches. The inner wall protects the working apron.
    outer = (dist[:-1] > 12) & ((m[:-1] < start - 16) | (m[:-1] > end + 30))
    barrier = surf(6.9)
    v = np.array([0, 0.85, 0])
    scene.strip(
        "Outer pit barrier",
        "Rails",
        np.stack([barrier, barrier + v, barrier + v + xyz(r * 0.3, 0)], 1),
        mask=outer,
        up=False,
        castShadow=False,
    )
    scene.strip(
        "Track_Collider_Wall_PitOuter",
        "Concrete",
        np.stack([barrier - [0, 0.3, 0], barrier + v], 1),
        mask=outer,
        up=False,
        collider="wall",
        hidden=True,
    )
    boxes = []
    for i in range(32):
        face = center + gt * ((i + 0.5) / 32 - 0.5) * length
        mi = m[layout.pit_tree.query(face)[1]]
        xy, fw, out = layout.pit_frame(mi)
        box = xy + out * 8.0
        boxes.append(np.round([*xyz(box, layout.ground(box) + 0.015), np.arctan2(fw[0], fw[1])], 4).tolist())
        a = xyz(box, layout.ground(box) + 0.028)
        for dr in [-1.0, 1.0]:
            scene.box(
                "Pit box paint",
                "Apron ochre",
                a + xyz(out * dr * 1.55, 0),
                fw,
                4.8,
                0.13,
                0.01,
                decal=True,
            )
    return {
        "v": 2,
        "entryS": round(float(layout.pit_entry_s - 45), 2),
        "exitS": round(float(layout.pit_exit_s + 45), 2),
        "widthM": 8.2,
        "centerline": np.round(xyz(p, layout.ground(p)), 3).tolist(),
        "limitStartM": round(start, 2),
        "limitEndM": round(end, 2),
        "limitKmh": 60,
        "boxes": boxes,
    }
