# v5: the v3 pixel heart in front, holding the blower with the Unicorn Bubble Maker's mouth
# mount instead of our bore and cradle; our box behind it with its back open for the pod.
# Asked 2026-12-11 (darknetdoll): "its the same front design we want"; picked "heart face,
# Unicorn mount" and "our box, bigger back".
#
#   heart   v3's heart (slab 6, drips, grooves, ribs), with a Ø 56.2 hole and, fused into it,
#           the Unicorn head's mouth: its face (Ø 56, Ø 45 opening, lug notches, 3 screw
#           holes for the lock ring) and the tube behind it (Ø 46 inside, intake slots), 30
#           deep, clocked as it sits on the unicorn. Their lock ring (obj_20, 1.0) screws on
#           the front and grips the kit ring (its bore is 37.6, our v1 lip). The cradle block
#           is gone; two side cheeks carry the ribs, so the tube's intake slots stay open.
#           Contains their geometry, so the STL is gitignored (name has "unicorn")
#   box     v3's box with the back opened for the pod (rocker window -> full opening) and the
#           hose slot on the viewer's left only. Ours: committed
#   tray    unchanged: print versions/table-bubbler-v3-tray.stl
#
# Run from this folder (needs reference/unicorn/stl/ for the heart):
#   uv run --with trimesh --with manifold3d --with shapely --with mapbox-earcut --with scipy \
#       --with scikit-image --with rtree --with networkx --with pyvista python export_v5.py
#   ->  versions/table-bubbler-v5-heart-unicorn-mouth.stl, versions/table-bubbler-v5-box.stl,
#       versions/table-bubbler-v5-unicorn-lockring-bt2x8.stl (their lock ring, recesses deepened)
#
# Frames as v3: heart print frame (face on the bed at Z 0, Z into the part, viewer's right
# = -X, up = +Y, bore axis X = Y = 0); world (x = viewer's right, y = depth, z = up).

import glob
import numpy as np, trimesh
from shapely.geometry import Point, box as sbox
from shapely.ops import unary_union
import export_v1 as V1
import export_v3 as V3
import export_v4_unicorn as V4

U, Dif = V1.U, V1.Dif
REF = 'reference/unicorn/stl'

MOUTH_C = np.array([575.7, 77.9, 51.1])   # their mouth face circle (Ø 56.0), fitted 1 behind the face
MOUTH_N = np.array([0, .866, .5])         # out of the head, their frame
MOUTH_R = 28.1                            # face Ø 56.0 + 0.1 a side
MOUTH_D = 30.0                            # tube kept to here behind the face: past this their
                                          # tube joins the head's chin
FRAME_R = 30.0                            # pixel frame round the hole, outside the lock ring
                                          # flange (Ø 58.8)   <- v3's 22.5 would sit under it
CHEEK_Z1 = V3.RIB_Z1 + 2                  # cheeks only as deep as the ribs need
BACK_CHAMFER = 12.0                       # back opening's top corners, 45 deg
BACK_MARGIN = 3.0                         # back opening over the pod's height
HOSE_SIDES = (-1,)                        # world -x: the viewer's left
RING_UNDER_HEAD = 2.4                     # lock ring left under each screw head
                                          # <- BT2x8 (the arm's bubble holder screws, AA019):
                                          # their ring has 7.6 under the head, so an 8 mm screw
                                          # reached 0.4 into the mouth's pilot. Now 5.6 bite
                                          # into the Ø 1.9 x 8.4 pilot
HEAD_POCKET_D = 4.2                       # their head recess (BT2 head is Ø 3.5)


