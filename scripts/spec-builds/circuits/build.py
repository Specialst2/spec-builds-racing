"""Build lightweight circuit scenes from the accompanying ODbL venue data.

Run with the track converter's Python requirements. Output source GLBs and converter settings
go in the directory given on the command line. Run build_blender_track.py on each to add physics.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts/tracks/kuwait-motor-town"))
from geometry import Scene
from layout import interpolate_way, right, unit, xyz
from scenery import add_scenery

# Average road width (m), verge, stand seats and barrier paint. Widths and colour schemes are approximate.
STYLE = {
    "barbagallo": (12, "a79060", "416973", "a49173"),
    "chang": (14, "74824d", "305482", "c94841"),
    "grobnik": (13, "838560", "a5473e", "a74642"),
    "istanbul_park": (15, "828155", "45759b", "b33837"),
    "jeddah": (13, "a6987c", "357c77", "398681"),
    "okayama": (11, "72805a", "4c7192", "ab5346"),
    "oschersleben": (12, "7d8c51", "506280", "426893"),
    "sachsenring": (12, "70905b", "9d4441", "9d4940"),
    "spielberg": (13, "7e924e", "516ba5", "b63c34"),
    "watkins_glen": (12, "808f50", "63798c", "6aadd2"),
    "willow_springs": (12, "ab9772", "77877b", "a64737"),
}


def build(key, out):
    d = json.loads((HERE / "data" / f"{key}.json").read_text())
    venue = key.removesuffix("_short")
    catalogue = {t["id"]: t for t in json.loads((ROOT / "public/tracks/index.json").read_text())}
    official = catalogue.get(key) or {**catalogue[venue], "layout": "Short circuit"}
    width, ground, seat, accent = STYLE[venue]
    urban = key == "jeddah"
    scene = Scene()
    # One small colour scan gives the tarmac grain under any lighting tier.
    # The converter reads standard PNG and embeds a mipmapped WebP in the final GLB.
    scan = ROOT / "scripts/tracks/rwanda-official/assets/textures/scan-asphalt-track.webp"
    with Image.open(scan) as image:
        asphalt = image.convert("RGB").resize((256, 256), Image.Resampling.LANCZOS)
    scene.material("asphalt", "ffffff", texture=scene.texture("Asphalt Track", asphalt, png=True))
    for m, c in {
        "edge": "e2e1d9",
        "kerb": accent,
        "verge": ground,
        "barrier": "a6adb0",
        "wallpaint": accent,
        "roof": "626a71",
        "concrete": "b5b2a8",
        "seats": seat,
        "water": "42888b",
        "sand": "bfac82",
        "glass": "536873",
        "bark": "655a48",
        "leaf": "647e52",
        "lanes": "767675",
        "dark": "262c30",
    }.items():
        scene.material(m, c)
    route = interpolate_way(d["route"], True, 3)
    # In east/south coordinates a positive signed area is clockwise on a north-up map.
    sign = np.sum(
        route[:, 0] * np.roll(route[:, 1], -1) - route[:, 1] * np.roll(route[:, 0], -1)
    )
    if (sign > 0) != (official["direction"] == "clockwise"):
        route = route[::-1]
    pit = np.array(d["pit"])
    start = np.array(d["start"]) if d["start"] is not None else pit[len(pit) // 2]
    route = np.roll(route, -np.argmin(np.linalg.norm(route - start, axis=1)), axis=0)
    dem = np.array(d["dem"], float)
    valid = dem > -1000
    dem[~valid] = np.median(dem[valid])
    dem = gaussian_filter(dem, 1.0)

    def elev(p):
        a = (np.asarray(p) - d["demOrigin"]) / d["demSpacing"]
        return map_coordinates(
            dem, [a[..., 1].ravel(), a[..., 0].ravel()], order=1, mode="nearest"
        ).reshape(a.shape[:-1])

    base = float(elev(route[:1])[0])
    h = gaussian_filter1d(elev(route) - base, 6, mode="wrap")
    tangent = unit(np.roll(route, -1, axis=0) - np.roll(route, 1, axis=0))
    normal = right(tangent)
    ds = np.linalg.norm(np.roll(route, -1, axis=0) - route, axis=1)
    stations = np.r_[0, np.cumsum(ds)[:-1]]
    length = ds.sum()
    k = np.sum(
        (np.roll(tangent, -1, axis=0) - np.roll(tangent, 1, axis=0)) * normal, axis=1
    ) / (2 * np.maximum(ds, 1))
    tree = cKDTree(route)

    def points(offset, up=0):
        return xyz(
            route + np.broadcast_to(offset, len(route))[:, None] * normal, h + up
        )

    def strip(name, material, left, rightoff, up=0, mask=None):
        q = np.stack([points(left, up), points(rightoff, up)], axis=1)
        uv = np.stack(
            [
                np.column_stack([stations / 5, np.zeros(len(q))]),
                np.column_stack([stations / 5, np.ones(len(q))]),
            ],
            axis=1,
        )
        if name == "Road":
            uv = q[..., [0, 2]] / 5
        scene.strip(
            name,
            material,
            np.concatenate([q, q[:1]]),
            np.concatenate([uv, uv[:1]]),
            mask,
        )

    half = width / 2
    strip("Road", "asphalt", -half, half)
    for s in [-1, 1]:
        strip(
            "Road edge " + str(s), "edge", s * (half - 0.23), s * (half - 0.07), 0.022
        )
        corner = s * k > 0.0028
        strip("Kerb white " + str(s), "edge", s * half, s * (half + 1), 0.035, corner)
        strip(
            "Kerb colour " + str(s),
            "kerb",
            s * half,
            s * (half + 1),
            0.055,
            corner & ((stations // 5) % 2 == 0),
        )
    # Keep greenery and barriers out of tight hairpins and mapped pit entries.
    candidates = tree.query_ball_point(route, 50)
    separation = np.full(len(route), 90.0)
    for i, near in enumerate(candidates):
        delta = abs(stations[near] - stations[i])
        far = np.array(near)[np.minimum(delta, length - delta) > 80]
        if len(far):
            separation[i] = np.linalg.norm(route[far] - route[i], axis=1).min()
    gap = np.clip(separation * 0.42, half + 1.3, half + (3 if urban else 13))
    pit = interpolate_way(pit, False, 4)
    pidx = tree.query(pit)[1]
    advance = (stations[pidx[-1]] - stations[pidx[0]]) % length
    if advance > length / 2:
        pit = pit[::-1]
    pidx = tree.query(pit)[1]
    # Extend the open pit path to the track where OSM splits an entry or exit into another way.
    entry = (pidx[0] - 12) % len(route)
    end = (pidx[-1] + 12) % len(route)
    pit = np.vstack([route[entry], pit, route[end]])
    pit = pit[np.r_[True, np.linalg.norm(np.diff(pit, axis=0), axis=1) > 0.2]]
    pt = unit(np.gradient(pit, axis=0))
    pn = right(pt)
    ph = elev(pit) - base
    pit3 = xyz(pit, ph)
    scene.strip(
        "Pitlane",
        "asphalt",
        np.stack(
            [xyz(pit - 3.8 * pn, ph + 0.015), xyz(pit + 3.8 * pn, ph + 0.015)], axis=1
        ),
        uv=np.stack([pit - 3.8 * pn, pit + 3.8 * pn], axis=1) / 5,
    )
    pit_tree = cKDTree(pit)
    openings = []
    for side in [-1, 1]:
        barrier = points(side * gap)
        keep = pit_tree.query(barrier[:, [0, 2]])[0] > 7
        # Reproduce each visible pit opening in the barrier collider. During a missing
        # ray hit the generic converter can otherwise fabricate a wall on a nearby lane.
        edges = np.diff(np.r_[False, ~keep, False].astype(int))
        for first, after in zip(
            np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
        ):
            start_m = max(0, float(stations[first]) - 5)
            end_m = min(float(length), float(stations[after - 1]) + 7)
            openings.append(
                [round(start_m, 2), round(end_m, 2), "L" if side == -1 else "R"]
            )
        # Wide grass shoulders only where the next section of circuit is clear.
        strip(
            "Grass verge " + str(side),
            "verge",
            side * half,
            side * np.minimum(separation * 0.45, gap + 10),
            -0.09,
        )

        for label, material, low, high in [
            ("Wall", "barrier", -0.18, 1.05),
            ("Barrier stripe", "wallpaint", 0.65, 0.9),
        ]:
            q = np.stack([barrier + [0, low, 0], barrier + [0, high, 0]], axis=1)
            scene.strip(
                f"{label} {side}",
                material,
                np.concatenate([q, q[:1]]),
                mask=keep,
                up=False,
            )
    # A coarse terrain grid follows the survey tile. Lower it under the drivable ribbons.
    lo = route.min(0) - 450
    hi = route.max(0) + 450
    xx, zz = np.meshgrid(
        np.arange(lo[0], hi[0] + 40, 40), np.arange(lo[1], hi[1] + 40, 40)
    )
    landscape = np.stack([xx, zz], axis=-1)
    nearest = tree.query(landscape.reshape(-1, 2))[1].reshape(xx.shape)
    soil = np.minimum(
        elev(landscape) - base - 1.5,
        h[nearest]
        + np.maximum(0, np.hypot(xx - route[nearest, 0], zz - route[nearest, 1]) - 35)
        * 0.11
        - 1.4,
    )
    # Bake broad ground variation into the existing terrain vertices.
    tone = 0.89 + 0.06 * np.sin(xx / 65 + zz / 93) + 0.05 * np.cos(zz / 47 - xx / 73)
    scene.strip("Terrain", "verge", xyz(landscape, soil), color=np.repeat(tone[..., None], 3, axis=-1))

    def ground(p):
        shape = p.shape[:-1]
        return map_coordinates(
            soil,
            [((p[..., 1] - lo[1]) / 40).ravel(), ((p[..., 0] - lo[0]) / 40).ravel()],
            order=1,
            mode="nearest",
        ).reshape(shape)

    add_scenery(scene, d, tree, ground, (lo, hi), half, venue)
    # Building footprints stay in the places mapped by OSM. Heights without map tags are estimates.
    for wid, poly, height, stand in d["buildings"]:
        p = np.asarray(poly)
        if len(p) < 3 or len(p) > 160:
            continue
        center = p.mean(0)
        dist = tree.query(center)[0]
        if dist > 420 or tree.query(p)[0].min() < half + 1:
            continue
        nxt = np.roll(p, -1, axis=0)
        area = abs(np.sum(p[:, 0] * nxt[:, 1] - p[:, 1] * nxt[:, 0])) * 0.5
        if area < 28:
            continue
        bottom = float(elev(center) - base) - 1.5
        top = bottom + (
            min(height, 80)
            if height > 1
            else np.clip(np.sqrt(area) * 0.25, 4, urban * 22 + 13)
        )
        low = xyz(p, bottom)
        high = xyz(p, top)
        walls = np.stack(
            [low, np.roll(low, -1, axis=0), np.roll(high, -1, axis=0), high], axis=1
        )
        scene.faces("Venue walls", "concrete", walls)
        # A facade band and stepped seating give mapped pit buildings and stands depth at driving distance.
        if area > 200:
            band = np.stack(
                [
                    xyz(p, top - 1.8),
                    xyz(nxt, top - 1.8),
                    xyz(nxt, top - 0.65),
                    xyz(p, top - 0.65),
                ],
                axis=1,
            )
            band[:, :, [0, 2]] += (band[:, :, [0, 2]] - center) * 0.001
            scene.faces(
                "Grandstand trim" if stand else "Pit windows",
                "seats" if stand else "glass",
                band,
            )
            if stand:
                for level in range(1, 5):
                    shelf = center + (p - center) * (1 + 0.025 * level)
                    q = xyz(shelf, top - level * 0.75)
                    scene.faces(
                        "Seating tiers",
                        "seats",
                        np.stack(
                            [
                                q,
                                np.roll(q, -1, axis=0),
                                xyz(
                                    np.roll(shelf, -1, axis=0),
                                    top - level * 0.75 + 0.32,
                                ),
                                xyz(shelf, top - level * 0.75 + 0.32),
                            ],
                            axis=1,
                        ),
                    )
        # Flat roof triangulated inside its actual footprint, including concave outlines.
        from scipy.spatial import Delaunay, QhullError

        try:
            triangles = Delaunay(p).simplices
        except QhullError:
            continue
        probes = p[triangles].mean(1)
        inside = np.zeros(len(probes), bool)
        for a, b in zip(p, nxt):
            if abs(b[1] - a[1]) < 1e-8:
                continue
            inside ^= ((a[1] > probes[:, 1]) != (b[1] > probes[:, 1])) & (
                probes[:, 0]
                < (b[0] - a[0]) * (probes[:, 1] - a[1]) / (b[1] - a[1]) + a[0]
            )
        scene.mesh(
            "Venue roofs", "seats" if stand else "roof", high, triangles[inside, ::-1]
        )
    # Mark the grid, timing line and gantry together so the visual start matches timing.
    for row in range(2):
        for col in range(12):
            if (row + col) % 2:
                continue
            scene.box(
                "Finish checks",
                "edge",
                points(-half + (col + 0.5) * width / 12, 0.038)[0]
                + xyz(tangent[0], 0) * row * 0.65,
                tangent[0],
                0.64,
                width / 12,
                0.02,
            )
    for i in range(20):
        j = int(np.argmin(abs(stations - (length - 7 - i * 8))))
        lateral = 2.7 if i % 2 else -2.7
        scene.box(
            "Grid paint", "edge", points(lateral, 0.035)[j], tangent[j], 0.15, 2.4, 0.02
        )
    for side in [-1, 1]:
        scene.box(
            "Gantry posts",
            "concrete",
            points(side * (half + 1.4), 3)[0],
            tangent[0],
            0.4,
            0.4,
            6,
        )
    scene.box(
        "Start gantry", "dark", points(0, 6)[0], tangent[0], 0.65, width + 3, 0.55
    )
    for i in np.flatnonzero((abs(k) > 0.008) & (abs(np.roll(k, 1)) <= 0.008)):
        j = (i - 25) % len(route)
        side = -np.sign(k[i])
        pos = points(side * (gap + 0.6), 1.3)[j]
        scene.box("Approach panels", "edge", pos, tangent[j], 0.14, 1.5, 0.85)
    out.mkdir(parents=True, exist_ok=True)
    tid = "sb_" + key
    scene.write(
        out / (tid + ".glb"),
        lines=[("Track_Centreline", points(0), True), ("Track_PitLane", pit3, False)],
        start=(points(0)[0], tangent[0]),
        asset={
            "version": "2.0",
            "generator": "Spec Builds circuit builder",
            "copyright": "Spec Builds; © OpenStreetMap contributors; Mapzen terrain contributors",
        },
    )
    cfg = {k: official[k] for k in ["name", "layout", "country", "city", "direction"]}
    cfg.update(
        credit={
            "title": official["name"] + " · Spec Builds edition",
            "author": "Spec Builds · © OpenStreetMap contributors",
            "url": "https://www.openstreetmap.org/way/" + str(abs(d["osmWays"][0])),
            "license": "ODbL 1.0 map data; original scene",
            "licenseUrl": "https://www.openstreetmap.org/copyright",
            "note": "Independent reconstruction. Road widths, banking, structures and timing points are approximate.",
        },
        baseAltitudeM=round(base),
        description="Spec Builds reconstruction from mapped geometry and terrain.",
        pitboxes=20,
        fixedWidthM=width,
        recentre=False,
        refineEdges=False,
        openWalls=True,
        openWallsAt=openings,
        wallCapM=half + 16,
        scanKerbs=True,
        modelledKerbs=True,
        type=official.get("type", "permanent"),
        solarSite={
            "latitudeDeg": d["origin"][1],
            "longitudeDeg": d["origin"][0],
            "northAzimuthDeg": 180,
        },
    )
    if key == "watkins_glen_short":
        # The Formula line needs clearance through the Inner Loop at full grip.
        cfg["lineMarginM"] = 2.0
    (out / (tid + ".json")).write_text(json.dumps(cfg, indent=2))
    # Scalable course preview composited over mapped venue footprints, rendered once at build time.
    target = ROOT / "public/tracks" / tid
    target.mkdir(exist_ok=True)
    for width_px in [960, 1600]:
        img = Image.new("RGB", (width_px, width_px * 9 // 16), "#19252b")
        pen = ImageDraw.Draw(img)
        scale = min(
            img.width * 0.80 / np.ptp(route[:, 0]),
            img.height * 0.78 / np.ptp(route[:, 1]),
        )

        def to_pixels(p, scale=scale, offset=(img.width / 2, img.height / 2)):
            return [
                tuple(a)
                for a in (np.asarray(p) - (route.max(0) + route.min(0)) / 2) * scale
                + offset
            ]

        for rd in d["roads"]:
            pen.line(to_pixels(rd), fill="#38464a", width=2)
        for _, poly, __, ___ in d["buildings"]:
            pen.polygon(to_pixels(poly), fill="#344248")
        q = to_pixels(route)
        pen.line(
            q + [q[0]], fill="#081113", width=max(4, width_px // 100), joint="curve"
        )
        pen.line(
            q + [q[0]], fill="#c8d7bd", width=max(2, width_px // 200), joint="curve"
        )
        x, y = q[0]
        rad = width_px // 150
        pen.ellipse((x - rad, y - rad, x + rad, y + rad), fill="#f49f55")
        img.save(target / f"hero-{width_px}.webp", quality=84)


if __name__ == "__main__":
    for k in sys.argv[2:] or sorted(path.stem for path in (HERE / "data").glob("*.json")):
        build(k, Path(sys.argv[1]))
