# v3: v2 with the heart slab 18 -> 6 thick (2026-12-11, darknetdoll: "is there a reason it
# needs to be that thick"). There wasn't: 18 was the r3 facade's depth, when the ring sat
# 18 back inside it. Since v2 the cradle block holds the head, so only the 64 x 60 cradle
# needs depth. The cradle and bore are unchanged from v2 (the v1 coupon that passed): the
# open top still starts 18 behind the face, so the 13.55 lip keeps its full ring.
# Also: the face drips stop 1 above the heart's point, off the hanging drip's corners
# (v2's STL had 2 four-face edges there).
#
#   heart   the 140 x 120 x 6 pixel heart with the blower bore through it and a cradle
#           behind it that holds the whole head. Printed face-down, no supports. The
#           bore is the v1 bore coupon's (the head went in by hand, the wheel turns
#           without rubbing, the hose pushes on), so the ring sits at the heart's face
#   box     open-top box behind the heart: the heart's two side ribs drop into grooves
#           in its side walls ("slot it all in"). Pod on the floor under the blower,
#           rocker through a window in the back, hose out through an open slot in
#           either side wall to the bottle outside. Printed upright, no supports
#   tray    drip tray in front, loose
#
# Run from this folder:
#   uv run --with trimesh --with manifold3d --with shapely --with mapbox-earcut \
#       --with rtree --with scipy --with networkx --with pyvista python export_v3.py
#   ->  versions/table-bubbler-v3-{heart,box,tray}.stl
#
# Heart print frame (same as v1): face on the bed at Z = 0, Z goes into the part,
# viewer's right = -X, up = +Y, bore axis on X = Y = 0. World frame (assembly, box,
# tray): x = viewer's right, y = away from the viewer (depth), z = up, table at z = 0,
# heart face at y = 0.

import numpy as np, trimesh
from shapely import affinity
from shapely.geometry import box as sbox
from shapely.ops import unary_union
import export_v1 as V1          # proven bore helpers: cyl, cone, slot, stepped_hole

U = V1.U
Dif = V1.Dif

# ---------------------------------------------------------------- heart, heart frame
# Heart frame (from concepts/pixel_r3.py): Yh across (+ = viewer's right), Zh up,
# hole centre (0, 120). House 7x6 HEART map, used exactly.
HEART = [".XX.XX.",
         "XXXXXXX",
         "XXXXXXX",
         ".XXXXX.",
         "..XXX..",
         "...X..."]
CELL, ZTOP, HOLE_Z, SUB = 20.0, 170.0, 120.0, 5.0
T = 6.0                          # heart slab thickness   <- v2 was 18, a leftover
OPEN_Z0 = 18.0                   # cradle open on top from here back   <- v2's value
                                 # (was T); keeps the lip's full ring and v2's air path
GROOVE_W, GROOVE_D, DRIP_D = 1.2, 0.6, 1.0      # v1 heart coupon: read clearly

# ---------------------------------------------------------------- bore (v1 coupon)
LIP_D, LIP_L, MAIN_D = V1.LIP_D, V1.LIP_L, V1.MAIN_D           # 37.6 x 13.55, 39.4
NIP_W, NIP_R, NIP_Z0 = V1.NIP_W, V1.NIP_R, V1.NIP_Z0
SIDE_W, SIDE_R, SIDE_Z0 = V1.SIDE_W, V1.SIDE_R, V1.SIDE_Z0
CHAMF = V1.CHAMF
DEPTH = 51.6                     # cradle length behind the ring face: the gun's pocket
                                 # depth; head is 52.01, so it stands 0.4 proud
OPEN_A0, OPEN_A1 = -105.0, 15.0  # open sector, clock degrees: 8:30 -> 12:30. The gun's
                                 # air slots (rows ~9:20, ~11:40) and top recess are here
RECESS_R, RECESS_Z0 = 22.7, 8.0  # inside the heart: air recess over the intake slots
BOSS_W, BOSS_H = 64.0, 60.0      # cradle block behind the heart: rows 1-3, so it never
                                 # overhangs the heart's outline (row 0 has its cleft)
RIB = 3.0                        # side ribs that drop into the box's grooves
RIB_Z0, RIB_Z1 = 24.0, 30.0      # rib depth behind the face; bottom chamfered 45 deg

H = 120.0                        # bore axis above the table   <- hanging drips end
                                 # 19 above the table, clear of the 12 tray


def cell_box(r, c):
    y0 = (c - 3.5) * CELL
    z1 = ZTOP - r * CELL
    return sbox(y0, z1 - CELL, y0 + CELL, z1)


def heart_poly():
    return unary_union([cell_box(r, c) for r, row in enumerate(HEART)
                        for c, ch in enumerate(row) if ch == "X"])


