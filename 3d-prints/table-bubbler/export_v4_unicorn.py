# Table bubbler v4: a remix of the Unicorn Bubble Maker (MakerWorld 1540324,
# Modelicious Creations), for personal use under its MakerWorld Standard licence.
#
# Its files and everything this script writes are gitignored (reference/unicorn/,
# versions/*unicorn*): a remix is still their geometry. Only this script is committed.
#
#   body    their body, 1.35x, the tank cut out, an opening in the back the pod slides
#           through, rails it sits on, a hose hole on the viewer's left, and the head's
#           seat put back at its original size so the unscaled head still fits
#   hooves, tail, lid   1.35x, to match the body
#   head, horn, eyes, pupils, mane, lock ring   print their files as they are (1.0): the
#           head holds the blower and the lock ring holds its ring, sized for the kit
#
# Run from this folder (needs reference/unicorn/stl/ unzipped from the download):
#   uv run --with trimesh --with manifold3d --with scipy --with scikit-image \
#       --with networkx --with rtree --with shapely --with pyvista python export_v4_unicorn.py
#   ->  versions/table-bubbler-v4-unicorn-*.stl, -assembled.png, -cutaway.png
#
# Frame: the body as they laid it out (upright, floor on the bed at Z = 0). The unicorn
# faces -Y; +Z up; the viewer, facing it, has -X on their left.

import glob, os
import numpy as np, trimesh
from scipy import ndimage
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

REF, OUT = 'reference/unicorn/stl', 'versions'
NAME = 'table-bubbler-v4-unicorn'

S = 1.35            # body scale  <- smallest that takes the pod with an opening at the back is 1.34
ANCHOR = np.array([496.5, 120.0, 0.0])   # scale about the floor's centre, so the floor stays at Z 0
WALL = 2.4          # shell left after the tank is cut out, at final size
P = 0.75            # voxel pitch for the body's filled outline
POD = (82.8, 57.6, 42.2)   # pod housing v9, outside (L, W, H)
CLR = 0.5           # pod clearance a side
LEAD = 12.0         # room in front of the pod for its leads to bend up
SLOT_MARGIN = 2.0   # back opening beyond the pod's section, a side
SLOT_CHAMFER = 12.0 # 45 deg corners at the opening's top: the bridge prints shorter
HOSE_D = 10.0       # hose 5 OD goes through by hand
HOSE_SIDE = -1      # -X: the viewer's left, facing the unicorn
SEAT_R = 19.5       # disc of the original seat kept at 1.0 (the scaled flat is ~20 x 22 half-size)
SEAT_DEPTH = 10.0   # how far under the seat the original is kept
RAIL_W = 6.0
HEAD_CLR = 0.3      # the head drops onto its seat along the seat's normal: carved round its path


def load(n):
    return trimesh.load(glob.glob(f'{REF}/obj_{n}_*')[0])


def scaled(m, s, anchor):
    T = np.eye(4); T[:3, :3] *= s; T[:3, 3] = anchor * (1 - s)
    m = m.copy(); m.apply_transform(T); return m


def bool_(op, a, b):
    return getattr(trimesh.boolean, op)([a, b], engine='manifold')


def outline(A):
    """The body filled solid (tank, passage and openings filled), and the distance inward."""
    vg = A.voxelized(P)
    g = np.pad(vg.matrix, 10); origin = vg.translation - 10 * P
    # no closing first: it bridged the seam between the front legs, and the cut-out, measured
    # from the bridge, went through the seam's root. The raw voxels fill the tank just as well
    env = np.zeros_like(g)
    for ax in range(3):                       # fill slice by slice along each axis
        for i in range(g.shape[ax]):
            sl = [slice(None)] * 3; sl[ax] = i
            env[tuple(sl)] |= ndimage.binary_fill_holes(g[tuple(sl)])
    env = ndimage.binary_fill_holes(env)
    return env, ndimage.distance_transform_edt(env) * P, origin


def grid_mesh(mask, origin):
    m = trimesh.voxel.ops.matrix_to_marching_cubes(np.pad(mask, 1), pitch=P)
    m.apply_translation(origin - P)
    trimesh.smoothing.filter_taubin(m, iterations=10)
    if m.volume < 0: m.invert()
    assert m.is_watertight, 'grid mesh not watertight'
    return m


