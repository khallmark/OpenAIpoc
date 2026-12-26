"""Seamless window frames, neck rings and bubble collars."""

from kit import Mesh, Vector, TAU, cos, sin


class RingMesh(Mesh):
    def tube(self, path, radius, mat, sides=10, weight=None, caps=True, mask=None, shape=None):
        if caps or (path[0] - path[-1]).length > 1e-5:
            return super().tube(path, radius, mat, sides, weight, caps, mask, shape)

        # Use the loop's plane instead of transporting a frame round the bend.
        # The last span then shares the first cross-section, even on a curved hull.
        points = path[:-1]
        axis = sum((p.cross(points[i - 1]) for i, p in enumerate(points)), Vector()).normalized()
        rows = []
        for i, p in enumerate(points):
            tangent = (points[(i + 1) % len(points)] - points[i - 1]).normalized()
            side = tangent.cross(axis).normalized()
            up = side.cross(tangent)
            rows.append([self.v(p + radius * (side * cos(TAU * j / sides) + up * sin(TAU * j / sides))) for j in range(sides)])
        self.grid([*rows, rows[0]], mat, wrap=True, flip=True)
        return rows
