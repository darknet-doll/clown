# Concept r2 — bubbles from a dripping heart (2026-12-11).
#
# darknetdoll: "maybe it should come out of a heart that is dripping where the hole
# is instead". Blockout renders, not CAD. Same real values as r1 (blower ring
# Ø 37.5, blower body Ø 39.4 × 52, pod v9); bottle is still the 60 × 130 stand-in.
# Reuses r1's helpers (doll_r1.py), so run from this folder:
#   uv run --with pyvista --with trimesh --with shapely --with mapbox-earcut --with rtree --with pillow python heart_r2.py
#   ->  heart-r2-{1..5}-*.png + heart-r2-sheet.png
#
# Frame as r1: X forward (the heart faces +X), Y across, Z up, table at Z = 0.

import numpy as np, pyvista as pv, trimesh
from shapely.geometry import Polygon
from PIL import Image
import doll_r1 as D

RNG = np.random.default_rng(11)

OBSIDIAN = "#1c0d0e"
CRIMSON  = "#7a0c16"
BLOOD    = "#5c0710"
LAVA     = "#ff6a14"
FLAME_HI = "#ffc23a"

HOLE_R = 22.5          # ring Ø 37.5 + room for its sweep, as r1's mouth


class Heart:
    """A puffy heart facing +X: the classic heart curve, lofted through its depth."""

    def __init__(self, c=(0.0, 0.0, 140.0), w=126.0, h=118.0, d=72.0, hole_dz=-8.0):
        t = np.linspace(0, 2 * np.pi, 220)
        hx = 16 * np.sin(t) ** 3
        hy = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
        sy, sz = w / (hx.max() - hx.min()), h / (hy.max() - hy.min())
        self.c, self.d = np.asarray(c, float), d
        self.hole = np.array([c[1], c[2] + hole_dz])
        u = np.linspace(-1, 1, 70)
        s = (1 - u ** 2).clip(0) ** 0.35
        X = c[0] + np.outer(u, np.ones_like(t)) * d / 2
        Y = c[1] + np.outer(s, hx * sy)
        Z = c[2] + np.outer(s, hy * sz)
        self.full = pv.StructuredGrid(X, Y, Z).extract_surface(algorithm="dataset_surface").triangulate()
        self.zmin = c[2] + hy.min() * sz
        self.zmax = c[2] + hy.max() * sz
        self._tm = None

    def x_at(self, y, z, off=0.0):
        if self._tm is None:
            f = self.full.faces.reshape(-1, 4)[:, 1:]
            self._tm = trimesh.Trimesh(self.full.points.copy(), f, process=False)
        loc, _, _ = self._tm.ray.intersects_location([(self.c[0] + 400, y, z)], [(-1, 0, 0)])
        return None if len(loc) == 0 else float(loc[:, 0].max()) + off

    def in_hole(self, p):
        return (p[:, 0] > self.c[0]) & (((p[:, 1] - self.hole[0]) ** 2 + (p[:, 2] - self.hole[1]) ** 2) < HOLE_R ** 2)

    def shell(self):
        return D.keep_cells(self.full, lambda p: ~self.in_hole(p))

    def front(self):
        return self.x_at(self.hole[0] + HOLE_R + 2, self.hole[1])  # just beside the rim


def add_heart(pl, H, color, spec=0.5, rim=LAVA):
    D.matte(pl, H.shell(), color, spec=spec)
    fx = H.front()
    hz = H.hole[1]
    throat = pv.Cylinder(center=(fx - 20, H.hole[0], hz), direction=(1, 0, 0),
                         radius=HOLE_R - 0.5, height=40, capping=False)
    D.matte(pl, throat, "#0a0303")
    lip = pv.ParametricTorus(ringradius=HOLE_R + 1.0, crosssectionradius=2.4)
    lip.rotate_y(90, inplace=True)
    lip.translate((fx - 3, H.hole[0], hz), inplace=True)
    D.glow(pl, lip, rim)
    wheel = pv.Disc(center=(fx - 9, H.hole[0], hz), inner=4, outer=18.75, normal=(1, 0, 0), c_res=60)
    D.matte(pl, wheel, D.WHEEL)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        D.matte(pl, pv.Disc(center=(fx - 8.6, H.hole[0] + 12 * np.cos(a), hz + 12 * np.sin(a)),
                            inner=0, outer=3.4, normal=(1, 0, 0), c_res=24), "#2a2624")