def mouth():
    """Their mouth face and tube, in the heart's print frame, clocked as on the unicorn."""
    B, T, _ = V4.head_placement(np.zeros(3))
    up = T[:3, :3].T @ np.array([0, 0, 1.0])         # world up, in their head frame
    # the face plane fitted to the face's own vertices: the rounded normal tilted it 0.26
    # deg, lifting one side 0.25 off the bed (Bambu: "floating cantilever")
    for fc, fn, fa in zip(B.facets, B.facets_normal, B.facets_area):
        if fa > 900 and fn @ MOUTH_N > 0.99: face = B.vertices[np.unique(B.faces[fc])]
    ctr = face.mean(0); nrm = np.linalg.svd(face - ctr)[2][2]; nrm *= np.sign(nrm @ MOUTH_N)
    f = -nrm                                         # into the head = into the heart (+Z)
    u = up - (up @ f) * f; u /= np.linalg.norm(u)
    r = np.cross(f, u)                               # viewer's right
    centre = MOUTH_C + MOUTH_N * 1.0                 # the Ø 56 circle's centre, on the face
    centre = centre - ((centre - ctr) @ nrm) * nrm   # ...exactly on the fitted plane
    M = np.eye(4); M[:3, :3] = np.vstack([-r, u, f]); M[:3, 3] = -M[:3, :3] @ centre
    head = B.copy(); head.apply_transform(M)
    keep = V1.cyl(2 * MOUTH_R, 0.0, MOUTH_D, sections=180)
    m = trimesh.boolean.intersection([head, keep], engine='manifold')
    lost = trimesh.boolean.intersection([head, V1.cyl(2 * MOUTH_R, -5, 0)], engine='manifold')
    print(f'mouth: {m.volume / 1000:.1f} cm3 kept; {lost.volume:.1f} mm3 in front of the face trimmed')
    return m


def stepped(R):
    sq, n = [], int(np.ceil(R / V3.SUB)) + 1
    for i in range(-n, n):
        for j in range(-n, n):
            b = sbox(i * V3.SUB, V3.HOLE_Z + j * V3.SUB, (i + 1) * V3.SUB, V3.HOLE_Z + (j + 1) * V3.SUB)
            if b.intersects(Point(0, V3.HOLE_Z).buffer(R - 0.01, 64)):
                sq.append(b)
    return unary_union(sq)


def heart():
    body2d = V3.heart_poly().union(V3.drips_hanging())
    st = stepped(FRAME_R)
    solid = V1.prism(V3.to_print(body2d), 0, V3.T)
    cheeks = []
    for s in (1, -1):
        x0, x1 = sorted((s * (MOUTH_R + 0.5), s * V3.BOSS_W / 2))
        b = trimesh.creation.box(extents=(x1 - x0, V3.BOSS_H, CHEEK_Z1 - V3.T + 0.1))
        b.apply_translation(((x0 + x1) / 2, 0, (V3.T - 0.1 + CHEEK_Z1) / 2)); cheeks.append(b)
    part = U(solid + cheeks + [V3.rib(1), V3.rib(-1)])

    face = body2d.difference(st)
    lines = [sbox(g - V3.GROOVE_W / 2, -10, g + V3.GROOVE_W / 2, 200) for g in np.arange(-70, 71, V3.CELL)]
    lines += [sbox(-80, g - V3.GROOVE_W / 2, 80, g + V3.GROOVE_W / 2) for g in np.arange(50, 171, V3.CELL)]
    frame = st.boundary.buffer(V3.GROOVE_W / 2, join_style=2)
    grooves = unary_union(lines).intersection(face).union(frame.intersection(body2d))
    grooves = grooves.buffer(0.02, join_style=2)   # the R30 frame touches cell grooves at
                                                   # points; extruded, those are 4-face edges
    grooves = grooves.intersection(body2d.buffer(-1.0, join_style=2))   # grid lines on the
                                                   # outline left a 0.6 lip with nothing under
                                                   # it all round (Bambu: floating cantilever)
    drips = V3.drips_on_face(st).intersection(V3.heart_poly()) \
        .difference(sbox(-80, 0, 80, V3.ZTOP - 6 * V3.CELL + 1))

    cuts = [V1.cyl(2 * MOUTH_R, -1, MOUTH_D + 0.01, sections=180)]
    cuts += V1.prism(V3.to_print(grooves), -1, V3.GROOVE_D) + V1.prism(V3.to_print(drips), -1, V3.DRIP_D)
    return U([Dif(part, cuts), mouth()])


def lockring():
    """Their lock ring, with the 3 screw-head recesses deepened for BT2x8."""
    R = trimesh.load(glob.glob(f'{REF}/obj_20_*')[0])
    R.apply_translation(-np.r_[R.bounds.mean(0)[:2], 0])
    sec = R.section(plane_origin=[0, 0, 4.0], plane_normal=[0, 0, 1])
    cs = [e.mean(0)[:2] for e in sec.discrete
          if np.linalg.norm(e - e.mean(0), axis=1).mean() < 1.5 and np.linalg.norm(e.mean(0)[:2]) > 20]
    assert len(cs) == 3, cs
    cuts = []
    for c in cs:
        k = V1.cyl(HEAD_POCKET_D, RING_UNDER_HEAD, R.bounds[1][2] + 1); k.apply_translation((c[0], c[1], 0)); cuts.append(k)
    print(f'lock ring: 3 head recesses deepened to {RING_UNDER_HEAD} above its flange face')
    return Dif(R, cuts)


