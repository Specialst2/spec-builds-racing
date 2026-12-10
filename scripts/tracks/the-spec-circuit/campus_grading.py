"""Graded foundations that step down from the pit apron into the landscape."""

import numpy as np

from build_blueprint import smoothstep


class PitCampusGrade:
    def __init__(self, pit):
        boxes = pit.box_positions
        self.box_x = boxes[:, 0]
        self.box_y = boxes[:, 1]
        self.box_z = float(np.median(boxes[:, 2]))
        half_bay = float(np.median(np.diff(self.box_x))) / 2
        self.left = self.box_x[0] - half_bay
        self.right = self.box_x[-1] + half_bay
        self.apron = float(np.max(pit.outside[:, 2]))
        self.front = self.box_z + 7.2
        self.rear = self.front + 92.0

    def pavement(self, points):
        """Follow the pit straight longitudinally, with 0.8% crossfall for drainage."""
        x, z = np.moveaxis(np.asarray(points), -1, 0)
        return np.interp(x, self.box_x, self.box_y) - 0.008 * (z - self.box_z)

    def apply(self, points, base):
        x, z = np.moveaxis(points, -1, 0)
        front = smoothstep((z - self.apron - 0.18) / (self.front - self.apron - 0.18))
        rear = smoothstep((self.rear + 70.0 - z) / 70.0)
        edges = smoothstep((x - self.left + 74.0) / 42.0) * smoothstep((self.right + 74.0 - x) / 42.0)
        fade = front * rear * edges
        graded = self.pavement(points) - 0.17
        return base + (graded - base) * fade

    def support_points(self):
        """Hold the berm transitions and garage fronts in the terrain triangulation."""
        x = np.unique(np.r_[np.arange(self.left - 70, self.right + 72, 9.0), self.box_x])
        z = np.r_[self.apron + np.array([0.18, 0.9, 1.8]),
                  self.front + np.array([0, 3, 12, 27, 43, 60, 77, 92, 111, 135, 161])]
        return np.stack(np.meshgrid(x, z), -1).reshape(-1, 2)
