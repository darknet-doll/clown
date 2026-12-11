# r4 — how the chosen design looks (2026-12-11): r3 option 2, the pixel-art heart
# with a colour skin and a stepped hole, on the compact box.
#
# Blockout renders, not CAD. Bottle is still the 60 x 130 stand-in; box size follows it.
#   uv run --with pyvista --with trimesh --with shapely --with mapbox-earcut --with pillow python show_r4.py
#   ->  show-r4-{1..4}-*.png

import numpy as np, pyvista as pv, trimesh
from shapely.geometry import box as sbox
from shapely.ops import unary_union
from shapely import affinity
import doll_r1 as D
import pixel_r3 as P

RNG = np.random.default_rng(5)
BUBBLE = ["#bdf3ff", "#ffd1f3", "#fff6c2", "#d6c9ff"]


def skin_parts():
    """The face's colour regions, as in r3 option 2."""
    hole = P.stepped_hole()
    skin = P.heart_poly().difference(hole)
    hi = unary_union([sbox(-50, 145, -40, 155), sbox(-55, 135, -50, 145), sbox(10, 145, 20, 155)])
    shade = unary_union([P.cell_box(3, 5), P.cell_box(4, 4), P.cell_box(5, 3), P.cell_box(2, 6)])
    drips = P.drips_on_face()
    return {
        "body": P.heart_poly().union(P.drips_hanging()).difference(hole),
        "base": skin.difference(hi).difference(shade).difference(drips),
        "shade": skin.intersection(shade).difference(drips),
        "hi": skin.intersection(hi),
        "drips": drips.intersection(skin),
        "hang": P.drips_hanging(),
    }


def add_heart(pl, dx=0.0):
    s = skin_parts()
    P.flat(pl, P.extrude_yz(s["body"], -0.8 + dx, P.T - 0.8), P.DEEP)
    P.flat(pl, P.extrude_yz(s["base"], dx, 0.8), P.CRIMSON, spec=0.35)
    P.flat(pl, P.extrude_yz(s["shade"], dx, 0.8), P.DEEP, spec=0.35)
    P.flat(pl, P.extrude_yz(s["hi"], dx, 0.8), P.HILITE, spec=0.35)
    D.glow(pl, P.extrude_yz(s["drips"], 0.05 + dx, 0.85), P.LAVA)
    D.glow(pl, P.extrude_yz(s["hang"], dx, 0.8), P.LAVA)


def add_blower(pl, dx=0.0, body=False):
    x = -6 + dx
    D.matte(pl, pv.Disc(center=(x, 0, P.HOLE_Z), inner=4, outer=18.75, normal=(1, 0, 0), c_res=60), D.WHEEL)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        D.matte(pl, pv.Disc(center=(x + 0.4, 12 * np.cos(a), P.HOLE_Z + 12 * np.sin(a)),
                            inner=0, outer=3.4, normal=(1, 0, 0), c_res=24), "#2a2624")
    if body:
        D.matte(pl, pv.Cylinder(center=(x - 26, 0, P.HOLE_Z), direction=(1, 0, 0), radius=19.7, height=52), "#cfcfcf")
        D.matte(pl, pv.Cylinder(center=(x - 12, 0, P.HOLE_Z + 21), direction=(0, 0, 1), radius=3, height=8), "#cfcfcf")
    else:
        D.matte(pl, pv.Cylinder(center=(x - 6, 0, P.HOLE_Z), direction=(1, 0, 0), radius=P.HOLE_R - 0.3,
                                height=2 * P.T, capping=False), "#0a0303")


def add_bubbles(pl, n=34):
    for _ in range(n):
        t = RNG.uniform(0.05, 1.0)
        x = 25 + 420 * t
        spread = 12 + 110 * t
        y = RNG.normal(0, spread * 0.5)
        z = P.HOLE_Z + 40 * t + RNG.normal(0, spread * 0.35) - 30 * t * t
        r = RNG.uniform(5, 15) * (0.7 + 0.6 * t)
        pl.add_mesh(pv.Sphere(radius=r, center=(x, y, z), theta_resolution=32, phi_resolution=32),
                    color=BUBBLE[RNG.integers(len(BUBBLE))], opacity=0.28, specular=1.0,
                    specular_power=60, smooth_shading=True)


def label(pl, pt, txt, size=14):
    pl.add_point_labels([np.array(pt, float)], [txt], font_size=size, text_color="white",
                        shape_color="#2b0a06", shape_opacity=0.85, point_size=1, always_visible=True)


def render(fname, title, build, cam, parallel=False, scale=None):
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1100))
    pl.set_background("#0b0202", top="#2e0b06")
    pl.remove_all_lights()
    pl.add_light(pv.Light(position=(420, 260, 420), focal_point=(-60, 0, 100), intensity=0.95))
    pl.add_light(pv.Light(position=(300, -280, -60), focal_point=(-60, 0, 100),
                          color=(1.0, 0.45, 0.15), intensity=0.55))
    pl.add_light(pv.Light(position=(-400, -100, 300), focal_point=(-60, 0, 100),
                          color=(0.9, 0.15, 0.1), intensity=0.5))
    pl.add_light(pv.Light(position=(600, 0, 150), focal_point=(0, 0, 120), intensity=0.35))
    pl.add_mesh(pv.Plane(center=(-60, 0, -0.5), direction=(0, 0, 1), i_size=1400, j_size=1400),
                color="#140606", ambient=0.3, diffuse=0.6)
    build(pl)
    pl.add_text(title, position="upper_left", font_size=15, color="#f6dccb")
    pl.camera_position = cam
    if parallel:
        pl.enable_parallel_projection()
        if scale:
            pl.camera.parallel_scale = scale
    pl.screenshot(fname)
    pl.close()
    print("wrote", fname)