def bx(x0, x1, y0, y1, z0, z1):
    return V3.bx(x0, x1, y0, y1, z0, z1)


def box():
    IN_HW, WALL, FLOOR, Y0, Y1, BOX_TOP = V3.IN_HW, V3.WALL, V3.FLOOR, V3.Y0, V3.Y1, V3.BOX_TOP
    ox = IN_HW + WALL
    shell = U([
        bx(-ox, ox, Y0, Y1, 0, FLOOR),
        bx(-ox, -IN_HW, Y0, Y1, 0, BOX_TOP), bx(IN_HW, ox, Y0, Y1, 0, BOX_TOP),
        bx(-ox, ox, Y1 - 3, Y1, 0, BOX_TOP),
        bx(-ox, ox, Y0, Y0 + V3.FRONT_T, 0, V3.BOSS_BOT),
    ])
    gy0, gy1 = V3.RIB_Z0 - V3.RIB - 0.5 - V3.FIT, V3.RIB_Z1 + V3.FIT
    cuts = []
    for s in (1, -1):
        g0, g1 = sorted((s * (IN_HW - 1), s * (V3.BOSS_W / 2 + V3.RIB + V3.FIT)))
        cuts.append(bx(g0, g1, gy0, gy1, V3.BOSS_BOT, BOX_TOP + 1))
        for dy in (-14.7, 14.7):
            cy = V3.POD_Y0 + V3.POD[1] / 2 + dy
            cuts.append(bx(*sorted((s * (V3.POD[0] / 2 + 0.4), s * (IN_HW - 0.4))), cy - 7.5, cy + 7.5, -1, FLOOR + 1))
    for s in HOSE_SIDES:
        w0, w1 = sorted((s * (IN_HW - 1), s * (ox + 1)))
        cuts.append(bx(w0, w1, V3.HOSE_Y - V3.HOSE_W / 2, V3.HOSE_Y + V3.HOSE_W / 2, V3.HOSE_Z0, BOX_TOP + 1))
    # back: open the whole inside width, floor to the pod's top + margin, top corners chamfered
    from shapely.geometry import Polygon
    w, z0, z1, c = IN_HW, FLOOR, FLOOR + V3.POD[2] + BACK_MARGIN, BACK_CHAMFER
    poly = Polygon([(-w, z0), (w, z0), (w, z1 - c), (w - c, z1), (-w + c, z1), (-w, z1 - c)])
    door = trimesh.creation.extrude_polygon(poly, 6.0)            # XY polygon, along +Z
    door.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))  # Y -> Z
    door.apply_translation((0, Y1 + 1.5, 0))
    cuts.append(door)
    drain = trimesh.creation.cylinder(radius=3, height=FLOOR + 2)
    drain.apply_translation((0, Y0 + V3.FRONT_T + 6, FLOOR / 2))
    cuts.append(drain)
    print(f'back opening {2 * w:.1f} wide x {z1 - z0:.1f} high (pod {V3.POD[0]} x {V3.POD[2]}), '
          f'top bridges {2 * (w - c):.1f}')
    return Dif(shell, cuts)


if __name__ == '__main__':
    import os
    os.makedirs('versions', exist_ok=True)
    parts = {'heart-unicorn-mouth': heart(), 'box': box(), 'unicorn-lockring-bt2x8': lockring()}
    for n, m in parts.items():
        assert m.is_watertight, n
        out = m.copy()
        if n == 'box':
            out.apply_translation((0, -out.bounds[0][1], 0))
        f = f'versions/table-bubbler-v5-{n}.stl'
        out.export(f)
        back = trimesh.load(f)
        assert back.is_watertight and back.is_winding_consistent, f + ' not manifold as STL'
        print(f'{n:20s} extents {np.round(m.extents, 1)}  volume {m.volume / 1000:.0f} cm3')
    hw = parts['heart-unicorn-mouth'].copy(); hw.apply_transform(V3.TO_WORLD)
    print('heart/box overlap cm3',
          round(trimesh.boolean.intersection([hw, parts['box']], engine='manifold').volume / 1000, 3))
