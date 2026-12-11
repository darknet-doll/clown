# Concept r3 — pixel heart (2026-12-11).
#
# darknetdoll: "make it a pixelated heart, what would be the easiest to print well?"
# The heart is the house 7x6 pixel heart (hexcode-aesthetic skill, HEART map, used
# exactly, never redrawn) at 20 mm cells: 140 x 120. Blockouts, not CAD.
# Real values as r1/r2: blower ring Ø 37.5, body Ø 39.4 x 52, pod v9. Bottle is still
# the 60 x 130 stand-in.
#
#   uv run --with pyvista --with trimesh --with shapely --with mapbox-earcut --with pillow python pixel_r3.py
#   ->  pixel-r3-{1..4}-*.png + pixel-r3-sheet.png
#
# Frame as r1: X forward, Y across, Z up, table at Z = 0. The heart's front face is X = 0.

import numpy as np, pyvista as pv, trimesh
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from PIL import Image
import doll_r1 as D

HEART = [            # hexcode_palette.HEART — do not redraw
    ".XX.XX.",
    "XXXXXXX",
    "XXXXXXX",
    ".XXXXX.",
    "..XXX..",
    "...X...",
]
CELL = 20.0
ZTOP = 170.0
T = 18.0                       # facade thickness
HOLE_R = 22.5                  # ring Ø 37.5 + room for its sweep
HOLE_Z = ZTOP - 2.5 * CELL     # centre of row 2: 120
SUB = 5.0                      # drip / stepped-hole pixel, a quarter cell

OBSIDIAN = "#1c0d0e"
CRIMSON = "#8a0f1c"
DEEP = "#4e0610"
BRIGHT = "#d81e2c"
HILITE = "#ffd9d2"
LAVA = "#ff6a14"


def cell_box(r, c):
    y0 = (c - 3.5) * CELL
    z1 = ZTOP - r * CELL
    return sbox(y0, z1 - CELL, y0 + CELL, z1)


def heart_poly():
    return unary_union([cell_box(r, c) for r, row in enumerate(HEART)
                        for c, ch in enumerate(row) if ch == "X"])


def round_hole():
    return Point(0, HOLE_Z).buffer(HOLE_R, 64)


def stepped_hole():
    """Quarter-cell squares that touch the round clearance: a pixel circle that
    still contains the full Ø 45."""
    sq = []
    n = int(np.ceil(HOLE_R / SUB)) + 1
    for i in range(-n, n):
        for j in range(-n, n):
            b = sbox(i * SUB, HOLE_Z + j * SUB, (i + 1) * SUB, HOLE_Z + (j + 1) * SUB)
            if b.intersects(round_hole().buffer(-0.01)):
                sq.append(b)
    return unary_union(sq)


def drips_on_face():
    """Pixel drips running down the front from the bottom of the hole."""
    cols = [(-10, 22), (-5, 38), (0, 62), (5, 30), (10, 16)]   # (y of column, length)
    out = []
    for y, L in cols:
        top = HOLE_Z - np.sqrt(max(HOLE_R ** 2 - (y + SUB / 2) ** 2, 0)) + 2
        out.append(sbox(y - SUB / 2 + SUB / 2 - SUB / 2, top - L, y + SUB / 2, top))
        out.append(sbox(y - SUB, top - L - SUB, y + SUB, top - L))   # the bead
    return unary_union(out)


def drips_hanging():
    """Drips that hang below the silhouette, joined to it (nothing floats)."""
    z_tip = ZTOP - 6 * CELL          # 50
    z_r4 = ZTOP - 5 * CELL           # 70: bottom of row 4
    hang = [sbox(-SUB / 2, z_tip - 26, SUB / 2, z_tip), sbox(-SUB, z_tip - 31, SUB, z_tip - 26),
            sbox(-20 - SUB / 2, z_r4 - 14, -20 + SUB / 2, z_r4), sbox(-20 - SUB, z_r4 - 19, -20 + SUB, z_r4 - 14),
            sbox(20 - SUB / 2, z_r4 - 8, 20 + SUB / 2, z_r4)]
    return unary_union(hang)


def extrude_yz(poly, x_front, depth):
    """Extrude a (y, z) polygon backwards from x_front by depth."""
    polys = getattr(poly, "geoms", [poly])
    meshes = []
    for p in polys:
        m = trimesh.creation.extrude_polygon(p, depth)
        v = m.vertices.copy()   # (y, z, w)
        m.vertices = np.column_stack([x_front - v[:, 2], v[:, 0], v[:, 1]])
        m.invert()              # the X mirror flips winding
        meshes.append(m)
    return pv.wrap(trimesh.util.concatenate(meshes))


