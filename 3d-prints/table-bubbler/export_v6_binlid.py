# table-bubbler v6: a lid for the pod bin, light press fit.
#
# darknetdoll 2026-12-12: "make a lid that will lightly press fit inside the top, it doesnt have
# to retain super well". Own geometry (no gun mesh in it), so the output is committed:
# versions/table-bubbler-v6-bin-lid.stl
#
#   uv run --with trimesh --with manifold3d --with scipy --with scikit-image --with networkx \
#       --with shapely --with rtree python export_v6_binlid.py

import numpy as np, trimesh
from export_v6 import POD, CLR, WALL, FLOOR, bx, U, D

PLATE_T = 2.0       # sits on the bin's wall tops
SKIRT_T = 1.2       # skirts fit in the 1.7 gap between the pod and the bin wall
SKIRT_H = 5.0
FIT = 0.15          # a side, nominal: printed inside faces come out small, so ~0 to light press
SKIRT_END = 8.0     # skirts stop this far short of each end: clear of the pod's leads and rocker
NOTCH = (-2.0, 20.0, 10.0)   # x0, x1, depth: wires drop in from the housing's back opening (x 4 -> 14)

# the bin as export_v6 builds it, world frame: front wall against the stand at y 60.5
BIN_Y0 = 60.5
IW, IL = POD[0] + 2 * CLR, POD[1] + 2 * CLR
OHW = IW / 2 + WALL
Y_IN0, Y_IN1 = BIN_Y0 + WALL, BIN_Y0 + WALL + IL
Y_OUT1 = Y_IN1 + WALL
LID_Y0 = 61.5       # the stand's back face is at y 61: stop just behind it


def lid():
    """As fitted, world frame: plate on the wall tops (z 0 -> 2 here), skirts hanging down."""
    plate = bx(-OHW, OHW, LID_Y0, Y_OUT1, 0, PLATE_T)
    skirts = []
    for s in (-1, 1):
        x_out = s * (IW / 2 - FIT)
        x0, x1 = sorted((x_out, x_out - s * SKIRT_T))
        skirts.append(bx(x0, x1, Y_IN0 + SKIRT_END, Y_IN1 - SKIRT_END, -SKIRT_H, 0.01))
    m = U([plate] + skirts)
    nx0, nx1, nd = NOTCH
    m = D(m, [bx(nx0, nx1, LID_Y0 - 1, LID_Y0 + nd, -1, PLATE_T + 1)])
    return m


if __name__ == '__main__':
    m = lid()
    assert m.is_watertight
    # print frame: turned over about the long (y) axis, plate on the bed, skirts up. A turn, not
    # a mirror: the wire notch must land back under the housing's opening (+x) when fitted
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0]))
    m.apply_translation(-m.bounds[0])
    m.export('versions/table-bubbler-v6-bin-lid.stl')
    print('bin inside', round(IW, 1), 'x', round(IL, 1), '| lid', np.round(m.extents, 1),
          '| skirts', round(IW - 2 * FIT, 2), 'across (bin', round(IW, 1), ')')
