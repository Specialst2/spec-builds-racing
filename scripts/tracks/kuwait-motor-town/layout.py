"""Metric centreline, elevations, cross sections and gameplay data for the original GP layout."""

import json
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "public/tracks/kuwait_motor_town"
LENGTH = 5609.0
# Mapped apex neighbourhoods in way 807928916, matched in order to the original GP diagram.
TURN_NODES = [134, 2, 7, 10, 23, 37, 45, 54, 59, 66, 73, 80, 85, 89, 93, 97, 102, 109, 120, 128]
LAT_PROFILE = np.array([-12, -8, -5, -2.5, 0, 2.5, 5, 8, 12])
SECTORS = [0, 1550, 3444, LENGTH]  # split locations inferred from the shared part of the event diagram
GRID_SLOTS = 20


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def right(t):
    return np.stack([-t[..., 1], t[..., 0]], axis=-1)


def xyz(xz, h):
    return np.stack(np.broadcast_arrays(xz[..., 0], h, xz[..., 1]), axis=-1)


def smooth(a, sigma, mode="wrap"):
    return gaussian_filter1d(a, sigma, axis=0, mode=mode)


def interpolate_way(points, closed, step=1):
    """Keep the long tangents straight. Insert collinear support on both ends before the cubic fit."""
    p = np.asarray(points, dtype=float)
    delta = np.diff(p, axis=0)
    enriched = []
    for a, d in zip(p[:-1], delta):
        length = np.linalg.norm(d)
        if length < 0.02:
            continue
        enriched.append(a)
        if length > 65:
            enriched.extend([a + d * 16 / length, a + d * (1 - 16 / length)])
    enriched.append(p[-1])
    p = np.array(enriched)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = CubicSpline(s, p, bc_type="periodic" if closed else "natural")(
        np.linspace(0, s[-1], round(s[-1] / step) + 1)
    )
    if closed:
        return smooth(q[:-1], 3 / step)
    return q


