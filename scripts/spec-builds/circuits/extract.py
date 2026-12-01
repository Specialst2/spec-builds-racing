"""Extract attributed racing routes, venue footprints and terrain from OSM XML and Skadi HGT tiles.

Usage: python extract.py /path/to/downloads. Input names match the course keys, except Istanbul (istanbul.osm).
Way IDs are in loop order. Signed IDs reverse the OSM way. The pit way identifies the main pit straight.
"""

import gzip
import json
import math
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

HERE = Path(__file__).resolve().parent
ROUTES = {
    "chang": ([400713789], 677379784),
    "willow_springs": ([10440074], 10427399),
    "grobnik": ([92343890], 92343850),
    "barbagallo": ([44192005, 44192080], 387159184),
    "barbagallo_short": ([44192005, 44192118], 387159184),
    "okayama": ([177330893], 267173063),
    "sachsenring": ([31321783], 34402861),
    "istanbul_park": ([179048507], 295742111),
    "spielberg": (
        [
            822592410,
            822592403,
            822592404,
            347958266,
            822592398,
            822592399,
            822592400,
            822592401,
            822592402,
            822592405,
            822592406,
            822592407,
            822592408,
            822592409,
        ],
        289111668,
    ),
    "jeddah": (
        [
            1359884760,
            1359884759,
            1359884758,
            1359884756,
            1359884762,
            1007989410,
            1359884757,
            1257884699,
            1359884761,
        ],
        1121870473,
    ),
    "watkins_glen": (
        [
            428026652,
            293208056,
            50262689,
            409834185,
            293208072,
            293208069,
            293208073,
            293208066,
            293208071,
            293208068,
            293208070,
            293208065,
            293208075,
            293208067,
            20163576,
            293208063,
            293208062,
            293208064,
            293208074,
        ],
        20164027,
    ),
    "watkins_glen_short": (
        [428026652, 293208056, 293208060, 293208070, 293208065, 293208075,
         293208067, 20163576, 293208063, 293208062, 293208064, 293208074],
        20164027,
    ),
    "oschersleben": (
        [
            -300009193,
            -89251023,
            -299890017,
            -299890025,
            -299890030,
            -299890024,
            -299890015,
            -300009191,
        ],
        89254337,
    ),
}


def tags(el):
    return {tag.get("k"): tag.get("v") for tag in el.findall("tag")}


def extract(key, source):
    ids, pit_id = ROUTES[key]
    venue = "istanbul" if key == "istanbul_park" else key.removesuffix("_short")
    osm = ET.parse(source / (venue + ".osm"))
    nodes = {
        n.get("id"): (float(n.get("lon")), float(n.get("lat")))
        for n in osm.findall("node")
    }
    ways = {int(w.get("id")): w for w in osm.findall("way")}

    def coords(i):
        points = [nodes[n.get("ref")] for n in ways[abs(i)].findall("nd")]
        return points if i > 0 else points[::-1]

    points = coords(ids[0])
    for i in ids[1:]:
        part = coords(i)
        assert points[-1] == part[0], (key, i)
        points.extend(part[1:])
    assert points[-1] == points[0], key
    ll = np.asarray(points)
    origin = ll.mean(axis=0)
    metres = np.array([111320 * math.cos(math.radians(origin[1])), -111132])

    def xy(p):
        return np.round((np.array(p) - origin) * metres, 2).tolist()

    buildings = []
    roads = []
    land = []
    trees = [
        xy(nodes[n.get("id")])
        for n in osm.findall("node")
        if tags(n).get("natural") == "tree"
    ]
    for i, w in ways.items():
        t = tags(w)
        cover = t.get("natural") or t.get("landuse") or t.get("amenity")
        if cover in (
            "wood",
            "forest",
            "water",
            "parking",
            "sand",
            "beach",
            "coastline",
        ):
            land.append([cover, xy(coords(i))])
        if (
            t.get("building")
            or t.get("leisure") == "grandstand"
            or t.get("building:part") == "grandstand"
        ):
            poly = coords(i)
            if len(poly) < 4 or poly[0] != poly[-1]:
                continue
            try:
                height = float(t.get("height", "").split(" ")[0])
            except ValueError:
                height = 0
            stand = "grandstand" in t.values() or "tribun" in t.get("name", "").lower()
            buildings.append([i, xy(poly[:-1]), height, stand])
        elif (
            t.get("highway") in ("service", "tertiary", "residential")
            and len(w.findall("nd")) > 1
        ):
            roads.append(xy(coords(i)))
    left, bottom = np.min(ll, axis=0) - [0.004, 0.003]
    right, top = np.max(ll, axis=0) + [0.004, 0.003]
    lon, lat = np.floor(origin).astype(int)
    tile = f"{'N' if lat >= 0 else 'S'}{abs(lat):02}{'E' if lon >= 0 else 'W'}{abs(lon):03}"
    raw = np.frombuffer(gzip.decompress((source / (tile + ".gz")).read_bytes()), ">i2")
    n = math.isqrt(len(raw))
    dem = raw.reshape(n, n)
    row = max(0, int((lat + 1 - top) * (n - 1)))
    col = max(0, int((left - lon) * (n - 1)))
    grid = dem[
        row : min(n, int((lat + 1 - bottom) * (n - 1)) + 2),
        col : min(n, int((right - lon) * (n - 1)) + 2),
    ]
    start = next(
        (
            xy(nodes[n.get("id")])
            for n in osm.findall("node")
            if tags(n).get("raceway") in ("start-finish", "start_finish")
        ),
        None,
    )
    return {
        "attribution": "© OpenStreetMap contributors, ODbL 1.0. Terrain: Mapzen Terrain Tiles, attribution in NOTICE.txt.",
        "osmWays": ids,
        "pitWay": pit_id,
        "sourceVersions": {
            str(abs(i)): ways[abs(i)].get("version") for i in ids + [pit_id]
        },
        "origin": origin.tolist(),
        "metresPerDegree": metres.tolist(),
        "route": xy(points),
        "pit": xy(coords(pit_id)),
        "start": start,
        "buildings": buildings,
        "roads": roads,
        "land": land,
        "trees": trees,
        "tile": tile,
        "demOrigin": xy([lon + col / (n - 1), lat + 1 - row / (n - 1)]),
        "demSpacing": (abs(metres) / (n - 1)).tolist(),
        "dem": grid.tolist(),
    }


if __name__ == "__main__":
    for course in sys.argv[2:] or ROUTES:
        result = extract(course, Path(sys.argv[1]))
        (HERE / "data" / f"{course}.json").write_text(
            json.dumps(result, separators=(",", ":")) + "\n"
        )
