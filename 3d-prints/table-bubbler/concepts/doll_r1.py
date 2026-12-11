# Concept r1 — inferno creepy doll, blockout renders for review (2026-12-11).
#
# Not CAD and not a spec: rough procedural shapes to compare looks. Real values
# used: blower ring Ø 37.5 (B1), pod v9 outside 82.8 × 57.6 × 42.2. The bottle is
# a STAND-IN (Ø 60 × 130) until darknetdoll measures the real one; head size,
# box sizes and the mouth gape are placeholders too.
#
# Run from this folder:
#   uv run --with pyvista --with trimesh --with shapely --with mapbox-earcut --with pillow python doll_r1.py
#   ->  doll-r1-{1..5}-*.png + doll-r1-sheet.png
#
# Frame: X forward (the doll looks along +X), Y across, Z up, table at Z = 0.

import numpy as np, pyvista as pv, trimesh
from shapely.geometry import Polygon
from PIL import Image, ImageDraw, ImageFont

pv.OFF_SCREEN = True
RNG = np.random.default_rng(7)

PORCELAIN = "#efe6dc"
CHEEK     = "#c96b6f"
HAIR      = "#141015"
BONNET    = "#5a0b12"
LACE      = "#1b1214"
GLOW      = "#ff6a14"
EYE_GLOW  = "#ff1e10"
WOOD      = "#3a1c12"
BRASS     = "#7a5a24"
BLACK     = "#1a1416"
WHEEL     = "#d8d4cc"

# Head: an egg, mouth gaping low on the face.
HX, HZ = 0.0, 150.0          # head centre
RX, RY, RZ = 52.0, 56.0, 66.0
MOUTH_Z, MOUTH_R = HZ - 26.0, 22.5   # ring Ø 37.5 + room for its sweep
EYE_Z, EYE_Y, EYE_RY, EYE_RZ = HZ + 12.0, 22.0, 11.0, 9.0


def front_x(y, z, off=0.0):
    """X on the head's front surface at (y, z), pushed out by off."""
    t = 1 - ((y) / RY) ** 2 - ((z - HZ) / RZ) ** 2
    t = np.clip(t, 0.0, None)
    return HX + (RX + off) * np.sqrt(t)


def ellipsoid(c, r, res=140):
    s = pv.Sphere(radius=1.0, theta_resolution=res, phi_resolution=res)
    s.points *= np.asarray(r)
    s.points += np.asarray(c)
    return s


def keep_cells(mesh, keep_fn):
    cc = mesh.cell_centers().points
    idx = np.where(keep_fn(cc))[0]
    return mesh.extract_cells(idx).extract_surface()


def in_mouth(p):
    return (p[:, 0] > HX) & ((p[:, 1] ** 2 + (p[:, 2] - MOUTH_Z) ** 2) < MOUTH_R ** 2)


def in_eye(p):
    out = np.zeros(len(p), bool)
    for s in (-1, 1):
        out |= (p[:, 0] > HX) & (((p[:, 1] - s * EYE_Y) / EYE_RY) ** 2 +
                                  ((p[:, 2] - EYE_Z) / EYE_RZ) ** 2 < 1)
    return out


def patch(uv_fn, n=40, off=0.6, mask=None):
    """A thin skin on the face: uv_fn maps (s, t) in [-.5, .5]^2 to (y, z)."""
    s, t = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n))
    y, z = uv_fn(s, t)
    x = front_x(y, z, off)
    g = pv.StructuredGrid(x, y, z).extract_surface()
    if mask is not None:
        g = keep_cells(g, lambda p: ~mask(p))
    return g


def crack(y0, z0, steps, heading, surface="head", side_y=None, box=None):
    """Random-walk crack, as points on the head front or on a flat side face."""
    pts, y, z, h = [], y0, z0, heading
    for _ in range(steps):
        h += RNG.normal(0, 0.45)
        y += 3.2 * np.cos(h)
        z += 3.2 * np.sin(h)
        if surface == "head":
            pts.append((front_x(y, z, 0.8), y, z))
        else:  # side face of a box: y fixed, walk in x (stored in y) and z
            pts.append((y, side_y, z))
    return np.array(pts)