def flat(pl, mesh, color, spec=0.25):
    pl.add_mesh(mesh, color=color, diffuse=0.85, ambient=0.2, specular=spec,
                specular_power=25, smooth_shading=False)


def wheel(pl, x):
    D.matte(pl, pv.Disc(center=(x, 0, HOLE_Z), inner=4, outer=18.75, normal=(1, 0, 0), c_res=60), D.WHEEL)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        D.matte(pl, pv.Disc(center=(x + 0.4, 12 * np.cos(a), HOLE_Z + 12 * np.sin(a)),
                            inner=0, outer=3.4, normal=(1, 0, 0), c_res=24), "#2a2624")
    D.matte(pl, pv.Cylinder(center=(x - 6, 0, HOLE_Z), direction=(1, 0, 0), radius=HOLE_R - 0.3,
                            height=2 * T, capping=False), "#0a0303")


def box(pl, half_w=92, opacity=1.0, front=-T):
    prof = [(-200, 0), (front, 0), (front, 150), (-200, 176)]
    b = D.extrude_side(prof, half_w)
    D.matte(pl, b, D.BLACK, opacity=opacity)
    if opacity == 1.0:
        D.side_cracks(pl, -200, front, 150, half_w)
        cx, cy = -50.0, 50.0       # refill cap over the bottle
        ztop = 150 + 26 * (front - cx) / (front + 200)
        D.matte(pl, pv.Cylinder(center=(cx, cy, ztop + 1), direction=(0.14, 0, 0.99), radius=20, height=4), "#2a0f0c")


def tray(pl):
    t = pv.wrap(trimesh.creation.box(extents=(90, 150, 8)))
    t.translate((27, 0, 4), inplace=True)
    D.matte(pl, t, "#120d0e")
    D.glow(pl, pv.Disc(center=(14, 0, 8.3), inner=0, outer=14, normal=(0, 0, 1), c_res=4), "#c4440c")


# ---------------------------------------------------------------- variants
def v_flat(pl):
    """1. Flat facade, printed face-down. Drips are translucent through-bodies,
    lit from behind; everything else one colour."""
    body = heart_poly().difference(round_hole()).difference(drips_on_face())
    flat(pl, extrude_yz(body, 0, T), CRIMSON, spec=0.5)
    D.glow(pl, extrude_yz(drips_on_face().union(drips_hanging()), 0, T), LAVA)
    D.glow(pl, extrude_yz(round_hole().buffer(2.4).difference(round_hole()), 0.2, T + 0.2), LAVA)
    wheel(pl, -6)
    box(pl)
    tray(pl)


def v_pixelart(pl):
    """2. Pixel-art shading as a colour skin on the face (first ~1 mm, face-down),
    stepped pixel hole, drips in lava."""
    hole = stepped_hole()
    heart = heart_poly()
    flat(pl, extrude_yz(heart.difference(hole), -0.8, T - 0.8), DEEP)
    skin = heart.difference(hole)
    # highlight: top-left of each lobe; shade: lower-right edge
    hi = unary_union([sbox(-50, 145, -40, 155), sbox(-55, 135, -50, 145), sbox(10, 145, 20, 155)])
    shade = unary_union([cell_box(3, 5), cell_box(4, 4), cell_box(5, 3), cell_box(2, 6)]).difference(cell_box(5, 3).buffer(-0.01).difference(cell_box(5, 3)))
    drips = drips_on_face()
    base = skin.difference(hi).difference(shade).difference(drips)
    flat(pl, extrude_yz(base, 0, 0.8), CRIMSON, spec=0.35)
    flat(pl, extrude_yz(skin.intersection(shade).difference(drips), 0, 0.8), DEEP, spec=0.35)
    flat(pl, extrude_yz(skin.intersection(hi), 0, 0.8), HILITE, spec=0.35)
    D.glow(pl, extrude_yz(drips.intersection(skin), 0.05, 0.85), LAVA)
    D.glow(pl, extrude_yz(drips_hanging(), 0, T), LAVA)
    wheel(pl, -6)
    box(pl)
    tray(pl)


