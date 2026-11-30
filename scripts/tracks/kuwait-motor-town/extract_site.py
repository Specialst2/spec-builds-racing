"""Extract a redistributable venue subset from an OSM API .osm and Mapzen N28E048.hgt.gz."""

import gzip
import json
import sys
from pathlib import Path
from xml.etree import ElementTree

import numpy as np

OUT = Path(__file__).resolve().parents[3] / "public/tracks/kuwait_motor_town/site.json"
# WGS84 metres per degree at this site, x east and z south.
LON, LAT, EAST, NORTH = 48.140, 28.925, 97501.6, 110835.0


def extract(osm, hgt):
    root = ElementTree.parse(osm)
    nodes = {
        n.get("id"): [
            round((float(n.get("lon")) - LON) * EAST, 2),
            round((LAT - float(n.get("lat"))) * NORTH, 2),
        ]
        for n in root.findall("node")
    }
    ways = {}
    for way in root.findall("way"):
        tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
        points = [nodes[n.get("ref")] for n in way.findall("nd")]
        x, z = np.mean(points, axis=0)
        if not (-800 < x < 930 and -1520 < z < 1400):
            continue
        if (
            tags.get("highway") not in ("raceway", "service")
            and not tags.get("building")
            and tags.get("amenity") != "parking"
        ):
            continue
        ways[way.get("id")] = {
            "kind": tags.get("building") or tags.get("amenity") or tags.get("highway"),
            "sport": tags.get("sport", ""),
            "name": tags.get("name", ""),
            "version": int(way.get("version")),
            "xz": points,
        }
    # Preserve the un-smoothed, native one-arc-second grid in the working area.
    with gzip.open(hgt, "rb") as tile:
        heights = np.frombuffer(tile.read(), ">i2").reshape(3601, 3601)
    row, col = 193, 444
    grid = heights[row:325, col:584]
    data = {
        "attribution": "© OpenStreetMap contributors, ODbL 1.0",
        "elevationSource": "Mapzen / USGS SRTM",
        "originLonLat": [LON, LAT],
        "metresPerDegree": [EAST, NORTH],
        "ways": ways,
        "elevation": {
            "nwLonLat": [48 + col / 3600, 29 - row / 3600],
            "stepDegrees": 1 / 3600,
            "metres": grid.tolist(),
        },
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    extract(*sys.argv[1:])