def place_pod(dist, origin):
    """Lowest, then furthest-forward spot (scaled frame) where the lead room and the front 60 %
    of the pod sit inside the walls and the whole pod inside the outline."""
    dx, dz = POD[1] + 2 * CLR, POD[2] + 2 * CLR; Lp = POD[0] + 2 * CLR
    def test(pts, thr):
        u = ANCHOR + (pts - ANCHOR) / S
        ijk = np.round((u - origin) / P).astype(int)
        ok = (ijk >= 0).all(1) & (ijk < np.array(dist.shape)).all(1)
        r = np.zeros(len(u), bool); r[ok] = dist[tuple(ijk[ok].T)] > thr
        return r.all()
    def box(cx, y0, y1, z0, z1, step=2.0):
        xs = np.linspace(cx - dx / 2, cx + dx / 2, int(dx / step) + 2)
        ys = np.linspace(y0, y1, int((y1 - y0) / step) + 2)
        zs = np.linspace(z0, z1, int((z1 - z0) / step) + 2)
        g = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
        lo, hi = g.min(0), g.max(0)
        return g[(np.isclose(g, lo) | np.isclose(g, hi)).any(1)]     # its faces are enough
    for z0 in np.arange(WALL, 60, 0.5):
        for y0 in np.arange(40, 140, 0.5):
            front = box(ANCHOR[0], y0, y0 + LEAD + 0.6 * Lp, z0, z0 + dz)
            whole = box(ANCHOR[0], y0, y0 + LEAD + Lp, z0, z0 + dz)
            if test(front, WALL / S) and test(whole, 0.0):
                return z0, y0, y0 + LEAD, y0 + LEAD + Lp, test
    raise SystemExit('pod does not fit at this scale')


def prism(poly, y0, y1):
    """Extrude an XZ polygon along +Y from y0 to y1."""
    m = trimesh.creation.extrude_polygon(poly, y1 - y0)     # along +Z
    R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])  # Z -> +Y, Y -> -Z
    m.apply_transform(R)
    # the turn sends (x, y, z) to (x, z, -y): extrusion -> +Y, and a polygon y of -Z lands on Z
    if m.volume < 0: m.invert()
    m.apply_translation([0, y0, 0]); return m


def disc_frame(c, n):
    z = n / np.linalg.norm(n); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    T = np.eye(4); T[:3, :3] = np.c_[x, y, z]; T[:3, 3] = c; return T


def seat(A):
    """The original seat, kept at 1.0: the flat the head's neck sits on with its passage
    and screw holes, carried out to SEAT_R so it meets the bigger flat round it."""
    for f, n, a in zip(A.facets, A.facets_normal, A.facets_area):
        if a > 300 and n[2] > 0.95 and abs(n[1] - 0.106) < 0.02: fc, fn = f, n
    c = A.triangles[fc].reshape(-1, 3).mean(0)
    T = disc_frame(c, fn)
    cyl = trimesh.creation.cylinder(radius=SEAT_R, height=SEAT_DEPTH + 2, sections=128)
    cyl.apply_translation([0, 0, -(SEAT_DEPTH + 2) / 2 + 2]); cyl.apply_transform(T)
    kept = bool_('intersection', A, cyl)
    # the plate: the disc, less every hole the original has through its flat
    sec = A.section(plane_origin=c - fn * 0.5, plane_normal=fn)
    p2, to3 = sec.to_2D(to_2D=np.linalg.inv(T), check=False)
    holes = [Polygon(h) for poly in p2.polygons_full for h in poly.interiors]
    plate2 = Point(0, 0).buffer(SEAT_R, 128).difference(unary_union(holes)) if holes else Point(0, 0).buffer(SEAT_R, 128)
    plate = trimesh.creation.extrude_polygon(plate2, WALL)
    plate.apply_translation([0, 0, -WALL]); plate.apply_transform(T)
    return bool_('union', kept, plate), cyl, c, fn, len(holes)


def head_placement(seat_c):
    """The head as found in their files: its neck face on the body's top flat, snout forward
    (0.12 cm3 contact in the original). Returns the 4x4 that puts head file obj_14 on seat_c."""
    B = load(14)
    for f, n, a in zip(B.facets, B.facets_normal, B.facets_area):
        if a > 300 and n[2] < -0.9: fB, nB = f, n
    cB = B.triangles[fB].reshape(-1, 3).mean(0)
    nA = np.array([0, 0.106, 0.994]); nA /= np.linalg.norm(nA)
    snout = np.array([0, .866, .5])
    def frame(n, ref):
        u = ref - n * (ref @ n); u /= np.linalg.norm(u); return np.c_[np.cross(n, u), u, n]
    Rm = frame(-nA, np.array([0, -1., 0])) @ frame(nB, snout).T
    T = np.eye(4); T[:3, :3] = Rm; T[:3, 3] = seat_c - Rm @ cB
    return B, T, nA