def drips_hanging():
    z_tip, z_r4 = ZTOP - 6 * CELL, ZTOP - 5 * CELL
    return unary_union([
        sbox(-SUB / 2, z_tip - 26, SUB / 2, z_tip), sbox(-SUB, z_tip - 31, SUB, z_tip - 26),
        sbox(-20 - SUB / 2, z_r4 - 14, -20 + SUB / 2, z_r4), sbox(-20 - SUB, z_r4 - 19, -20 + SUB, z_r4 - 14),
        sbox(20 - SUB / 2, z_r4 - 8, 20 + SUB / 2, z_r4)])


def drips_on_face(stepped):
    cols = [(-10, 22), (-5, 38), (0, 62), (5, 30), (10, 16)]
    rim = stepped.bounds[1]                       # bottom of the pixel frame
    out = []
    for y, L in cols:
        top = rim + 4
        out.append(sbox(y - SUB / 2, top - L, y + SUB / 2, top))
        out.append(sbox(y - SUB, top - L - SUB, y + SUB, top - L))
    return unary_union(out).difference(stepped)


def to_print(poly):
    """Heart frame -> print frame: X = -Yh, Y = Zh - HOLE_Z."""
    return affinity.scale(affinity.translate(poly, 0, -HOLE_Z), xfact=-1, yfact=1, origin=(0, 0))


def sector(r, a0, a1, z0, z1, n=48):
    """Pie slice about the axis, clock angles a0 -> a1 (clockwise from 12:00 as seen
    from the front = toward -X)."""
    from shapely.geometry import Polygon
    a = np.radians(np.linspace(a0, a1, n))
    pts = [(0, 0)] + [(-r * np.sin(t), r * np.cos(t)) for t in a]
    return V1.prism(Polygon(pts), z0, z1)


def rib(side):
    s = 1 if side > 0 else -1
    x0, x1 = s * (BOSS_W / 2 - 0.5), s * (BOSS_W / 2 + RIB)
    pts = []
    for y in (-BOSS_H / 2, BOSS_H / 2):
        pts += [(x0, y, RIB_Z0 - RIB - 0.5), (x0, y, RIB_Z1), (x1, y, RIB_Z0), (x1, y, RIB_Z1)]
    return trimesh.convex.convex_hull(np.array(pts))


def heart():
    body2d = heart_poly().union(drips_hanging())
    stepped = V1.stepped_hole()
    solid = V1.prism(to_print(body2d), 0, T)
    boss = trimesh.creation.box(extents=(BOSS_W, BOSS_H, DEPTH - T + 0.1))
    boss.apply_translation((0, 0, (T - 0.1 + DEPTH) / 2))
    part = U(solid + [boss, rib(1), rib(-1)])

    # face engraving: pixel grooves on the cell edges, a groove round the stepped pixel
    # frame, and drips running down from it
    face = body2d.difference(stepped)
    lines = [sbox(g - GROOVE_W / 2, -10, g + GROOVE_W / 2, 200) for g in np.arange(-70, 71, CELL)]
    lines += [sbox(-80, g - GROOVE_W / 2, 80, g + GROOVE_W / 2) for g in np.arange(50, 171, CELL)]
    frame = stepped.boundary.buffer(GROOVE_W / 2, join_style=2)
    grooves = unary_union(lines).intersection(face).union(frame.intersection(body2d))
    drips = drips_on_face(stepped).intersection(heart_poly()) \
        .difference(sbox(-80, 0, 80, ZTOP - 6 * CELL + 1))   # stop 1 above the point

    cuts = [
        V1.cyl(LIP_D, -1, LIP_L),
        V1.cyl(MAIN_D, LIP_L, DEPTH + 1),
        V1.cone(LIP_D + 2 * CHAMF + 0.02, LIP_D - 0.02, -0.01, CHAMF + 0.01),
        V1.slot(0, NIP_W, NIP_R, NIP_Z0, DEPTH + 1),
        V1.slot(45, SIDE_W, SIDE_R, SIDE_Z0, DEPTH + 1),
        V1.slot(225, SIDE_W, SIDE_R, SIDE_Z0, DEPTH + 1),
    ]
    cuts += sector(RECESS_R, OPEN_A0, OPEN_A1, RECESS_Z0, DEPTH + 1)
    cuts += sector(60, OPEN_A0, OPEN_A1, OPEN_Z0, DEPTH + 1)    # cradle open on top
    cuts += V1.prism(to_print(grooves), -1, GROOVE_D) + V1.prism(to_print(drips), -1, DRIP_D)
    return Dif(part, cuts)


# print frame -> world
TO_WORLD = np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, H], [0, 0, 0, 1]], float)