# ---------------------------------------------------------------- shots
def hero(pl):
    add_heart(pl)
    add_blower(pl)
    P.box(pl)
    P.tray(pl)
    add_bubbles(pl)


def front(pl):
    add_heart(pl)
    add_blower(pl)
    P.box(pl)
    P.tray(pl)
    label(pl, (30, 0, 186), "heart 140 wide x 120 tall, 18 thick")
    label(pl, (30, -62, 120), "hole: stepped pixels, clears the ring's full Ø45")
    label(pl, (30, 50, 28), "drips hang ~30 below, into the tray")
    label(pl, (30, 80, 160), "box ~185 wide (bottle stand-in)")


def exploded(pl):
    add_heart(pl, dx=150)
    add_blower(pl, dx=75, body=True)
    pl.add_mesh(D.extrude_side([(-200, 0), (-P.T, 0), (-P.T, 150), (-200, 176)], 92),
                color=D.BLACK, opacity=0.3)
    up = 190.0
    bx, by = -50.0, 50.0
    pl.add_mesh(pv.Cylinder(center=(bx, by, 65 + up), direction=(0, 0, 1), radius=30, height=130),
                color="#7fd6ff", opacity=0.55, smooth_shading=True)
    D.matte(pl, pv.Cylinder(center=(bx, by, 136 + up), direction=(0, 0, 1), radius=16, height=12), "#ffffff")
    pod = pv.wrap(trimesh.creation.box(extents=(82.8, 57.6, 42.2)))
    pod.translate((-150, -20, 23.1 + up), inplace=True)
    D.matte(pl, pod, "#4a8f5a")
    D.matte(pl, pv.Cylinder(center=(-195, -20, 23.1 + up), direction=(1, 0, 0), radius=10, height=8), "#111111")
    t = pv.wrap(trimesh.creation.box(extents=(90, 150, 8)))
    t.translate((27 + 150, 0, 4), inplace=True)
    D.matte(pl, t, "#120d0e")
    label(pl, (150, -75, 190), "1 heart: face-down print, snaps on the box front")
    label(pl, (75, 0, 175), "2 kit blower: ring sits in the box front's bore")
    label(pl, (bx, by + 40, 150 + up), "3 your bottle, beside the blower")
    label(pl, (-150, -20, 70 + up), "4 pod v9 + rocker through the back wall")
    label(pl, (-110, -95, 60), "5 box: one open cavity, lid on the slope")
    label(pl, (177, 60, 18), "6 drip tray")


def plate(pl):
    """The heart on the X1C's 256 plate, face-down: the colour skin is the first 0.8 mm."""
    D.matte(pl, pv.wrap(trimesh.creation.box(extents=(256, 256, 2))).translate((0, 0, -1)), "#4b4038", spec=0.1)
    s = skin_parts()

    def lay(poly, z0, h, col, glowing=False, ghost=False):
        poly = affinity.scale(poly, xfact=-1, origin=(0, 0))   # face-down mirrors the face
        poly = affinity.translate(poly, 0, -110)
        for g in getattr(poly, "geoms", [poly]):
            m = pv.wrap(trimesh.creation.extrude_polygon(g, h)).translate((0, 0, z0))
            if ghost:
                pl.add_mesh(m, color=col, opacity=0.28, smooth_shading=False)
            elif glowing:
                D.glow(pl, m, col)
            else:
                P.flat(pl, m, col, spec=0.3)

    lay(s["base"], 0, 0.8, P.CRIMSON)
    lay(s["shade"], 0, 0.8, P.DEEP)
    lay(s["hi"], 0, 0.8, P.HILITE)
    lay(s["drips"], 0, 0.8, P.LAVA, True)
    lay(s["hang"], 0, 0.8, P.LAVA, True)
    lay(s["body"], 0.8, P.T - 0.8, P.DEEP, ghost=True)
    label(pl, (0, 0, 40), "face-down on the plate: no supports, no overhangs")
    label(pl, (-95, -60, 8), "colour skin = first 0.8 mm (face mirrored, seen through)")
    label(pl, (80, 40, 22), "body: one colour, 17.2 mm (see-through here)")


SHOTS = [
    ("show-r4-1-firing.png", "Firing", hero, [(520, 330, 300), (40, 0, 110), (0, 0, 1)], False, None),
    ("show-r4-2-front.png", "Front, straight on", front, [(900, 0, 105), (0, 0, 105), (0, 0, 1)], True, 125),
    ("show-r4-3-exploded.png", "What goes where", exploded, [(560, -520, 470), (-20, 0, 140), (0, 0, 1)], False, None),
    ("show-r4-4-plate.png", "How it prints: X1C plate, face-down", plate, [(120, -200, 330), (0, -20, 0), (0, 0, 1)], False, None),
]

if __name__ == "__main__":
    for f, t, b, cam, par, sc in SHOTS:
        render(f, t, b, cam, par, sc)
