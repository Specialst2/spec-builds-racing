"""Stage factory Speed Dreams cars previously built by the sd-car importer."""

import json
import re
import shutil
import sys
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "scripts/mods/.cache/speed-dreams"
MODELS = [
    "ls1-newcastle-fury",
    "ls2-boxer-96rsr",
    "ls2-cavallo-360r",
    "ls2-morley-r900",
    "ls2-vortex-gt",
    "srw-sector-p4",
    "srw-boxer-ts",
    "ls1-taipan-ltsr",
]


def add_driving_guide(physics, notes):
    # Match the HUD and assisted driver's corner/braking targets to this conversion.
    # Aero and straight-line performance are measured by the importer. The tyres
    # get a planning margin for combined steering and braking on the shared GT line.
    config = physics["profile"]["config"]
    front, rear, drag = map(
        float,
        re.search(
            r"after the fit: front ([\d.]+), rear ([\d.]+); drag ([\d.]+)\.", notes
        ).groups(),
    )
    top, stop = map(
        float,
        re.search(
            r"Top speed ([\d.]+) km/h,.*?stopping from 100 km/h in ([\d.]+) m", notes
        ).groups(),
    )
    braking_mu = (100 / 3.6) ** 2 / (2 * stop * 9.81)
    soft = config["tyreCompounds"]["PhysicsTyreCompound_GT3_Soft"]
    brakes = config["brakes"]
    bias = brakes["front_bias"]
    redline = config["gearbox"]["gears"]["redline_rpm"]
    power_kw = max(
        power for rpm, power in config["engine"]["powerCurve"] if rpm <= redline
    )
    physics["profile"]["speedProfile"] = {
        "massKg": config["chassis"]["totalMassKg"],
        "downforceCoef": front + rear,
        "dragCoef": drag,
        "rearDownforceShare": rear / (front + rear),
        "rearWeightFraction": 1 - config["chassis"]["frontWeightFraction"],
        "muLong": braking_mu * 0.88,
        "muLat": braking_mu * 0.80,
        "maxBrakeForceN": 2
        * brakes["maxTorqueNm"]
        * (bias / soft["front"]["radius"] + (1 - bias) / soft["rear"]["radius"]),
        "maxDrivePowerW": power_kw * 1000 * config["gearbox"]["efficiency"],
        "vMaxMs": top / 3.6,
    }
    return physics


def stage(package_root, model):
    package = package_root / ("sd." + model)
    car = json.loads((package / "mod.json").read_text())["cars"][0]
    slug = model.split("-", 1)[1]
    folder = ROOT / "public/spec-builds/gt" / slug
    folder.mkdir(exist_ok=True, parents=True)
    asset = package / car["model"]
    shutil.copy2(asset, folder / "body.glb")
    for item in asset.parent.iterdir():
        if item.is_file() and item.name not in [asset.name, "physics.json"]:
            shutil.copy2(item, folder)
    shutil.copytree(package / car["sound"]["dir"], folder / "audio", dirs_exist_ok=True)
    # Provide the original editable geometry, factory materials, powertrain and sound inputs.
    source = CACHE / "cars" / model
    shared = CACHE / "data"
    inputs = set(source.glob("*.ac")) | set(source.glob("*.acc"))
    for mesh in tuple(inputs):
        for name in re.findall(
            r'^texture "([^"]+)"', mesh.read_text(errors="replace"), re.MULTILINE
        ):
            if (source / name).is_file():
                inputs.add(source / name)
    for name in [model + ".xml", model + ".png", "wheel3d.png", "readme.txt"]:
        if (source / name).is_file():
            inputs.add(source / name)
    if model == "ls1-taipan-ltsr":
        inputs.add(source / (model + ".psd"))
    if model.startswith("srw-") or model == "ls1-taipan-ltsr":
        inputs.update(source.glob("*.xcf.bz2"))
        inputs.add(source / (model + "-preview.jpg"))
        inputs.add(source / ".sd-source.json")
    notes = (folder / "CONVERSION.md").read_text()
    sound = re.search(r"engine sample \(([^)]+\.wav)\)", notes).group(1)
    inputs.add(
        source / sound if (source / sound).exists() else shared / "data/sound" / sound
    )
    category = ElementTree.parse(source / (model + ".xml")).find('.//section[@name="Car"]/attstr[@name="category"]').attrib["val"]
    inputs.update(
        [
            shared / "data/objects/wheel0.acc",
            shared / "data/sound/SoundCredits.txt",
            shared / "cars/categories" / (category + ".xml"),
        ]
    )
    with ZipFile(folder / "source.zip", "w", compression=ZIP_DEFLATED) as archive:
        for item in sorted(inputs):
            archive.write(item, item.relative_to(CACHE))
    return {
        "id": "sb-" + slug,
        "slug": slug,
        **{k: car[k] for k in ["title", "sub", "year", "badge", "bodyPlan", "credit"]},
        "limiterRpm": car["sound"]["limiterRpm"],
        "physics": add_driving_guide(
            json.loads((package / car["physics"]["file"]).read_text()), notes
        ),
    }


if __name__ == "__main__":
    entries = [stage(Path(sys.argv[1]), model) for model in MODELS]
    (ROOT / "src/lib/spec-builds/gt-entries.json").write_text(
        json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