def tube(pts, r=0.9):
    return pv.Spline(pts, len(pts) * 3).tube(radius=r, n_sides=8)


def glow(pl, mesh, color=GLOW):
    pl.add_mesh(mesh, color=color, ambient=1.0, diffuse=0.0, specular=0.0)


def matte(pl, mesh, color, spec=0.15, opacity=1.0):
    pl.add_mesh(mesh, color=color, diffuse=0.85, ambient=0.18, specular=spec,
                specular_power=20, smooth_shading=True, opacity=opacity)


def tm(m):
    return pv.wrap(m)


def extrude_side(profile_xz, half_w):
    """Extrude an XZ profile across Y from -half_w to +half_w."""
    m = trimesh.creation.extrude_polygon(Polygon(profile_xz), 2 * half_w)
    # extrude_polygon builds in XY and extrudes along +Z: map (x, y, z) -> (x, z - hw, y)
    v = m.vertices.copy()
    m.vertices = np.column_stack([v[:, 0], v[:, 2] - half_w, v[:, 1]])
    m.invert() if m.volume < 0 else None
    return tm(m)


# ---------------------------------------------------------------- the head
def add_head(pl, hair, mouth=True):
    face = ellipsoid((HX, 0, HZ), (RX, RY, RZ))
    face = keep_cells(face, lambda p: (~in_mouth(p) if mouth else True) & ~in_eye(p))
    matte(pl, face, PORCELAIN, spec=0.45)
    if not mouth:  # stitched shut
        line = np.array([(front_x(y, MOUTH_Z + 6, 0.7), y, MOUTH_Z + 6) for y in np.linspace(-14, 14, 15)])
        matte(pl, tube(line, 0.9), "#2a0a0c")
        for y in np.linspace(-12, 12, 6):
            st = np.array([(front_x(y, z, 0.9), y, z) for z in (MOUTH_Z + 1, MOUTH_Z + 11)])
            matte(pl, pv.Line(st[0], st[1]).tube(radius=0.8), "#2a0a0c")
        add_head_rest(pl, hair)
        return

    add_mouth(pl)
    add_head_rest(pl, hair)


def add_mouth(pl):
    # Mouth: dark throat, lips, the kit's wand wheel a few mm inside.
    mx = front_x(0, MOUTH_Z)
    throat = pv.Cylinder(center=(mx - 18, 0, MOUTH_Z), direction=(1, 0, 0),
                         radius=MOUTH_R - 0.5, height=36, capping=False)
    matte(pl, throat, "#0a0303")
    lips = pv.ParametricTorus(ringradius=MOUTH_R + 1.2, crosssectionradius=2.6)
    lips.rotate_y(90, inplace=True)
    lips.translate((mx - 1.5, 0, MOUTH_Z), inplace=True)
    matte(pl, lips, "#5c0a10", spec=0.5)
    wheel = pv.Disc(center=(mx - 7, 0, MOUTH_Z), inner=4, outer=18.75,
                    normal=(1, 0, 0), c_res=60)
    matte(pl, wheel, WHEEL)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        hole = pv.Disc(center=(mx - 6.6, 12 * np.cos(a), MOUTH_Z + 12 * np.sin(a)),
                       inner=0, outer=3.4, normal=(1, 0, 0), c_res=24)
        matte(pl, hole, "#2a2624")