def v_terraced(pl):
    """3. Stepped 'voxel' heart: three tiers, each 5 smaller, printed back-down.
    Colour changes by tier, i.e. by layer height."""
    hole = round_hole()
    tiers = [(heart_poly(), DEEP), (heart_poly().buffer(-5, join_style=2), CRIMSON),
             (heart_poly().buffer(-10, join_style=2), BRIGHT)]
    x = 0.0
    for k, (p, col) in enumerate(reversed(tiers)):
        depth = 6.0
        flat(pl, extrude_yz(p.difference(hole), x, depth if k < 2 else T - 12), col, spec=0.35)
        x -= depth
    D.glow(pl, extrude_yz(drips_on_face().intersection(tiers[2][0]), 0.05, 0.6), LAVA)
    D.glow(pl, extrude_yz(drips_hanging(), -12, T - 12), LAVA)
    wheel(pl, -6)
    box(pl)
    tray(pl)


def v_cutaway(pl):
    """4. Layout: blower body inside the box, bottle BESIDE it, so the hose stays short."""
    pl.add_mesh(extrude_yz(heart_poly().difference(round_hole()), 0, T), color=CRIMSON, opacity=0.35)
    D.matte(pl, pv.Disc(center=(-6, 0, HOLE_Z), inner=4, outer=18.75, normal=(1, 0, 0), c_res=60), D.WHEEL)
    D.matte(pl, pv.Cylinder(center=(-6 - 26, 0, HOLE_Z), direction=(1, 0, 0), radius=19.7, height=52), "#cfcfcf")
    box(pl, opacity=0.15)
    bx, by = -50.0, 50.0
    pl.add_mesh(pv.Cylinder(center=(bx, by, 65), direction=(0, 0, 1), radius=30, height=130),
                color="#7fd6ff", opacity=0.45, smooth_shading=True)
    D.matte(pl, pv.Cylinder(center=(bx, by, 136), direction=(0, 0, 1), radius=16, height=12), "#ffffff")
    pod = pv.wrap(trimesh.creation.box(extents=(82.8, 57.6, 42.2)))
    pod.translate((-150, -20, 23.1), inplace=True)
    D.matte(pl, pod, "#4a8f5a")
    nip = (-6 - 12, 0, HOLE_Z + 21)
    spl = pv.Spline(np.array([(bx, by, 142), (bx + 6, by * 0.6, 156), (nip[0] - 4, 8, nip[2] + 8), nip]), 80)
    run = float(np.sum(np.linalg.norm(np.diff(spl.points, axis=0), axis=1)))
    print(f"pixel cutaway hose run: {run:.0f} mm")
    D.matte(pl, spl.tube(radius=2.5), "#ffd166")
    tray(pl)
    for pt, txt in [((bx - 10, by + 10, 160), "bottle (stand-in 60x130)"),
                    ((-150, -20, 60), "pod v9 82.8x57.6x42.2"),
                    ((-12, 30, 190), f"feed hose ~{run:.0f} mm (kit: 50-70)"),
                    ((-40, -35, 150), "blower body, inside the box"),
                    ((8, -62, 190), "heart: 18 thick facade"),
                    ((40, 40, 20), "drip tray")]:
        pl.add_point_labels([np.array(pt)], [txt], font_size=14, text_color="white",
                            shape_color="#2b0a06", shape_opacity=0.8, point_size=1, always_visible=True)


CAM3 = [(470, 250, 260), (-55, 0, 100), (0, 0, 1)]
VARIANTS = [
    ("pixel-r3-1-flat-glow.png", "1  Flat pixel heart, glowing drips through it (print face-down)", v_flat, CAM3),
    ("pixel-r3-2-pixel-art.png", "2  Pixel-art shading + stepped hole (print face-down)", v_pixelart, CAM3),
    ("pixel-r3-3-terraced.png", "3  Terraced voxel heart, colour per tier (print back-down)", v_terraced, CAM3),
    ("pixel-r3-4-layout.png", "4  Layout from above (front at top): bottle beside the blower", v_cutaway,
     [(-70, 0, 640), (-70, 0, 0), (1, 0, 0)]),
]

if __name__ == "__main__":
    files = []
    for f, t, b, cam in VARIANTS:
        D.render(f, t, b, cam)
        files.append(f)
    ims = [Image.open(f) for f in files]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 2, h * 2), "#0b0202")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * w, (i // 2) * h))
    sheet.resize((w, h)).save("pixel-r3-sheet.png")
    print("wrote pixel-r3-sheet.png")