class Layout:
    def __init__(self):
        self.site = json.loads((OUT / "site.json").read_text())
        self.ways = self.site["ways"]
        self.dem = gaussian_filter(np.asarray(self.site["elevation"]["metres"], float), 1.45)
        self.base = round(float(self.natural(np.array([0.0, 0.0]))))
        nodes = self.way(807928916)
        line = interpolate_way(nodes, True, 0.75)
        # The timing line lies near the control end of the building. Anchor it on the straight.
        timing = nodes[131] + 0.29 * (nodes[132] - nodes[131])
        line = np.roll(line, -cKDTree(line).query(timing)[1], axis=0)
        line = np.vstack([line, line[:1]])
        distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        self.unscaled = distance[-1]
        self.scale = LENGTH / self.unscaled
        self.s = np.arange(2805) * LENGTH / 2805
        self.xy = np.column_stack([np.interp(self.s, distance * self.scale, v * self.scale) for v in line.T])
        self.ds = LENGTH / len(self.s)
        self.tree = cKDTree(self.xy)
        self.t = unit(np.roll(self.xy, -1, 0) - np.roll(self.xy, 1, 0))
        self.r = right(self.t)
        d = (np.roll(self.t, -1, 0) - np.roll(self.t, 1, 0)) / (2 * self.ds)
        self.curv = smooth((d * self.r).sum(1), 3)
        self.apex = self.s[self.tree.query(nodes[TURN_NODES] * self.scale)[1]]
        # Survey widths and engineered profiles are unavailable. Model a 15 m grid, a 12 m ribbon,
        # modest drainage crossfall and up to 3.5% corner banking, changing smoothly in transitions.
        self.half = 6.0 + 1.5 * self.window(self.s, LENGTH - 185, self.apex[0] + 55, 75)
        self.bank = smooth(
            np.clip(self.curv * 2.8, -0.035, 0.035) + 0.009 * (1 - np.clip(abs(self.curv) * 150, 0, 1)),
            10,
        )
        self.y = smooth(self.natural(self.xy / self.scale) - self.base, 22)
        self.yaw = np.arctan2(self.t[:, 0], self.t[:, 1])
        self.turn = np.zeros(len(self.s), int)
        self.kerbs, self.runoffs, self.wall, self.gravel = {}, {}, {}, {}
        self.pit_points = self.make_pit()
        self.pit_tree = cKDTree(self.pit_points)
        self.pit_dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.pit_points, axis=0), axis=1))]
        for n, apex in enumerate(self.apex, 1):
            self.turn[
                abs(self.delta(self.s, apex))
                < min(
                    64,
                    0.46 * min((apex - self.apex[n - 2]) % LENGTH, (self.apex[n % 20] - apex) % LENGTH),
                )
            ] = n
        for side in (-1, 1):
            k = side * self.curv
            self.kerbs[side] = np.maximum(self.halo(k > 0.0034, 11), self.halo(np.roll(k < -0.007, 19), 9))
            outside = smooth(np.clip(-k * 130, 0, 1), 18)
            inside = smooth(np.clip(k * 80, 0, 1), 10)
            span = 2.1 + 17 * outside + 3.7 * inside
            for n, extra in [(2, 18), (5, 12), (7, 9), (15, 8), (18, 13), (20, 13)]:
                i = self.index(self.apex[n - 1])
                if side * self.curv[i] < 0:
                    span += extra * np.exp(-((self.delta(self.s, self.apex[n - 1]) / 69) ** 2))
            pit_straight = self.window(self.s, LENGTH - 100, self.apex[0] - 50, 45)
            span = span * (1 - pit_straight) + (12 if side == -1 else 2.2) * pit_straight
            self.runoffs[side] = span
            gravel = 3 + 8 * outside
            self.gravel[side] = gravel * (1 - pit_straight)
            self.wall[side] = self.half + span + self.gravel[side] + 2.2
        # Leave the mapped entry and long exit open. The pit wall is separate from the outer guardrail.
        self.pit_clear = self.pit_tree.query(self.xy + self.r * self.wall[1][:, None])[0] > 11
        self.pit_clear &= ~((self.s > self.apex[-1] - 42) | (self.s < self.pit_exit_s + 43))

    @staticmethod
    def delta(a, b):
        return (a - b + LENGTH / 2) % LENGTH - LENGTH / 2

    @classmethod
    def window(cls, s, a, b, ramp):
        span = (b - a) % LENGTH
        return np.clip((span / 2 - np.abs(cls.delta(s, (a + span / 2) % LENGTH))) / ramp + 0.5, 0, 1)

    @staticmethod
    def halo(mask, radius):
        from scipy.ndimage import maximum_filter1d

        return smooth(maximum_filter1d(mask.astype(float), 2 * radius + 1, mode="wrap"), 2.5)

    def way(self, way_id):
        return np.asarray(self.ways[str(way_id)]["xz"], float)

    def natural(self, xz):
        xz = np.asarray(xz)
        lon, lat = self.site["originLonLat"]
        east, north = self.site["metresPerDegree"]
        dem = self.site["elevation"]
        west, top = dem["nwLonLat"]
        coords = np.stack(
            [
                (top - lat + xz[..., 1] / north) / dem["stepDegrees"],
                (lon - west + xz[..., 0] / east) / dem["stepDegrees"],
            ]
        )
        return map_coordinates(self.dem, coords.reshape(2, -1), order=1, mode="nearest").reshape(
            xz.shape[:-1]
        )

    def index(self, s):
        return np.rint(np.asarray(s) / self.ds).astype(int) % len(self.s)

    def at(self, values, s):
        i = (np.asarray(s) % LENGTH) / self.ds
        lo = i.astype(int) % len(self.s)
        f = i - np.floor(i)
        if values.ndim == 2:
            f = f[..., None]
        return values[lo] * (1 - f) + values[(lo + 1) % len(self.s)] * f

    def pt(self, s, lateral=0.0, up=0.0):
        t = unit(self.at(self.r, s))
        xy = self.at(self.xy, s) + t * np.asarray(lateral)[..., None]
        height = self.at(self.y, s) - self.at(self.bank, s) * lateral
        if np.any(abs(np.asarray(lateral)) > 15):
            blend = np.clip((abs(np.asarray(lateral)) - 15) / 8, 0, 1)
            height = height * (1 - blend) + self.ground(xy) * blend
        return xyz(xy, height + up)

    def ground(self, xy):
        """Continuous apron-to-desert grade. Projection onto adjacent smooth track frames avoids steps in the pits."""
        xy = np.asarray(xy)
        dist, i = self.tree.query(xy)
        adv = ((xy - self.xy[i]) * self.t[i]).sum(-1)
        s = self.s[i] + adv
        offset = ((xy - self.at(self.xy, s)) * self.at(self.r, s)).sum(-1)
        road = self.at(self.y, s) - np.clip(offset, -25, 25) * self.at(self.bank, s)
        fade = np.clip((dist - 32) / 95, 0, 1)
        fade = fade * fade * (3 - 2 * fade)
        return road * (1 - fade) + (self.natural(xy / self.scale) - self.base) * fade

    def make_pit(self):
        early = self.way(807928897)
        ix = np.argmin(np.linalg.norm(early - self.way(807928887)[0], axis=1))
        raw = np.vstack([early[:ix], self.way(807928887)]) * self.scale
        self.pit_entry_s, self.pit_exit_s = self.s[self.tree.query(raw[[0, -1]])[1]]
        pre = self.pt(self.pit_entry_s + np.arange(-45, 0, 5))[:, [0, 2]]
        post = self.pt(self.pit_exit_s + np.arange(5, 46, 5))[:, [0, 2]]
        return interpolate_way(np.vstack([pre, raw, post]), False, 3)

    def pit_frame(self, m):
        ds = self.pit_dist
        p = self.pit_points
        xy = np.stack([np.interp(m, ds, axis) for axis in p.T], axis=-1)
        tangents = unit(np.gradient(p, axis=0))
        t = unit(np.stack([np.interp(m, ds, axis) for axis in tangents.T], axis=-1))
        return xy, t, right(t)

    def garage(self):
        """The mapped main building axis, ordered in the racing direction, front side facing the track."""
        p = self.way(807928893)[:4] * self.scale
        t = unit(p[1] - p[0])
        r = right(t)
        center = p.mean(0)
        return center, t, r, np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[1])