def add_head_rest(pl, hair):
    # Eyes: hollow sockets, a red ember deep in each.
    for s in (-1, 1):
        ex = front_x(s * EYE_Y, EYE_Z)
        cup = ellipsoid((ex - 7, s * EYE_Y, EYE_Z), (7, EYE_RY, EYE_RZ), res=40)
        matte(pl, cup, "#080202")
        glow(pl, ellipsoid((ex - 5, s * EYE_Y, EYE_Z - 1), (2.5, 3.6, 3.6), res=24), EYE_GLOW)
        brow = np.array([(front_x(s * (EYE_Y + d), EYE_Z + 14 - 0.05 * d * d, 0.8),
                          s * (EYE_Y + d), EYE_Z + 14 - 0.05 * d * d + (4 if s * d > 0 else 0))
                         for d in np.linspace(-9, 10, 12)])
        matte(pl, tube(brow, 0.8), "#2a1a1a")

    # Harlequin diamond over the doll's left eye (viewer's right).
    dy, dz = -EYE_Y, EYE_Z
    diamond = patch(lambda s, t: (dy + 10 * (s - t), dz + 24 * (s + t)), off=0.5,
                    mask=in_eye)
    matte(pl, diamond, "#111111", spec=0.6)

    # Rosy cheeks.
    for s in (-1, 1):
        cheek = patch(lambda a, r: (s * 30 + 7 * (r + .5) * np.cos(2 * np.pi * a),
                                    HZ - 12 + 7 * (r + .5) * np.sin(2 * np.pi * a)), off=0.4)
        matte(pl, cheek, CHEEK, spec=0.2)

    # Cracks in the porcelain, glowing lava through them.
    for y0, z0, h, n in [(10, MOUTH_Z + 20, 1.9, 14), (-30, HZ + 40, -1.2, 16),
                         (34, HZ + 30, -2.0, 11), (-12, MOUTH_Z - 18, -2.6, 9),
                         (38, HZ - 20, -1.6, 10)]:
        p = crack(y0, z0, n, h)
        glow(pl, tube(p, 0.95))
        b = crack(*p[len(p) // 2, 1:], n // 2, h + 1.0)
        glow(pl, tube(b, 0.7))

    if hair == "bob":
        h = ellipsoid((HX - 4, 0, HZ + 4), (RX + 6, RY + 7, RZ + 6))
        bang = lambda p: HZ + 30 + 4 * np.sin(p[:, 1] / 5.0)
        h = keep_cells(h, lambda p: (p[:, 2] > HZ - 34) &
                       ((p[:, 0] < HX + 0.15 * RX) | (p[:, 2] > bang(p))))
        matte(pl, h, HAIR, spec=0.35)
        add_bow(pl, (HX - 6, 44, HZ + 58))
    else:  # bonnet
        h = ellipsoid((HX - 6, 0, HZ + 6), (RX + 8, RY + 11, RZ + 11))
        h = keep_cells(h, lambda p: (p[:, 0] < HX + 0.18 * RX) & (p[:, 2] > HZ - 60))
        matte(pl, h, BONNET, spec=0.25)
        t = np.linspace(0, 2 * np.pi, 220)
        rr = 1 + 0.05 * np.abs(np.sin(9 * t))
        frill = np.column_stack([np.full_like(t, HX + 0.2 * RX),
                                 (RY + 13) * rr * np.cos(t), HZ + 4 + (RZ + 12) * rr * np.sin(t)])
        keep = frill[:, 2] > HZ - 58
        matte(pl, pv.Spline(frill[keep], 400).tube(radius=5.5, n_sides=10), LACE, spec=0.3)
        for s in (-1, 1):
            tie = np.array([(HX + 8, s * 40, HZ - 52), (HX + 22, s * 18, HZ - 70),
                            (HX + 30, s * 6, HZ - 76)])
            matte(pl, tube(tie, 2.6), BONNET)
        add_bow(pl, (HX + 30, 0, HZ - 76), scale=0.6)


def add_bow(pl, c, scale=1.0):
    c = np.asarray(c, float)
    for s in (-1, 1):
        lobe = pv.Cone(center=c + (0, s * 13 * scale, 0), direction=(0, -s, 0),
                       height=26 * scale, radius=12 * scale, resolution=40)
        matte(pl, lobe, "#0c0a0b", spec=0.5)
    matte(pl, pv.Sphere(radius=5 * scale, center=c), "#0c0a0b", spec=0.5)


def add_neck(pl):
    matte(pl, pv.Cylinder(center=(HX - 6, 0, HZ - 70), direction=(0, 0, 1),
                          radius=24, height=30), PORCELAIN, spec=0.4)
    t = np.linspace(0, 2 * np.pi, 300)
    w = 36 + 4 * np.abs(np.sin(12 * t))
    ring = np.column_stack([HX - 6 + w * np.cos(t), w * np.sin(t), np.full_like(t, HZ - 82)])
    matte(pl, pv.Spline(ring, 600).tube(radius=5, n_sides=10), LACE, spec=0.3)


def add_tray(pl):
    tray = tm(trimesh.creation.box(extents=(70, 90, 8)))
    tray.translate((HX + 50, 0, 4), inplace=True)
    matte(pl, tray, "#120d0e")


# ---------------------------------------------------------------- the boxes
def side_cracks(pl, x0, x1, z1, half_w):
    for s in (-1, 1):
        for _ in range(3):
            pts, x, z, h = [], RNG.uniform(x0 + 20, x1 - 20), RNG.uniform(8, 30), RNG.uniform(1.2, 1.9)
            for _ in range(RNG.integers(10, 18)):
                h += RNG.normal(0, 0.4); x += 4 * np.cos(h); z += 4 * np.sin(h)
                if z > z1 - 8: break
                pts.append((x, s * (half_w + 0.6), z))
            if len(pts) > 3:
                glow(pl, tube(np.array(pts), 1.1))


def add_compact_box(pl, opacity=1.0):
    prof = [(-225, 0), (-20, 0), (-20, 118), (-225, 172)]
    box = extrude_side(prof, 68)
    matte(pl, box, BLACK, opacity=opacity)
    if opacity == 1.0:
        side_cracks(pl, -225, -20, 118, 68)
        cap = pv.Cylinder(center=(-130, 0, 148.5), direction=(0.26, 0, 0.97), radius=26, height=4)
        matte(pl, cap, "#2a0f0c")
        glow(pl, pv.ParametricTorus(ringradius=26.5, crosssectionradius=1.1)
             .rotate_y(15).translate((-130, 0, 150.6)))


def add_chest(pl):
    body = tm(trimesh.creation.box(extents=(190, 144, 118)))
    body.translate((-112, 0, 59), inplace=True)
    matte(pl, body, WOOD, spec=0.1)
    lid = pv.Cylinder(center=(-112, 0, 118), direction=(1, 0, 0), radius=72,
                      height=190, resolution=80)
    lid = keep_cells(lid, lambda p: p[:, 2] > 118.5)
    lid.points[:, 2] = 118 + (lid.points[:, 2] - 118) * 0.55
    matte(pl, lid, WOOD, spec=0.1)
    for x in (-190, -34):
        band = tm(trimesh.creation.box(extents=(9, 147, 120)))
        band.translate((x, 0, 60), inplace=True)
        matte(pl, band, BRASS, spec=0.6)
        arc = pv.Cylinder(center=(x, 0, 118), direction=(1, 0, 0), radius=73.5,
                          height=9, resolution=80)
        arc = keep_cells(arc, lambda p: p[:, 2] > 118.5)
        arc.points[:, 2] = 118 + (arc.points[:, 2] - 118) * 0.56
        matte(pl, arc, BRASS, spec=0.6)
    # Lava seeping from under the lid, and a glowing keyhole on the side.
    for s in (-1, 1):
        seam = np.array([(x, s * 72.4, 118.5 + 1.5 * np.sin(x / 9)) for x in np.linspace(-205, -20, 60)])
        glow(pl, tube(seam, 1.3))
        for x0 in RNG.uniform(-195, -50, 4):
            drip = np.array([(x0, s * 72.6, 118), (x0 + RNG.normal(0, 1), s * 72.6, 118 - RNG.uniform(10, 26))])
            glow(pl, pv.Line(drip[0], drip[1]).tube(radius=1.4))
        kh = pv.Disc(center=(-112, s * 72.5, 80), inner=0, outer=5, normal=(0, 1, 0))
        glow(pl, kh)
        slot = tm(trimesh.creation.box(extents=(4, 1, 11)))
        slot.translate((-112, s * 72.5, 72), inplace=True)
        glow(pl, slot)


def add_dress(pl):
    # Bell skirt; the head sits on a bodice on top. Bottle goes on a shelf inside.
    skirt = pv.Cylinder(center=(-70, 0, 60), direction=(0, 0, 1), radius=1, height=120,
                        resolution=90, capping=True)
    p = skirt.points
    frac = (p[:, 2] - 0) / 120.0
    r = 112 - 62 * frac
    ang = np.arctan2(p[:, 1], p[:, 0] + 70)
    rad = np.hypot(p[:, 0] + 70, p[:, 1])
    scale = np.where(rad > 1e-6, r / np.maximum(rad, 1e-6), 0)
    p[:, 0] = -70 + (p[:, 0] + 70) * scale
    p[:, 1] = p[:, 1] * scale
    matte(pl, skirt, LACE, spec=0.25)
    for z, rr in [(6, 113), (44, 99), (82, 83)]:
        t = np.linspace(0, 2 * np.pi, 300)
        w = rr + 3 * np.abs(np.sin(14 * t))
        ring = np.column_stack([-70 + w * np.cos(t), w * np.sin(t), np.full_like(t, z)])
        matte(pl, pv.Spline(ring, 600).tube(radius=5, n_sides=10), BONNET, spec=0.3)
    # Glowing lace diamonds on the skirt.
    for z in (24, 62, 100):
        rr = 112 - 62 * z / 120.0
        for a in np.linspace(-1.0, 1.0, 5):
            c = (-70 + (rr + 0.8) * np.cos(a), (rr + 0.8) * np.sin(a), z)
            d = pv.Disc(center=c, inner=0, outer=5.5, normal=(np.cos(a), np.sin(a), 0), c_res=4)
            glow(pl, d)
    bodice = ellipsoid((-30, 0, 150), (40, 46, 40))
    matte(pl, bodice, BONNET, spec=0.2)


# ---------------------------------------------------------------- cutaway extras
def add_head_ghost(pl):
    pl.add_mesh(ellipsoid((HX, 0, HZ), (RX, RY, RZ)), color=PORCELAIN, opacity=0.22,
                smooth_shading=True)
    mx = front_x(0, MOUTH_Z)
    matte(pl, pv.Disc(center=(mx - 7, 0, MOUTH_Z), inner=4, outer=18.75,
                      normal=(1, 0, 0), c_res=60), WHEEL)


def add_internals(pl):
    bottle = pv.Cylinder(center=(-88, 0, 65), direction=(0, 0, 1), radius=30, height=130)
    pl.add_mesh(bottle, color="#7fd6ff", opacity=0.45, smooth_shading=True)
    cap = pv.Cylinder(center=(-88, 0, 136), direction=(0, 0, 1), radius=16, height=12)
    matte(pl, cap, "#ffffff")
    pod = tm(trimesh.creation.box(extents=(82.8, 57.6, 42.2)))
    pod.translate((-176, 0, 21.1 + 2), inplace=True)
    matte(pl, pod, "#4a8f5a")
    blower = pv.Cylinder(center=(front_x(0, MOUTH_Z) - 34, 0, MOUTH_Z), direction=(1, 0, 0),
                         radius=19.7, height=52)
    matte(pl, blower, "#cfcfcf")
    # Nipple ~12 behind the ring face (gun groove 1.3 -> 22), on top of the head.
    nip = (front_x(0, MOUTH_Z) - 7 - 12, 0, MOUTH_Z + 21)
    hose = np.array([(-88, 0, 142), (-75, 0, 158), (-35, 0, 160), nip])
    spl = pv.Spline(hose, 80)
    run = float(np.sum(np.linalg.norm(np.diff(spl.points, axis=0), axis=1)))
    matte(pl, spl.tube(radius=2.5), "#ffd166")
    print(f"hose run in the cutaway: {run:.0f} mm")
    lbl = [(np.array([-88, 0, 120]), "bottle (stand-in 60x130: measure)"),
           (np.array([-176, 0, 60]), "pod v9 82.8x57.6x42.2"),
           (np.array([-30, 0, 175]), f"feed hose ~{run:.0f} mm (kit: 50-70)"),
           (np.array([50, 0, 60]), "drip tray")]
    for pt, txt in lbl:
        pl.add_point_labels([pt], [txt], font_size=14, text_color="white",
                            shape_color="#2b0a06", shape_opacity=0.8, point_size=1,
                            always_visible=True)


# ---------------------------------------------------------------- render
CAM = [(430, 190, 250), (-75, 0, 100), (0, 0, 1)]


def render(fname, title, build, cam=CAM):
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1100))
    pl.set_background("#0b0202", top="#2e0b06")
    pl.remove_all_lights()
    pl.add_light(pv.Light(position=(420, 260, 420), focal_point=(-60, 0, 100), intensity=0.95))
    pl.add_light(pv.Light(position=(300, -280, -60), focal_point=(-60, 0, 100),
                          color=(1.0, 0.45, 0.15), intensity=0.55))
    pl.add_light(pv.Light(position=(-400, -100, 300), focal_point=(-60, 0, 100),
                          color=(0.9, 0.15, 0.1), intensity=0.5))
    floor = pv.Plane(center=(-60, 0, -0.5), direction=(0, 0, 1), i_size=700, j_size=700)
    pl.add_mesh(floor, color="#140606", ambient=0.3, diffuse=0.6)
    build(pl)
    pl.add_text(title, position="upper_left", font_size=15, color="#f6dccb")
    pl.camera_position = cam
    pl.camera.zoom(0.95)
    pl.screenshot(fname)
    pl.close()
    print("wrote", fname)


