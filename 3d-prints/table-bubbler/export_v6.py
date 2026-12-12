# table-bubbler v6: the bubble arm's gun front housing on a stand, pod bin behind.
#
# darknetdoll 2026-12-11: "can we make that and then have a bottom base behind it ...
# make it as simple as possible ... the box that we made for circuits ... we can just dump
# into a bottom. all the opening needs to do is be able to sit on a table".
#
# One print: the housing's bottom half (cradle, 01) turned split-face up, filled down to the
# table, with an open-topped bin behind it for pod housing v9. The lid (02) is the arm's lid,
# unchanged, held by the same BT2x8 screws through the ears.
#
# Input: the arm's housing halves (gitignored, MakerWorld no-redistribution):
#   ../bubble-housing/reference/bubble-gun-toy/front-housing/front-housing-{bottom-01,top-02}.stl
# Output (gitignored, "gun" in the name): versions/table-bubbler-v6-gun-{base,lid}.stl
#
#   uv run --with trimesh --with manifold3d --with scipy --with scikit-image --with networkx \
#       --with shapely --with rtree python export_v6.py

import numpy as np, trimesh
from scipy import ndimage
from skimage import measure

SRC = '../bubble-housing/reference/bubble-gun-toy/front-housing/front-housing-{}.stl'
H = 80.0            # blower axis (= split face) above the table
KEEL_HW = 14.0      # fill half-width on the intake-slot side; the far side is filled full width
FRONT_FULL = 13.0   # the front 13 behind the ring face is filled full width (the screw ears)
OVERLAP = 0.6       # fill reaches this far into the cradle wall so the two fuse
POD = (57.6, 82.8, 42.2)   # pod housing v9, laid long-way front to back
CLR = 1.7           # pod clearance a side
WALL, FLOOR = 2.4, 2.4
ROCKER_W, ROCKER_Z0 = 28.0, 10.0   # U-notch in the bin's back wall for the rocker
VOX = 0.5
PILOT_D, PILOT_DEPTH = 1.8, 8.6   # BT2x8 pilot, as the arm's (bubble-housing.md: 1.8 x 8.6)


def U(ms): return trimesh.boolean.union(ms, engine='manifold')
def D(a, bs): return trimesh.boolean.difference([a] + list(bs), engine='manifold')
def bx(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box((x1 - x0, y1 - y0, z1 - z0)); b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return b


def cradle():
    """Bottom half in the world frame: split face up at z = H, axis on x = 0, ring face at
    y = 0, back towards +y. Returns the mesh and the intake-slot side (+1 / -1 in world x)."""
    m = trimesh.load(SRC.format('bottom-01'))
    # bed frame: split face z = 0, ring face at y = 61, ears' screw holes at x 3.3 and 57.4
    ax = (3.3 + 57.4) / 2
    # intake slots: the small holes in mid-depth sections (z 8 -> 16 below the split face)
    xs = []
    for z in (8, 12, 16):
        for e in m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete:
            c = e.mean(0)
            if np.linalg.norm(e - c, axis=1).mean() < 2.2: xs.append(c[0] - ax)
    slot_side_bed = np.sign(np.mean(xs))
    # split face up: turn 180 about x (y -> -y, z -> -z), then shift: ring face to y = 0
    T = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
    m.apply_transform(T)
    m.apply_translation((-ax, 61.0, H))          # ring face y = 0, back y = 61, split z = H
    return m, slot_side_bed                        # x is unchanged by the x-axis turn


def fill(m, slot_side):
    """Solid from the table up to the cradle's underside (heightfield), minus the slot side."""
    lo, hi = m.bounds
    gx = np.arange(lo[0] - 6, hi[0] + 6, VOX); gy = np.arange(lo[1] - 6, hi[1] + 6, VOX)   # margin: closing erodes at the border
    X, Y = np.meshgrid(gx, gy, indexing='ij')
    orig = np.c_[X.ravel(), Y.ravel(), np.full(X.size, -1.0)]
    loc, ri, _ = m.ray.intersects_location(orig, np.tile([0, 0, 1.0], (X.size, 1)))
    h = np.full(X.size, np.inf)
    np.minimum.at(h, ri, loc[:, 2])
    h = h.reshape(X.shape)
    foot = np.isfinite(h)
    foot = ndimage.binary_fill_holes(ndimage.binary_closing(foot, iterations=8) | foot)
    h[~np.isfinite(h)] = 0
    h = ndimage.grey_closing(h, size=(13, 13))      # lift narrow open slots (6:00) to the wall
    h = np.where(foot, h + OVERLAP, 0)
    keep = (X * slot_side <= KEEL_HW) | (Y <= FRONT_FULL)
    h = np.where(keep, h, 0)
    nz = int(np.ceil(H / VOX)) + 2
    gz = np.arange(nz) * VOX
    vol = gz[None, None, :] < h[:, :, None]
    vol[:, :, 0] = vol[:, :, 1]                   # flat bottom
    vol = np.pad(vol, 1)
    v, f, _, _ = measure.marching_cubes(vol.astype(np.float32), 0.5)
    v = (v - 1) * VOX + np.r_[gx[0], gy[0], 0]
    out = trimesh.Trimesh(v, f[:, ::-1]); out.fix_normals()
    # flatten the bottom exactly onto z = 0
    out = trimesh.boolean.intersection([out, bx(gx[0] - 5, gx[-1] + 5, gy[0] - 5, gy[-1] + 5, 0, H + 5)], engine='manifold')
    return out


def bin_(y0):
    iw, il = POD[0] + 2 * CLR, POD[1] + 2 * CLR
    hw = iw / 2 + WALL
    top = FLOOR + POD[2] + 2
    y1 = y0 + il + 2 * WALL
    outer = bx(-hw, hw, y0, y1, 0, top)
    inner = bx(-iw / 2, iw / 2, y0 + WALL, y1 - WALL, FLOOR, top + 1)
    notch = bx(-ROCKER_W / 2, ROCKER_W / 2, y1 - WALL - 1, y1 + 1, ROCKER_Z0, top + 1)
    drain = trimesh.creation.cylinder(radius=3, height=FLOOR + 2); drain.apply_translation((0, y1 - WALL - 8, FLOOR / 2))
    return D(outer, [inner, notch, drain])


if __name__ == '__main__':
    import os
    os.makedirs('versions', exist_ok=True)
    cr, slot_side = cradle()
    print('cradle bounds', np.round(cr.bounds, 1), 'intake slots on world x side', slot_side)
    f = fill(cr, slot_side)
    b = bin_(cr.bounds[1][1] - 0.5)
    base = U([cr, f, b])
    # the fill closed the bottom of the ears' screw holes: re-drill them as BT2x8 pilots
    # (bed-frame holes (3.3, 51.2) and (57.4, 47.5) -> world x -27.05 / 27.05, y 9.8 / 13.5)
    pilots = []
    for x, y in ((-27.05, 9.8), (27.05, 13.5)):
        c = trimesh.creation.cylinder(radius=PILOT_D / 2, height=PILOT_DEPTH + 1, sections=32)
        c.apply_translation((x, y, H - PILOT_DEPTH / 2 + 0.5)); pilots.append(c)
    base = D(base, pilots)
    assert base.is_watertight
    base.export('versions/table-bubbler-v6-gun-base.stl')
    lid = trimesh.load(SRC.format('top-02'))
    lid.export('versions/table-bubbler-v6-gun-lid.stl')
    print('base extents', np.round(base.extents, 1), 'volume', round(base.volume / 1000), 'cm3; split face at', H)
    print('lid extents', np.round(lid.extents, 1))