def add_drips(pl, H, color=LAVA, glowing=True, n=6):
    """Drips running down the front from the bottom of the hole, ending in a bead."""
    paint = (lambda m: D.glow(pl, m, color)) if glowing else (lambda m: D.matte(pl, m, color, spec=0.9))
    for y0 in np.linspace(-16, 16, n) + RNG.normal(0, 1.5, n):
        z = H.hole[1] - np.sqrt(max(HOLE_R ** 2 - y0 ** 2, 0)) - 1.0
        y, pts = y0, []
        length = RNG.uniform(14, 48)
        while length > 0:
            x = H.x_at(y, z, 1.6)
            if x is None:
                break
            pts.append((x, y, z))
            z -= 2.0
            y += RNG.normal(0, 0.25)
            length -= 2.0
        if len(pts) < 3:
            continue
        pts = np.array(pts)
        r = RNG.uniform(1.6, 2.6)
        paint(pv.Spline(pts, len(pts) * 3).tube(radius=r, n_sides=10))
        end = pts[-1]
        paint(pv.Sphere(radius=r * 1.55, center=(end[0], end[1], end[2] - r)))
    # Two drops falling off the bottom tip.
    tip = (H.c[0] + 4, H.c[1], H.zmin)
    for k, dz in enumerate((8, 22)):
        paint(pv.Sphere(radius=2.6 - 0.5 * k, center=(tip[0] + 2, tip[1], tip[2] - dz)))


def add_surface_cracks(pl, H, n=6):
    for _ in range(n):
        a = RNG.uniform(0, 2 * np.pi)
        y, z = H.hole[0] + (HOLE_R + 3) * np.cos(a), H.hole[1] + (HOLE_R + 3) * np.sin(a)
        h, pts = a, []
        for _ in range(RNG.integers(8, 16)):
            h += RNG.normal(0, 0.45)
            y += 3.2 * np.cos(h)
            z += 3.2 * np.sin(h)
            x = H.x_at(y, z, 0.9)
            if x is None:
                break
            pts.append((x, y, z))
        if len(pts) > 3:
            D.glow(pl, D.tube(np.array(pts), 0.95))


def flame_poly(w, h, tongues=5, seed=0):
    r = np.random.default_rng(seed)
    xs = np.linspace(-w / 2, w / 2, tongues * 2 + 1)
    top = []
    for i, x in enumerate(xs):
        if i % 2:  # tongue tip
            top.append((x + r.normal(0, w * 0.03), h * r.uniform(0.6, 1.0)))
        else:      # notch
            top.append((x, h * r.uniform(0.15, 0.35) if 0 < i < len(xs) - 1 else 0))
    return Polygon([(-w / 2, 0)] + top[1:-1] + [(w / 2, 0)])


def add_flames(pl, H):
    """Sacred-heart flames out of the top cleft: flat fins, print lying down."""
    base_z = H.zmax - 12
    for k, (w, h, dx, col) in enumerate([(54, 62, -6, LAVA), (38, 44, 2, FLAME_HI), (22, 26, 8, "#fff0b0")]):
        m = trimesh.creation.extrude_polygon(flame_poly(w, h, 4 if k < 2 else 3, seed=k + 3), 4.0)
        v = m.vertices.copy()   # profile (y, z) in its XY, thickness along its Z -> our X
        m.vertices = np.column_stack([H.c[0] + dx + v[:, 2], H.c[1] + v[:, 0], base_z + v[:, 1]])
        D.glow(pl, pv.wrap(m), col)


def add_thorns(pl, H):
    z = H.c[2] + 18
    t = np.linspace(0, 2 * np.pi, 260)
    ry, rx = 58.0, H.d / 2 + 2
    ring = np.column_stack([H.c[0] + rx * np.cos(t), H.c[1] + ry * np.sin(t), z + 3 * np.sin(7 * t)])
    D.matte(pl, pv.Spline(ring, 520).tube(radius=2.4, n_sides=8), "#2b1a10", spec=0.2)
    ring2 = np.column_stack([H.c[0] + rx * np.cos(t + 0.3), H.c[1] + ry * np.sin(t + 0.3), z - 3 * np.sin(7 * t + 1)])
    D.matte(pl, pv.Spline(ring2, 520).tube(radius=2.0, n_sides=8), "#2b1a10", spec=0.2)
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False):
        p = np.array([H.c[0] + rx * np.cos(a), H.c[1] + ry * np.sin(a), z])
        out = np.array([np.cos(a) / rx, np.sin(a) / ry, RNG.normal(0, 0.006)])
        out /= np.linalg.norm(out)
        D.matte(pl, pv.Cone(center=p + out * 5, direction=out, height=10, radius=1.6, resolution=12),
                "#2b1a10", spec=0.2)


