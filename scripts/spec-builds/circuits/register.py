"""Publish the generated layouts and their editable geographic data in the simulator catalogue."""

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TRACKS = ROOT / "public/tracks"
notice = """Spec Builds circuit reconstruction

Roads and building footprints © OpenStreetMap contributors. The adapted geographic database is distributed under the Open Database License 1.0. The editable subset, with way IDs and versions, is in site.json beside this notice.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/

Terrain from Mapzen Terrain Tiles / Tilezen, smoothed and resampled for driving. Global SRTM and GMTED2010 and US 3DEP courtesy of USGS. European terrain includes EU-DEM, produced using Copernicus data and information funded by the European Union. Austrian terrain © offene Daten Österreichs, Digitales Geländemodell Österreich. Australian terrain © Commonwealth of Australia (Geoscience Australia) 2017. Global ETOPO1 courtesy of NOAA.
https://github.com/tilezen/joerd/blob/master/docs/attribution.md
Austria DGM: https://creativecommons.org/licenses/by/3.0/at/
Australia: https://creativecommons.org/licenses/by/4.0/

Textured layouts use the Asphalt Track photograph by Dimitrios Savva (Poly Haven), resized and tiled under CC0.
https://polyhaven.com/a/asphalt_track

Independent scene, racing lines and previews by Spec Builds, distributed under the repository licence, subject to the geographic data terms above. Track width, surface boundaries, structures, runoffs, pit connections, grid and timing positions are estimates. Terrain data do not resolve local camber or kerb profiles. This edition is unaffiliated with the venues.
"""

index_file = TRACKS / "index.json"
index = json.loads(index_file.read_text())
ids = (
    sys.argv[1:]
    or json.loads((ROOT / "src/lib/spec-builds/expansion.json").read_text())["tracks"]
)
for track_id in ids:
    folder = TRACKS / track_id
    entry_file = folder / "circuit.json"
    entry = json.loads(entry_file.read_text())
    entry["quality"] = "original"
    entry_file.write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n")
    index = [item for item in index if item["id"] != track_id] + [entry]
    shutil.copy2(
        HERE / "data" / (track_id.removeprefix("sb_") + ".json"), folder / "site.json"
    )
    source = json.loads((folder / "site.json").read_text())
    longitude, latitude = source["origin"]
    runtime_file = folder / "track_data.json"
    runtime = json.loads(runtime_file.read_text())
    runtime["metadata"]["solarSite"] = {
        "latitudeDeg": latitude,
        "longitudeDeg": longitude,
        "northAzimuthDeg": 180,
    }
    runtime_file.write_text(
        json.dumps(runtime, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    (folder / "NOTICE.txt").write_text(notice)
index_file.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n")
