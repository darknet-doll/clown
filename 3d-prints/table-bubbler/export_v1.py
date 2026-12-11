# v1: two test coupons, before anything that waits on the bottle (2026-12-11).
#
#   bore coupon   the flat blower plate's bore, printed face-down so the bore is vertical:
#                 does the kit head slide in from the back and the ring seat in the lip?
#                 (bubble-housing v3 failed exactly here: one bore size for the whole head)
#   heart coupon  a 50 x 50 corner of the pixel heart round the hole's lower-left, all one
#                 red, face-down: stepped hole edge, 0.4 chamfer, engraved pixel grooves
#                 and an engraved drip. Checks the face finish and whether the detail reads
#
# Run from this folder:
#   uv run --with trimesh --with manifold3d --with shapely --with pyvista python export_v1.py
#   ->  versions/table-bubbler-v1-{bore,heart}-coupon.stl + -coupons-preview.png
#
# Frame for both: the FACE is on the bed at Z = 0, Z goes into the part. X and Y are as
# seen from in FRONT of the face: viewer's right is -X, up is +Y (a viewer at -Z looking
# along +Z). The slicer gets the parts exactly as exported: face down, no supports.

import numpy as np, trimesh
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union

U = lambda ms: trimesh.boolean.union(ms, engine="manifold")
Dif = lambda a, bs: trimesh.boolean.difference([a] + list(bs), engine="manifold")

# ---------------------------------------------------------------- bore coupon
# Ground truth (bubble-housing.md): front lip Ø 37.8 for 0 -> 13.55 behind the ring face
# (our printed fit 37.6, clip coupon 1, 2026-10-08); main bore Ø 39.4 behind that; feed
# nipple ~6 wide, +3.0 radial (r 21.9), 1.3 -> 22 behind the ring face, at 12:00; side
# slots 3.8 wide at ~1:30 and ~7:30 from 14.25 back (purpose unknown: cleared here).
PLATE = 64.0        # square
T_BORE = 26.0       # covers the lip, the step and 12 of main bore
LIP_D, LIP_L = 37.6, 13.55
MAIN_D = 39.4
NIP_W, NIP_R, NIP_Z0 = 6.5, 22.2, 1.3        # groove: 0.5 wider, 0.3 deeper than the gun's
SIDE_W, SIDE_R, SIDE_Z0 = 3.8, 22.7, 14.25
CHAMF = 0.4         # face edge of the bore, against elephant's foot


def cyl(d, z0, z1, sections=128):
    c = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=sections)
    c.apply_translation((0, 0, (z0 + z1) / 2))
    return c


def cone(d0, d1, z0, z1):
    # frustum: revolve a trapezoid that starts and ends on the axis
    prof = [(0, z0), (d0 / 2, z0), (d1 / 2, z1), (0, z1)]
    return trimesh.creation.revolve(np.array(prof), sections=128)


def slot(angle_deg, w, r_out, z0, z1):
    """A radial slot from the axis out to r_out, centred on a clock angle
    (0 = 12:00, clockwise as seen from the front)."""
    b = trimesh.creation.box(extents=(w, r_out, z1 - z0))
    b.apply_translation((0, r_out / 2, (z0 + z1) / 2))
    # clockwise as seen from the front = toward the viewer's right = -X
    a = np.radians(angle_deg)
    b.apply_transform(trimesh.transformations.rotation_matrix(a, (0, 0, 1)))
    return b


def bore_coupon():
    plate = trimesh.creation.box(extents=(PLATE, PLATE, T_BORE))
    plate.apply_translation((0, 0, T_BORE / 2))
    cuts = [
        cyl(LIP_D, -1, LIP_L),
        cyl(MAIN_D, LIP_L, T_BORE + 1),
        cone(LIP_D + 2 * CHAMF + 0.02, LIP_D - 0.02, -0.01, CHAMF + 0.01),
        slot(0, NIP_W, NIP_R, NIP_Z0, T_BORE + 1),          # nipple, open to the back
        slot(45, SIDE_W, SIDE_R, SIDE_Z0, T_BORE + 1),      # ~1:30
        slot(225, SIDE_W, SIDE_R, SIDE_Z0, T_BORE + 1),     # ~7:30
    ]
    # an arrow on the back face pointing at 12:00, so the coupon's "up" is obvious
    arrow = trimesh.creation.extrude_polygon(Polygon([(-4, 25), (4, 25), (0, 31)]), 0.6)
    arrow.apply_translation((0, 0, T_BORE - 0.6))
    return Dif(plate, cuts + [arrow])