def add_vessels(pl, H):
    """Anatomical touches: aorta arch, pulmonary trunk and veins over the top.
    The feed hose can enter through the aorta."""
    cx, cz = H.c[0], H.zmax
    aorta = np.array([(cx + 2, -6, cz - 10), (cx + 4, -4, cz + 26), (cx - 18, 6, cz + 44),
                      (cx - 40, 14, cz + 34), (cx - 52, 18, cz + 10)])
    D.matte(pl, pv.Spline(aorta, 80).tube(radius=10, n_sides=24), "#9a1a22", spec=0.6)
    for dy in (-8, 4, 14):
        br = np.array([(cx - 14 + dy * 0.3, 6 + dy * 0.2, cz + 44), (cx - 12, 4 + dy, cz + 62)])
        D.matte(pl, pv.Spline(br, 20).tube(radius=3.6, n_sides=14), "#9a1a22", spec=0.6)
    pulm = np.array([(cx + 8, 16, cz - 14), (cx + 10, 18, cz + 14), (cx - 6, 30, cz + 28), (cx - 26, 40, cz + 22)])
    D.matte(pl, pv.Spline(pulm, 60).tube(radius=7.5, n_sides=20), "#3b2a6e", spec=0.5)
    vena = np.array([(cx - 10, -34, cz - 20), (cx - 12, -38, cz + 20), (cx - 14, -40, cz + 40)])
    D.matte(pl, pv.Spline(vena, 40).tube(radius=7, n_sides=20), "#3b2a6e", spec=0.5)
    for _ in range(5):   # coronary vessels on the surface
        y, z, h, pts = RNG.uniform(-40, 40), H.zmax - RNG.uniform(5, 20), -np.pi / 2 + RNG.normal(0, .4), []
        for _ in range(RNG.integers(14, 24)):
            h += RNG.normal(0, 0.3)
            y += 3 * np.cos(h); z += 3 * np.sin(h)
            if (y - H.hole[0]) ** 2 + (z - H.hole[1]) ** 2 < (HOLE_R + 4) ** 2:
                break
            x = H.x_at(y, z, 0.8)
            if x is None:
                break
            pts.append((x, y, z))
        if len(pts) > 3:
            D.matte(pl, D.tube(np.array(pts), 1.3), "#3b2a6e", spec=0.5)


def lumpy(H):
    """Anatomical-ish: push the heart into a tilted, lopsided ventricle shape."""
    p = H.full.points
    rel = p - H.c
    rel[:, 1] += 0.18 * rel[:, 2] - 4 * np.sin(rel[:, 2] / 18)
    rel[:, 0] *= 1 + 0.12 * np.sin(rel[:, 1] / 14) * np.cos(rel[:, 2] / 20)
    H.full.points = H.c + rel
    H._tm = None
    return H


def tray(pl, x0=-12, x1=78, w=110):
    t = pv.wrap(trimesh.creation.box(extents=(x1 - x0, w, 8)))
    t.translate(((x0 + x1) / 2, 0, 4), inplace=True)
    D.matte(pl, t, "#120d0e")
    pool = pv.Disc(center=((x0 + x1) / 2 - 18, 0, 8.3), inner=0, outer=16, normal=(0, 0, 1), c_res=40)
    D.glow(pl, pool, "#c4440c")


# ---------------------------------------------------------------- variants
def v_molten(pl):
    H = Heart()
    add_heart(pl, H, OBSIDIAN, spec=0.7)
    add_surface_cracks(pl, H, 8)
    add_drips(pl, H, LAVA, glowing=True, n=7)
    D.add_compact_box(pl)
    tray(pl)


def v_sacred(pl):
    H = Heart()
    add_heart(pl, H, CRIMSON, spec=0.8, rim=FLAME_HI)
    add_flames(pl, H)
    add_thorns(pl, H)
    add_drips(pl, H, LAVA, glowing=True, n=5)
    D.add_chest(pl)
    tray(pl)


def v_anatomical(pl):
    H = lumpy(Heart(w=112, h=118, d=80))
    add_heart(pl, H, "#7d1018", spec=0.85, rim="#c01828")
    add_vessels(pl, H)
    add_drips(pl, H, "#4a030a", glowing=False, n=7)
    D.add_compact_box(pl)
    tray(pl)


