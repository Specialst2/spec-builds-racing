"""Render an orthographic plan and its relative elevation profile."""

from html import escape

import numpy as np

COLORS = ("#73dfca", "#f5ca74", "#bab8ff")
FOREGROUND = "#f0f5f5"
SECONDARY = "#aabcc2"


def open_path(points):
    return "M" + "L".join(f"{x:.2f},{y:.2f}" for x, y in points)


def line(start, end, color, width=1.0, extra=""):
    x1, y1 = start
    x2, y2 = end
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width}" {extra}/>')


def label(x, y, name, size=15, color=SECONDARY, extra=""):
    return f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" {extra}>{escape(name)}</text>'


def render_svg(blueprint, report):
    length = blueprint.length
    stations = np.linspace(0, length, int(np.ceil(length / 2.0)), endpoint=False)
    frames = blueprint.frames(stations)
    plan = frames.centre[:, [0, 2]]
    low = plan.min(axis=0)
    span = np.ptp(plan, axis=0)
    scale = min(1240.0 / span[0], 555.0 / span[1])
    origin = np.array([(1500.0 - span[0] * scale) / 2, 150.0]) - low * scale
    sectors = np.r_[blueprint.sectors, length]

    def map_point(points):
        return points[..., [0, 2]] * scale + origin

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1040" viewBox="0 0 1500 1040" '
        'role="img" aria-labelledby="title description">',
        '<title id="title">The Spec Circuit — plan and elevation</title>',
        f'<desc id="description">Closed {report["direction"]} racing circuit based on the original numbered sketch, '
        'with elevation and sector timing positions.</desc>',
        '<rect width="1500" height="1040" fill="#10191e"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
        label(65, 64, "The Spec Circuit", 45, FOREGROUND, 'font-weight="700"'),
        label(67, 93, "Portugal · Circuit plan and elevation", 18),
        label(1434, 63, "SKETCH-BASED LAYOUT", 15, COLORS[1],
              'text-anchor="end" font-weight="700" letter-spacing="2"'),
        label(1434, 92, "Ten numbered complexes from the original drawing", 16, SECONDARY, 'text-anchor="end"'),
        '<rect x="64" y="116" width="1372" height="664" rx="17" fill="#17242a" stroke="#2d3d45"/>',
        '<defs><clipPath id="map"><rect x="65" y="117" width="1370" height="662" rx="16"/></clipPath></defs>',
        '<g clip-path="url(#map)">',
    ]

    for x in origin[0] + np.arange(-1000.0, 1300.0, 100.0) * scale:
        parts.append(line([x, 117], [x, 779], "#24343a"))
    for z in origin[1] + np.arange(-1000.0, 300.0, 100.0) * scale:
        parts.append(line([65, z], [1435, z], "#24343a"))

    edge_left = map_point(frames.left)
    edge_right = map_point(frames.right)
    ring = open_path(edge_left) + "Z" + open_path(edge_right) + "Z"
    parts.append(f'<path d="{ring}" fill="#34454d" fill-rule="evenodd" stroke="#87969c" stroke-width="1"/>')
    for start, end, color in zip(sectors[:-1], sectors[1:], COLORS):
        section = np.linspace(start, end, int(np.ceil((end - start) / 2.0)) + 1)
        path = open_path(map_point(blueprint.frames(section).centre))
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>')

    # Direction arrows follow the same centreline frame as the exported geometry.
    for station in np.array([0.0333, 0.1398, 0.2778, 0.3796, 0.4769, 0.5889, 0.6593, 0.7759, 0.8889, 0.9620]) * length:
        frame = blueprint.frames(station)
        point = map_point(frame.centre)
        forward = frame.forward[[0, 2]]
        forward = forward / np.linalg.norm(forward)
        right = np.array([-forward[1], forward[0]])
        triangle = np.stack([point + 6.5 * forward, point - 4.5 * forward + 3.6 * right,
                             point - 4.5 * forward - 3.6 * right])
        parts.append(f'<path d="{open_path(triangle)}Z" fill="{FOREGROUND}" stroke="#17242a" stroke-width="1.25"/>')

    for index, station in enumerate(blueprint.sectors):
        gate = blueprint.frames(station)
        left = map_point(gate.left)
        right = map_point(gate.right)
        outward = (right - left) / np.linalg.norm(right - left)
        parts.append(line(left - 4.0 * outward, right + 4.0 * outward, "#11191d", 5))
        parts.append(line(left - 3.0 * outward, right + 3.0 * outward, FOREGROUND, 2.4))
        if index == 0:
            for a, b in ((0.10, 0.24), (0.38, 0.52), (0.66, 0.80)):
                parts.append(line(left + a * (right - left), left + b * (right - left), "#11191d", 2.4))
            parts.append(label(left[0], left[1] - 12, "START / FINISH", 13, FOREGROUND,
                               'text-anchor="middle" font-weight="700" letter-spacing="0.5"'))
        else:
            x, y = right + 12.0 * outward
            text_anchor = "start" if outward[0] > 0 else "end"
            parts.append(label(x, y + 4, f"S{index + 1}", 14, COLORS[index],
                               f'text-anchor="{text_anchor}" font-weight="700" paint-order="stroke" '
                               'stroke="#17242a" stroke-width="4"'))

    offsets = [(21, -8), (7, -18), (24, 19), (-22, -14), (-18, -13), (10, 24), (-23, 6), (-13, -13),
               (20, 17), (-20, 10)]
    bends = {bend["name"]: bend["stationM"] for bend in report["bends"]}
    for corner, (dx, dy) in zip(blueprint.config["turnReferencePx"], offsets):
        x, y = map_point(blueprint.frames(bends[corner]).centre)
        text_anchor = "start" if dx >= 0 else "end"
        parts.append(label(x + dx, y + dy, corner, 14, FOREGROUND,
                           f'text-anchor="{text_anchor}" font-weight="700" paint-order="stroke" '
                           'stroke="#17242a" stroke-width="4"'))

    # Pit and paddock corridor on the south side of the main straight.
    reserve_left, reserve_right = origin[0] - 450 * scale, origin[0] + 238 * scale
    reserve_top = origin[1] + 32 * scale
    parts.append(f'<rect x="{reserve_left:.2f}" y="{reserve_top:.2f}" width="{reserve_right - reserve_left:.2f}" '
                 'height="24" rx="4" fill="#1e3036" stroke="#71868d" stroke-dasharray="6 5"/>')
    parts.append(label((reserve_left + reserve_right) / 2, reserve_top + 16, "Pit and paddock corridor", 13,
                       SECONDARY, 'text-anchor="middle"'))

    parts.append('</g>')
    parts.append(label(120, 174, f'{report["planLengthM"] / 1000:.3f} km', 38, FOREGROUND, 'font-weight="700"'))
    parts.append(label(120, 201, f'{report["mainStraightLengthM"]:.0f} m main straight', 17))
    min_width, max_width = report["nominalWidthOutsideStraightM"]
    main_width = report["mainStraightWidthM"]
    parts.append(label(120, 224, f'{main_width:g} m on straight · {min_width:g}–{max_width:g} m elsewhere', 15))
    for index, color in enumerate(COLORS):
        y = 259 + 23 * index
        parts.append(line([120, y], [147, y], color, 3, 'stroke-linecap="round"'))
        parts.append(label(159, y + 5, f"Sector {index + 1}", 15, FOREGROUND))

    scale_width = scale * 200.0
    parts.append(line([120, 355], [120 + scale_width, 355], SECONDARY, 1.4))
    for scale_x in (120, 120 + scale_width / 2, 120 + scale_width):
        parts.append(line([scale_x, 350], [scale_x, 360], SECONDARY, 1.4))
    parts.append(label(120, 378, "0", 12))
    parts.append(label(120 + scale_width, 378, "200 m", 12, extra='text-anchor="end"'))

    parts.append(label(1380, 158, "N", 15, FOREGROUND, 'text-anchor="middle" font-weight="700"'))
    parts.append('<path d="M1380 166L1372 189L1380 183L1388 189Z" fill="#f0f5f5"/>')
    parts.append(label(1357, 748, "Driving direction", 13, SECONDARY, 'text-anchor="end"'))
    parts.append(label(1357, 767, report["direction"].capitalize(), 16, FOREGROUND,
                       'text-anchor="end" font-weight="700"'))

    parts.append(label(66, 817, "Elevation profile", 24, FOREGROUND, 'font-weight="700"'))
    parts.append(label(1431, 817, f'{report["elevationRangeM"][1]:.0f} m relative relief', 16, SECONDARY,
                       'text-anchor="end"'))
    chart_left, chart_right = 124.0, 1412.0
    chart_top, chart_bottom = 848.0, 989.0
    relief = report["elevationRangeM"][1]

    def chart_x(station):
        return chart_left + station / length * (chart_right - chart_left)

    def chart_y(height):
        return chart_bottom - height / relief * (chart_bottom - chart_top)

    for height in np.linspace(0.0, relief, 4):
        y = chart_y(height)
        parts.append(line([chart_left, y], [chart_right, y], "#34454d"))
        parts.append(label(chart_left - 10, y + 4, f"{height:.1f}".removesuffix(".0") + " m", 13,
                           extra='text-anchor="end"'))
    for station in np.r_[np.arange(0, length, 1000.0), length]:
        x = chart_x(station)
        parts.append(line([x, chart_top], [x, chart_bottom], "#27373f"))
        parts.append(label(x, 1013, f"{station / 1000:g} km", 13, extra='text-anchor="middle"'))

    for start, end, color in zip(sectors[:-1], sectors[1:], COLORS):
        section = np.linspace(start, end, int(np.ceil((end - start) / 5.0)) + 1)
        x = chart_x(section)
        y = chart_y(blueprint.frames(section).centre[:, 1])
        path = open_path(np.column_stack([x, y]))
        parts.append(f'<path d="{path}L{x[-1]:.2f},{chart_bottom}L{x[0]:.2f},{chart_bottom}Z" '
                     f'fill="{color}" fill-opacity="0.1"/>')
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.6"/>')
    for distance in blueprint.sectors[1:]:
        x = chart_x(distance)
        parts.append(line([x, chart_top], [x, chart_bottom], "#94a8ae", 1.1, 'stroke-dasharray="3 5"'))

    parts.append('</g></svg>')
    return "\n".join(parts) + "\n"
