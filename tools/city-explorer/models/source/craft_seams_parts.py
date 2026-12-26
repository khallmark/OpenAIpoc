"""Closed trim and nacelle joints for X-COM craft."""

from xcom_craft_parts import Mesh, nacelle, turned


class CraftMesh(Mesh):
    def tube(self, path, radius, mat, **kwargs):
        rows = super().tube(path, radius, mat, **kwargs)
        if path[0] == path[-1]:
            # A pane rim starts and ends on different tangents at a corner.
            # Match the last ring to the first without twisting the strip.
            first, last = rows[0], rows[-1]
            offset = min(range(len(first)), key=lambda i: (self.verts[first[i]] - self.verts[last[0]]).length)
            for a, b in zip(first[offset:] + first[:offset], last):
                self.verts[a] = self.verts[b] = (self.verts[a] + self.verts[b]) / 2
        return rows


def fitted_nacelle(m, p, x, z, f0, f1, r, dome, tail="cone", sides=20):
    nacelle(m, p, x, z, f0, f1, r, dome, tail, sides)
    # Join the rolled lip to the base of the chrome dome, inside the recess.
    at = (x, 0, z)
    turned(m, [(f0 - 0.12 * r, 0.92 * r), (f0 - 0.05, 0.94 * r)],
           f"{p}.trim", at, sides, caps=False, flow=-1)
    # The fluted nozzle has a different angular pitch from the hull. Return
    # the rim past its wall instead of trying to match the two polygons.
    end = (f1 + 0.05, 0.70 * r) if tail == "cone" else (f1, 0.66 * r)
    turned(m, [(f1, 0.72 * r), end], f"{p}.paint", at, sides, caps=False, flow=1)