def v_doll_heart(pl):
    # The r1 dress doll, mouth stitched shut, holding the heart at her chest.
    old = D.HX, D.HZ, D.MOUTH_Z, D.EYE_Z
    D.HX, D.HZ, D.MOUTH_Z, D.EYE_Z = -55.0, 262.0, 236.0, 274.0
    D.add_dress(pl)
    D.add_head(pl, "bonnet", mouth=False)
    D.HX, D.HZ, D.MOUTH_Z, D.EYE_Z = old
    H = Heart(c=(10.0, 0.0, 150.0), w=112, h=104, d=66)
    add_heart(pl, H, CRIMSON, spec=0.8)
    add_drips(pl, H, LAVA, glowing=True, n=5)


def v_cutaway(pl):
    H = Heart()
    pl.add_mesh(H.full, color=CRIMSON, opacity=0.25, smooth_shading=True)
    fx = H.front()
    D.matte(pl, pv.Disc(center=(fx - 9, 0, H.hole[1]), inner=4, outer=18.75, normal=(1, 0, 0), c_res=60), D.WHEEL)
    D.matte(pl, pv.Cylinder(center=(fx - 9 - 26.5, 0, H.hole[1]), direction=(1, 0, 0), radius=19.7, height=52),
            "#cfcfcf")
    D.add_compact_box(pl, opacity=0.18)
    bx = -64.0
    pl.add_mesh(pv.Cylinder(center=(bx, 0, 65), direction=(0, 0, 1), radius=30, height=130),
                color="#7fd6ff", opacity=0.45, smooth_shading=True)
    D.matte(pl, pv.Cylinder(center=(bx, 0, 136), direction=(0, 0, 1), radius=16, height=12), "#ffffff")
    pod = pv.wrap(trimesh.creation.box(extents=(82.8, 57.6, 42.2)))
    pod.translate((-150, 0, 23.1), inplace=True)
    D.matte(pl, pod, "#4a8f5a")
    nip = (fx - 9 - 12, 0, H.hole[1] + 21)
    spl = pv.Spline(np.array([(bx, 0, 142), (bx + 8, 0, 160), (nip[0] - 14, 0, nip[2] + 12), nip]), 80)
    run = float(np.sum(np.linalg.norm(np.diff(spl.points, axis=0), axis=1)))
    print(f"heart cutaway hose run: {run:.0f} mm")
    D.matte(pl, spl.tube(radius=2.5), "#ffd166")
    tray(pl)
    for pt, txt in [((bx, 0, 115), "bottle (stand-in 60x130: measure)"),
                    ((-150, 0, 58), "pod v9 82.8x57.6x42.2"),
                    ((bx + 10, 0, 185), f"feed hose ~{run:.0f} mm (kit: 50-70)"),
                    ((40, 0, 30), "drip tray: drips run down into it")]:
        pl.add_point_labels([np.array(pt)], [txt], font_size=14, text_color="white",
                            shape_color="#2b0a06", shape_opacity=0.8, point_size=1, always_visible=True)


VARIANTS = [
    ("heart-r2-1-molten.png", "1  Molten heart: obsidian, lava drips (compact box)", v_molten, D.CAM),
    ("heart-r2-2-sacred.png", "2  Sacred heart: flames and thorns (toy chest)", v_sacred,
     [(470, 230, 300), (-70, 0, 120), (0, 0, 1)]),
    ("heart-r2-3-anatomical.png", "3  Anatomical heart: vessels, blood drips (compact box)", v_anatomical,
     [(470, 230, 290), (-70, 0, 120), (0, 0, 1)]),
    ("heart-r2-4-doll-heart.png", "4  Doll holding the heart, mouth stitched (dress)", v_doll_heart,
     [(560, 300, 360), (-50, 0, 150), (0, 0, 1)]),
    ("heart-r2-5-layout-cutaway.png", "5  Layout: heart in front (compact box)", v_cutaway,
     [(-80, 560, 130), (-60, 0, 100), (0, 0, 1)]),
]

if __name__ == "__main__":
    files = []
    for f, t, b, cam in VARIANTS:
        D.render(f, t, b, cam)
        files.append(f)
    ims = [Image.open(f) for f in files[:4]]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 2, h * 2), "#0b0202")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * w, (i // 2) * h))
    sheet.resize((w, h)).save("heart-r2-sheet.png")
    print("wrote heart-r2-sheet.png")