VARIANTS = [
    ("doll-r1-1-bob-compact.png", "1  Bob + compact box",
     lambda pl: (add_head(pl, "bob"), add_neck(pl), add_compact_box(pl), add_tray(pl))),
    ("doll-r1-2-bob-chest.png", "2  Bob + toy chest",
     lambda pl: (add_head(pl, "bob"), add_neck(pl), add_chest(pl), add_tray(pl))),
    ("doll-r1-3-bonnet-chest.png", "3  Bonnet + toy chest",
     lambda pl: (add_head(pl, "bonnet"), add_neck(pl), add_chest(pl), add_tray(pl))),
    ("doll-r1-4-bonnet-dress.png", "4  Bonnet + dress (bottle on a shelf inside)",
     None),
    ("doll-r1-5-layout-cutaway.png", "5  Layout: what sits where (bob + compact)",
     lambda pl: (add_head_ghost(pl), add_compact_box(pl, opacity=0.18),
                 add_internals(pl), add_tray(pl))),
]


def dress_variant(pl):
    # Lift the head onto the bodice for the dress version.
    global HZ, MOUTH_Z, EYE_Z
    old = HZ, MOUTH_Z, EYE_Z
    HZ, MOUTH_Z, EYE_Z = 222.0, 196.0, 234.0
    add_dress(pl)
    add_head(pl, "bonnet")
    HZ, MOUTH_Z, EYE_Z = old


if __name__ == "__main__":
    VARIANTS[3] = (VARIANTS[3][0], VARIANTS[3][1], dress_variant)
    files = []
    for f, t, b in VARIANTS:
        cam = CAM
        if "dress" in f:
            cam = [(520, 260, 330), (-60, 0, 135), (0, 0, 1)]
        if "cutaway" in f:
            cam = [(-80, 560, 130), (-80, 0, 100), (0, 0, 1)]
        render(f, t, b, cam)
        files.append(f)
    # Contact sheet of the four looks.
    ims = [Image.open(f) for f in files[:4]]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 2, h * 2), "#0b0202")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * w, (i // 2) * h))
    sheet = sheet.resize((w, h))
    sheet.save("doll-r1-sheet.png")
    print("wrote doll-r1-sheet.png")
