# Annotated views of the v1 coupons: what each feature tests and where its number came
# from (measured on the real head / copied from the bubble gun's mesh / our own margin).
#
#   uv run --with pyvista --with trimesh python render_v1_tests.py
#   ->  versions/table-bubbler-v1-tests-{bore,heart}.png
#
# Coupon frame as export_v1.py: face on the bed at Z = 0, Z into the part, viewer's
# right (seen from the front) is -X, up is +Y (the nipple is at +Y).

import numpy as np, pyvista as pv

pv.OFF_SCREEN = True
MEASURED, COPIED, GUESS = "#1d6b43", "#8a5a00", "#7a1f5c"
RED = "#c0182a"


def label(pl, pt, txt, kind, size=15):
    pl.add_point_labels([np.array(pt, float)], [txt], font_size=size, text_color="white",
                        shape_color=kind, shape_opacity=0.95, point_size=8, point_color=kind,
                        render_points_as_spheres=True, always_visible=True)


def half(m):
    """Keep the x > 0 half, so the cut face shows the bore's profile."""
    return m.clip(normal=(1, 0, 0), origin=(0, 0, 0), invert=False)


def bore():
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1000))
    pl.set_background("white")
    m = pv.read("versions/table-bubbler-v1-bore-coupon.stl")
    pl.add_mesh(half(m), color=RED, smooth_shading=False)
    # The kit head, seated: ring Ø 37.5 (measured) flush with the face, the body behind
    # it (diameter never measured), the feed nipple on top (seen, never calipered).
    ring = pv.Cylinder(center=(0, 0, 6.75), direction=(0, 0, 1), radius=18.75, height=13.5, resolution=96)
    body = pv.Cylinder(center=(0, 0, 13.5 + 19.25), direction=(0, 0, 1), radius=19.0, height=38.5, resolution=96)
    nip = pv.Box(bounds=(-3, 3, 18.75, 21.75, 1.3, 22))
    pl.add_mesh(half(ring.triangulate()), color="#e9e4da", opacity=0.55)
    pl.add_mesh(half(body.triangulate()), color="#9aa3ad", opacity=0.35)
    pl.add_mesh(nip, color="#e9e4da", opacity=0.75)
    label(pl, (0, -21, 6), "front lip Ø37.6 (measured: your test clip)", MEASURED)
    label(pl, (0, -27, 20), "main hole Ø39.4, step 13.55 back (copied from the gun)", COPIED)
    label(pl, (0, -30, 0.3), "0.4 chamfer at the face (our margin)", GUESS)
    label(pl, (0, 23.5, 12), "feed-inlet notch (copied; the inlet is unmeasured)", COPIED)
    label(pl, (0, 4, 6), "ring Ø37.5 (measured)", MEASURED)
    label(pl, (0, 4, 32), "blower body: unmeasured, must be under 39.4", GUESS)
    label(pl, (12, -14, 22), "side slot (copied; purpose unknown)", COPIED)
    pl.add_text("Bore test piece cut in half, blower seated (see-through). Face, the side on the bed, at left; the blower goes in from the right",
                position="upper_left", font_size=13, color="black")
    pl.camera_position = [(-170, 25, 22), (0, 0, 20), (0, 1, 0)]
    pl.camera.zoom(1.05)
    pl.screenshot("versions/table-bubbler-v1-tests-bore.png")
    pl.close()


def heart():
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1000))
    pl.set_background("white")
    m = pv.read("versions/table-bubbler-v1-heart-coupon.stl")
    pl.add_mesh(m, color=RED, smooth_shading=False)
    c = np.array([-20.0, 15.0])            # hole centre in coupon coordinates
    for r, col, w in [(18.75, MEASURED, 4), (22.5, GUESS, 3)]:
        t = np.linspace(0, 2 * np.pi, 200)
        pts = np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full_like(t, -0.3)])
        pl.add_mesh(pv.lines_from_points(pts, close=True), color=col, line_width=w)
    label(pl, (c[0] + 13.3, c[1] - 13.3, -0.3), "ring Ø37.5 (measured)", MEASURED)
    label(pl, (c[0] + 19, c[1] - 11.5, -0.3), "clearance Ø45 for the spinning wheel: our margin, never checked", GUESS)
    label(pl, (4.5, 10, -0.3), "stepped pixel edge: does it print crisp?", GUESS)
    label(pl, (-4.4, -14, -0.3), "groove 1.2 wide x 0.6 deep: visible in red at a metre?", GUESS)
    label(pl, (12.5, -8, -0.3), "drip 1.0 deep", GUESS)
    pl.add_text("Heart test piece, seen from the front (the side on the bed). A quarter of the opening",
                position="upper_left", font_size=13, color="black")
    pl.camera_position = [(0, 0, -150), (-8, 2, 0), (0, 1, 0)]
    pl.camera.zoom(1.1)
    pl.screenshot("versions/table-bubbler-v1-tests-heart.png")
    pl.close()


if __name__ == "__main__":
    bore()
    heart()
    print("wrote versions/table-bubbler-v1-tests-{bore,heart}.png")