def main():
    os.makedirs(OUT, exist_ok=True)
    A = load(13)
    env, dist, origin = outline(A)
    interior = scaled(grid_mesh(dist > WALL / S, origin), S, ANCHOR)
    envm = scaled(grid_mesh(env, origin), S, ANCHOR)
    print('outline', round(envm.volume / 1000, 1), 'cm3; cavity', round(interior.volume / 1000, 1), 'cm3 at x', S)

    z0, ylead, yfront, yback, test = place_pod(dist, origin)
    dx, dz = POD[1] + 2 * CLR, POD[2] + 2 * CLR
    print(f'pod: floor Z {z0:.1f}, lead room from Y {ylead:.1f}, pod Y {yfront:.1f} -> {yback:.1f}')

    body = bool_('difference', scaled(A, S, ANCHOR), interior)

    # seat at 1.0
    seat1, cyl1, c1, n1, nholes = seat(A)
    cs = ANCHOR + S * (c1 - ANCHOR)
    cut = cyl1.copy(); cut.apply_translation(cs - c1)
    body = bool_('difference', body, cut)
    s1 = seat1.copy(); s1.apply_translation(cs - c1)
    body = bool_('union', body, s1)
    print(f'seat: kept at 1.0 round {np.round(cs, 1)}, {nholes} openings through it')

    # the bigger body's lips round the seat rise into the 1.0 head: carve its path down
    B, TH, nseat = head_placement(cs)
    head = B.copy(); head.apply_transform(TH)
    ex = np.cross(nseat, [0, 1, 0]); ex /= np.linalg.norm(ex); ey = np.cross(nseat, ex)
    moves = [nseat * t for t in (0.15, 1.5, 3, 4.5, 6, 9, 12, 16)]
    moves += [nseat * 0.15 + d * HEAD_CLR for d in (ex, -ex, ey, -ey)]
    carve = trimesh.boolean.union([head.copy().apply_translation(m) for m in moves], engine='manifold')
    before = body.volume
    body = bool_('difference', body, carve)
    print(f'head path carved: {(before - body.volume) / 1000:.2f} cm3 of lip')

    # back opening: the pod's section plus a margin, from where the pod first leaves the walls
    W, H = dx + 2 * SLOT_MARGIN, dz + 2 * SLOT_MARGIN
    zb = z0 - SLOT_MARGIN; x0 = ANCHOR[0] - W / 2; c = SLOT_CHAMFER
    sec = Polygon([(x0, -zb), (x0 + W, -zb), (x0 + W, -(zb + H - c)), (x0 + W - c, -(zb + H)),
                   (x0 + c, -(zb + H)), (x0, -(zb + H - c))])
    ystart = yfront
    xs = np.linspace(x0, x0 + W, 20); zs = np.linspace(zb, zb + H, 16)
    for y in np.arange(yfront, yback, 0.5):
        pts = np.stack(np.meshgrid(xs, [y], zs, indexing='ij'), -1).reshape(-1, 3)
        if not test(pts, WALL / S): ystart = y - 1.0; break
    slot = prism(sec, ystart, envm.bounds[1][1] + 20)
    body = bool_('difference', body, slot)
    print(f'back opening: {W:.1f} wide x {H:.1f} high, sill at Z {zb:.1f}, from Y {ystart:.1f}')

    # hose hole, viewer's left, beside the seat's passage, where the side wall is upright
    hy, hz = ANCHOR[1] + S * (105 - ANCHOR[1]), S * 45
    hole = trimesh.creation.cylinder(radius=HOSE_D / 2, height=80, sections=64)
    hole.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    hole.apply_translation([ANCHOR[0] + HOSE_SIDE * 40, hy, hz])
    body = bool_('difference', body, hole)
    print(f'hose hole: D {HOSE_D} at Y {hy:.1f} Z {hz:.1f}, on the -X side')

    # rails under the pod, floor to the pod's underside, kept inside the outline
    rails = []
    for off in (-(dx / 2 - RAIL_W / 2 - 4), 0.0, dx / 2 - RAIL_W / 2 - 4):
        r = trimesh.creation.box([RAIL_W, yback - yfront, z0])
        r.apply_translation([ANCHOR[0] + off, (yfront + yback) / 2, z0 / 2]); rails.append(r)
    rails = bool_('intersection', trimesh.util.concatenate(rails), envm)
    body = bool_('union', body, rails)

    body.apply_translation([0, 0, -body.bounds[0][2]])
    assert body.is_watertight, 'body not watertight'
    body.export(f'{OUT}/{NAME}-body.stl')
    print('body', np.round(body.extents, 1), 'mm,', round(body.volume / 1000, 1), 'cm3')

    for n, tag in ((16, 'hoof-back-1'), (17, 'hoof-back-2'), (18, 'hoof-front-1'), (19, 'hoof-front-2'),
                   (9, 'tail'), (12, 'lid')):
        m = load(n); lo = m.bounds[0]; m = scaled(m, S, np.array([lo[0], lo[1], 0.0]))
        m.export(f'{OUT}/{NAME}-{tag}.stl')

    np.savez(f'{OUT}/{NAME}-layout.npz', head_T=TH, seat=cs, seat1=c1, z0=z0, ylead=ylead, yfront=yfront,
             yback=yback, dx=dx, dz=dz, hose=[ANCHOR[0] + HOSE_SIDE * 60, hy, hz])


if __name__ == '__main__':
    main()
