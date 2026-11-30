"""Small original repeat textures and signage. The three ground scans are explicitly CC0."""

import numpy as np
from layout import ROOT
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter


def materials(scene):
    add = scene.material
    scans = ROOT / "scripts/tracks/rwanda-official/assets/textures"
    for name, scan, normal in [
        ("Asphalt", "asphalt-track", True),
        ("Pit paving", "asphalt-pit-lane", False),
        ("Aggregate", "gravel-floor-02", False),
    ]:
        im = (
            Image.open(scans / f"scan-{scan}.webp")
            .convert("RGB")
            .resize((512, 512), Image.Resampling.LANCZOS)
        )
        tex = scene.texture(name, im)
        nor = (
            scene.texture(name + " normal", Image.open(scans / f"scan-{scan}-nor.webp").resize((256, 256)))
            if normal
            else None
        )
        add(name, "ffffff", 0.88, tex, nor)
    rng = np.random.default_rng(709)
    n = rng.normal(size=(512, 512))
    s = n * 4.2 + gaussian_filter(n, 3, mode="wrap") * 29 + gaussian_filter(n, 17, mode="wrap") * 120
    sand = np.clip(np.array([197, 174, 141]) + s[:, :, None], 0, 255).astype("uint8")
    add("Desert", "ffffff", 0.98, scene.texture("Windblown sand", Image.fromarray(sand)))
    for name, color in {
        "White paint": "e6e4d7",
        "Green paint": "4c937a",
        "Kerb red": "b63231",
        "Kerb white": "e2dfcd",
        "Apron": "686565",
        "Apron navy": "42475a",
        "Apron coral": "d06e68",
        "Apron ochre": "d7a063",
        "Service asphalt": "575758",
        "Grass": "737344",
        "Concrete": "b2a898",
        "Ivory": "ddd9ca",
        "Roof aluminium": "8a8989",
        "Soffit": "665d57",
        "Steel": "777f80",
        "Rails": "b1b5ad",
        "Charcoal": "282b30",
        "Glass": "71909b",
        "Glass shade": "3b505d",
        "Garage doors": "627077",
        "Red seat": "bb3630",
        "Orange seat": "e56122",
        "Amber seat": "ed9c22",
        "Yellow seat": "edba3a",
        "Safety red": "b84440",
        "Date bark": "857361",
        "Palm fronds": "657049",
        "Black paint": "25282a",
        "Signal": "f4edd9",
        "Clay": "b49c76",
        "Panel": "ded7c6",
    }.items():
        add(
            name,
            color,
            0.3 if name.startswith("Glass") else 0.6 if name in ("Roof aluminium", "Rails") else 0.85,
            metal=0.26 if name in ("Steel", "Roof aluminium", "Rails", "Glass", "Glass shade") else 0,
            emissive="898572" if name == "Signal" else None,
        )
    fence = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fence)
    for x in range(-256, 520, 32):
        draw.line((x, 0, x + 256, 256), fill=(134, 140, 132, 240), width=2)
        draw.line((x, 0, x - 256, 256), fill=(123, 128, 119, 240), width=2)
    add("Catch fence", "eeeeee", 0.78, scene.texture("Galvanised wire", fence, 92), alpha=True)
    # Own painted patterns, built at the scale of one door, one glazing bay and one canopy module.
    shutter = Image.new("RGB", (256, 256))
    draw = ImageDraw.Draw(shutter)
    for y in range(256):
        value = int(123 + 12 * y / 256 + 8 * np.cos(y * np.pi / 4) - (11 if y % 8 == 0 else 0))
        draw.line((0, y, 255, y), fill=(value - 9, value, value + 2))
    draw.rectangle((103, 221, 151, 225), fill="#3d4546")
    draw.rectangle((10, 0, 13, 255), fill="#5d6261")
    add("Rolled steel", "ffffff", 0.67, scene.texture("Shutter blades", shutter))
    glass = Image.new("RGB", (256, 128))
    draw = ImageDraw.Draw(glass)
    for y in range(128):
        sun = 1 - y / 128
        col = (int(70 + 52 * sun), int(88 + 63 * sun), int(92 + 70 * sun)) if y < 83 else (106, 117, 111)
        draw.line((0, y, 255, y), fill=col)
    for x in range(-60, 256, 55):
        draw.polygon([(x, 0), (x + 12, 0), (x + 68, 82), (x + 58, 82)], fill="#90a5a7")
    draw.rectangle((0, 93, 255, 99), fill="#676f68")
    add("Glazed bay", "ffffff", 0.36, scene.texture("Hospitality glazing", glass), metal=0.20)
    fascia = Image.new("RGB", (256, 64), "#d7d4c6")
    draw = ImageDraw.Draw(fascia)
    for y in range(8, 57, 12):
        for x in range(-5 + (y // 12 % 2) * 6, 261, 12):
            draw.polygon([(x - 3, y), (x, y - 3), (x + 3, y), (x, y + 3)], fill="#737871")
    add("Folded screen", "ffffff", 0.72, scene.texture("Canopy perforations", fascia))
    for name, base in [
        ("Irrigated turf", [94, 106, 67]),
        ("Apron navy", [73, 79, 96]),
        ("Apron coral", [192, 103, 96]),
        ("Apron ochre", [202, 151, 94]),
    ]:
        tone = np.clip(
            np.array(base) + s[:, :, None] * (1.2 if name == "Irrigated turf" else 0.50), 0, 255
        ).astype("uint8")
        add(name, "ffffff", 0.94, scene.texture(name, Image.fromarray(tone)))
    # One shared atlas for all numbers and lettering. Text uses Pillow's embedded Aileron font.
    atlas = Image.new("RGB", (1024, 1024), (224, 221, 207))
    draw = ImageDraw.Draw(atlas)
    cells = {}

    def label(key, box, words, fg, bg, size):
        x, y, w, h = box
        draw.rectangle((x, y, x + w, y + h), fill=bg)
        font = ImageFont.load_default(size=size)
        draw.text(
            (x + w / 2, y + h / 2), words, font=font, anchor="mm", fill=fg, stroke_width=1, stroke_fill=fg
        )
        cells[key] = (x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024)

    for j, num in enumerate([150, 100, 50, 200]):
        label(str(num), (j * 256, 0, 255, 160), str(num), "#182029", "#eeeade", 95)
    label("venue", (0, 174, 1023, 115), "KUWAIT  MOTOR  TOWN", "#f0e9d5", "#343947", 69)
    label("control", (0, 304, 1023, 94), "RACE CONTROL", "#f3eee0", "#364950", 57)
    label("pit", (0, 411, 1023, 74), "PIT LANE     /     KUWAIT", "#eae8d8", "#42565b", 40)
    for i in range(32):
        col, row = i % 8, i // 8
        label(
            "box" + str(i + 1),
            (col * 128, 500 + row * 90, 127, 84),
            f"{i + 1:02d}",
            "#f2e8ca",
            "#383e44",
            54,
        )
    label("pit entry", (0, 872, 255, 146), "PIT  60", "#272c32", "#f3eddd", 58)
    label("pit exit", (267, 872, 255, 146), "PIT  END", "#eeede3", "#3b6558", 48)
    add("Lettering", "ffffff", 0.7, scene.texture("Original wayfinding", atlas, 94))
    return cells


def sign(scene, cells, name, key, center, horiz, w, h):
    tangent = np.array([horiz[0], 0, horiz[1]]) * w / 2
    up = np.array([0, h / 2, 0])
    a = np.asarray(center)
    x, y, X, Y = cells[key]
    scene.faces(
        name,
        "Lettering",
        [[a - tangent + up, a + tangent + up, a + tangent - up, a - tangent - up]],
        uv=[(x, y), (X, y), (X, Y), (x, Y)],
        castShadow=False,
    )