# ---------------------------------------------------------------- box, world frame
WALL, FLOOR = 5.0, 3.0           # side walls carry the rib grooves
FIT = 0.2                        # each side, boss to wall and rib to groove
IN_HW = BOSS_W / 2 + FIT         # inner half width 32.2 (pod is 57.6 wide)
Y0 = T                           # box front edge touches the heart's back
FRONT_T = 3.0
POD = (57.6, 82.8, 42.2)         # pod housing v9, long axis front to back
POD_Y0 = Y0 + FRONT_T + 15       # 15 in front for the leads to bend
Y1 = POD_Y0 + POD[1] + 2 + 3     # back wall outer face
BOX_TOP = H + BOSS_H / 2         # level with the cradle top, hidden behind rows 0-1
BOSS_BOT = H - BOSS_H / 2        # 90: the cradle rests here
HOSE_Y, HOSE_W, HOSE_Z0 = 45.0, 24.0, H - 10   # open-topped hose slot, both walls
ROCKER_W, ROCKER_H = 44.0, 44.0  # window in the back for the pod's rocker


def bx(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def box():
    ox = IN_HW + WALL
    shell = U([
        bx(-ox, ox, Y0, Y1, 0, FLOOR),                                   # floor
        bx(-ox, -IN_HW, Y0, Y1, 0, BOX_TOP), bx(IN_HW, ox, Y0, Y1, 0, BOX_TOP),   # sides
        bx(-ox, ox, Y1 - 3, Y1, 0, BOX_TOP),                             # back
        bx(-ox, ox, Y0, Y0 + FRONT_T, 0, BOSS_BOT),                      # low front
    ])
    gy0, gy1 = RIB_Z0 - RIB - 0.5 - FIT, RIB_Z1 + FIT
    cuts = []
    for s in (1, -1):
        g0, g1 = sorted((s * (IN_HW - 1), s * (BOSS_W / 2 + RIB + FIT)))
        cuts.append(bx(g0, g1, gy0, gy1, BOSS_BOT, BOX_TOP + 1))           # rib groove
        w0, w1 = sorted((s * (IN_HW - 1), s * (ox + 1)))
        cuts.append(bx(w0, w1, HOSE_Y - HOSE_W / 2, HOSE_Y + HOSE_W / 2, HOSE_Z0, BOX_TOP + 1))
        # strap slots for the pod's two Velcro straps, beside the pod
        for dy in (-14.7, 14.7):
            cy = POD_Y0 + POD[1] / 2 + dy
            cuts.append(bx(*sorted((s * (POD[0] / 2 + 0.4), s * (IN_HW - 0.4))), cy - 7.5, cy + 7.5, -1, FLOOR + 1))
    cuts.append(bx(-ROCKER_W / 2, ROCKER_W / 2, Y1 - 4, Y1 + 1, FLOOR, FLOOR + ROCKER_H))
    drain = trimesh.creation.cylinder(radius=3, height=FLOOR + 2)
    drain.apply_translation((0, Y0 + FRONT_T + 6, FLOOR / 2))
    cuts.append(drain)
    return Dif(shell, cuts)


# ---------------------------------------------------------------- tray, world frame
TRAY = (150.0, 60.0, 12.0)       # under the heart and its drips, stops short of the box


def tray():
    w, d, h = TRAY
    y1 = Y0 - 2
    outer = bx(-w / 2, w / 2, y1 - d, y1, 0, h)
    inner = bx(-w / 2 + 2, w / 2 - 2, y1 - d + 2, y1 - 2, 2, h + 1)
    return Dif(outer, [inner])


if __name__ == "__main__":
    import os
    os.makedirs("versions", exist_ok=True)
    parts = {"heart": heart(), "box": box(), "tray": tray()}
    for n, m in parts.items():
        assert m.is_watertight, n
        out = m.copy()
        if n == "box":
            out.apply_translation((0, -out.bounds[0][1], 0))
        f = f"versions/table-bubbler-v3-{n}.stl"
        out.export(f)
        back = trimesh.load(f)                   # what the slicer sees: merged vertices
        assert back.is_watertight and back.is_winding_consistent, f + " not manifold as STL"
        print(f"{n:6s} extents {np.round(m.extents, 1)}  volume {m.volume / 1000:.0f} cm3")
    hw = parts["heart"].copy(); hw.apply_transform(TO_WORLD)
    print("heart world bounds", np.round(hw.bounds, 1))
    print("box world bounds  ", np.round(parts["box"].bounds, 1))
    print("tray world bounds ", np.round(parts["tray"].bounds, 1))
    print("heart/box overlap cm3",
          round(trimesh.boolean.intersection([hw, parts["box"]], engine="manifold").volume / 1000, 3))