# ---------------------------------------------------------------- heart coupon
# From the r3/r4 concept (pixel_r3.py, heart frame Y across, Z up, viewer's right = +Y):
# 20 cells, hole centre (0, 120), stepped hole of 5 sub-pixels containing Ø 45.
CELL, HOLE_Z, HOLE_R, SUB = 20.0, 120.0, 22.5, 5.0
T_HEART = 4.0
GROOVE_W, GROOVE_D = 1.2, 0.6     # house stroke floor 1.15
DRIP_D = 1.0
WIN = (-45.0, 80.0, 5.0, 130.0)   # heart-frame window: Y -45..5, Z 80..130


def stepped_hole():
    sq, n = [], int(np.ceil(HOLE_R / SUB)) + 1
    for i in range(-n, n):
        for j in range(-n, n):
            b = sbox(i * SUB, HOLE_Z + j * SUB, (i + 1) * SUB, HOLE_Z + (j + 1) * SUB)
            if b.intersects(Point(0, HOLE_Z).buffer(HOLE_R - 0.01, 64)):
                sq.append(b)
    return unary_union(sq)


def to_coupon(poly):
    """Heart frame (Y right, Z up) -> coupon frame (X = -Y, Y = Z - centre)."""
    from shapely import affinity
    cy, cz = (WIN[0] + WIN[2]) / 2, (WIN[1] + WIN[3]) / 2
    p = affinity.translate(poly, -cy, -cz)
    return affinity.scale(p, xfact=-1, yfact=1, origin=(0, 0))


def prism(poly, z0, z1):
    ms = []
    for g in getattr(poly, "geoms", [poly]):
        if g.area < 1e-6:
            continue
        m = trimesh.creation.extrude_polygon(g, z1 - z0)
        m.apply_translation((0, 0, z0))
        ms.append(m)
    return ms


def heart_coupon():
    win = sbox(*WIN)
    hole = stepped_hole()
    body = win.difference(hole)
    solid = U(prism(to_coupon(body), 0, T_HEART))
    grooves = []
    for g in np.arange(-60, 61, CELL):            # cell edges across
        grooves.append(sbox(g - GROOVE_W / 2, WIN[1], g + GROOVE_W / 2, WIN[3]))
    for g in np.arange(70, 171, CELL):            # cell edges up
        grooves.append(sbox(WIN[0], g - GROOVE_W / 2, WIN[2], g + GROOVE_W / 2))
    grooves = unary_union(grooves).intersection(body)
    top = HOLE_Z - np.sqrt(HOLE_R ** 2 - 7.5 ** 2) + 2
    drip = unary_union([sbox(-10, top - 22, -5, top), sbox(-12.5, top - 27, -2.5, top - 22)]).intersection(body)
    chamf = hole.buffer(CHAMF, join_style=2).difference(hole).intersection(win)
    cuts = prism(to_coupon(grooves), -1, GROOVE_D) + prism(to_coupon(drip), -1, DRIP_D) \
        + prism(to_coupon(chamf), -1, CHAMF)
    return Dif(solid, cuts)


if __name__ == "__main__":
    import os
    os.makedirs("versions", exist_ok=True)
    b, h = bore_coupon(), heart_coupon()
    for m, n in [(b, "bore"), (h, "heart")]:
        assert m.is_watertight, n
        m.export(f"versions/table-bubbler-v1-{n}-coupon.stl")
        print(n, "extents", np.round(m.extents, 2), "volume cm3", round(m.volume / 1000, 1))
    import pyvista as pv
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=(1400, 800), shape=(1, 2))
    for i, (m, t, cam) in enumerate([
            (b, "bore coupon, back face up, as printed", [(60, -90, 110), (0, 0, 6), (0, 0, 1)]),
            (h, "heart coupon, FACE seen from below (the bed side)", [(25, -45, -95), (0, 0, 2), (0, 1, 0)])]):
        pl.subplot(0, i)
        pl.add_mesh(pv.wrap(m), color="#c0182a", smooth_shading=False)
        pl.add_text(t, font_size=11)
        pl.camera_position = cam
    pl.screenshot("versions/table-bubbler-v1-coupons-preview.png")
    print("wrote preview")
