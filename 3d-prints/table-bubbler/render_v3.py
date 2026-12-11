# Renders of v3 for the review page: assembled, exploded, and the three print plates.
# Run after export_v3.py (same uv line, it rebuilds the parts):
#   uv run --with trimesh --with manifold3d --with shapely --with mapbox-earcut \
#       --with rtree --with scipy --with networkx --with pyvista python render_v3.py
#   ->  versions/table-bubbler-v3-{assembled,exploded,plates}.png

import numpy as np, trimesh, pyvista as pv
import export_v3 as E

pv.OFF_SCREEN = True
RED, GHOST, LINE = "#b0121f", "#c9c9c9", "#202020"
W = (1400, 1000)


def wrap(m):
    return pv.wrap(m)


def parts():
    h = E.heart(); h.apply_transform(E.TO_WORLD)
    return h, E.box(), E.tray()


def ghosts(dy=0.0, dz=0.0):
    head = pv.Cylinder(center=(0, 26 + dy, E.H + dz), direction=(0, 1, 0), radius=18.9, height=52)
    wheel = pv.Disc(center=(0, -1 + dy, E.H + dz), inner=0, outer=22, normal=(0, 1, 0), c_res=48)
    px, py, pz = E.POD
    pod = pv.Box(bounds=(-px / 2, px / 2, E.POD_Y0, E.POD_Y0 + py, E.FLOOR, E.FLOOR + pz))
    bx = -(E.IN_HW + E.WALL) - 40          # bottle outside, on the viewer's left
    bottle = pv.Cylinder(center=(bx, 60, 50), direction=(0, 0, 1), radius=35, height=100)
    hose = pv.Spline(np.array([(0, 12 + dy, E.H + 22 + dz), (-10, 30, E.H + 36), (-37, E.HOSE_Y, E.H + 30),
                               (-60, 60, 110), (bx, 60, 101)]), 40).tube(radius=2.5)
    return head, wheel, pod, bottle, hose


def add_parts(pl, h, b, t, opacity=1.0):
    for m in (h, b, t):
        pl.add_mesh(wrap(m), color=RED, smooth_shading=False, opacity=opacity,
                    specular=0.15, ambient=0.25)


def add_ghosts(pl, gs):
    head, wheel, pod, bottle, hose = gs
    pl.add_mesh(head, color=GHOST, opacity=0.55)
    pl.add_mesh(wheel, color="#f4f4f4", opacity=0.7)
    pl.add_mesh(pod, color="#3a3a3a", opacity=0.55)
    pl.add_mesh(bottle, color="#9fc6e0", opacity=0.35)
    pl.add_mesh(hose, color="#e8e2cf", opacity=0.9)


def label(pl, pt, text):
    pl.add_point_labels([pt], [text], font_size=15, text_color="white", shape_color="#3b1014",
                        shape_opacity=0.92, point_size=1, always_visible=True, margin=4,
                        show_points=False)


def assembled():
    h, b, t = parts()
    pl = pv.Plotter(off_screen=True, window_size=W)
    pl.set_background("white")
    add_parts(pl, h, b, t)
    add_ghosts(pl, ghosts())
    label(pl, (-95, 60, 110), "your bottle, outside (size not measured)")
    label(pl, (-37, 45, 150), "hose slot, both sides")
    label(pl, (0, 70, 30), "pod under the blower")
    label(pl, (40, -30, 14), "drip tray")
    pl.add_text("v3 assembled: heart slotted into the box, blower through the heart", font_size=12, color=LINE)
    pl.camera_position = [(-300, -420, 260), (0, 30, 85), (0, 0, 1)]
    pl.camera.zoom(1.2)
    pl.screenshot("versions/table-bubbler-v3-assembled.png")
    pl.close()


def exploded():
    h, b, t = parts()
    h.apply_translation((0, -90, 70)); t.apply_translation((0, -170, 0))
    pl = pv.Plotter(off_screen=True, window_size=W)
    pl.set_background("white")
    add_parts(pl, h, b, t)
    head, wheel, pod, bottle, hose = ghosts()
    pl.add_mesh(pod, color="#3a3a3a", opacity=0.55)
    label(pl, (0, -60, 250), "heart: ribs drop into the box's grooves")
    label(pl, (37, 30, 140), "grooves")
    label(pl, (37, 110, 40), "rocker window at the back")
    label(pl, (0, -200, 14), "tray")
    pl.add_text("v3 exploded: three parts, all one red", font_size=12, color=LINE)
    pl.camera_position = [(420, -460, 330), (0, -60, 100), (0, 0, 1)]
    pl.camera.zoom(1.0)
    pl.screenshot("versions/table-bubbler-v3-exploded.png")
    pl.close()


def plates():
    h, b, t = E.heart(), E.box(), E.tray()
    pl = pv.Plotter(off_screen=True, window_size=W, shape=(1, 3))
    for i, (m, txt, cam) in enumerate([
            (h, "heart, face-down\n140 x 151 x 52, no supports", [(-160, -260, 220), (0, -5, 20), (0, 0, 1)]),
            (b, "box, upright\n74 x 106 x 150, no supports", [(-200, -260, 260), (0, 60, 70), (0, 0, 1)]),
            (t, "tray\n150 x 60 x 12", [(-120, -200, 160), (0, -14, 4), (0, 0, 1)])]):
        pl.subplot(0, i)
        pl.set_background("white")
        pl.add_mesh(wrap(m), color=RED, smooth_shading=False, specular=0.15, ambient=0.25)
        bed = m.bounds
        pl.add_mesh(pv.Plane(center=((bed[0][0] + bed[1][0]) / 2, (bed[0][1] + bed[1][1]) / 2, -0.3),
                             i_size=bed[1][0] - bed[0][0] + 40, j_size=bed[1][1] - bed[0][1] + 40),
                    color="#d8d8d8")
        pl.add_text(txt, font_size=11, color=LINE)
        pl.view_vector((-1, -1.4, 1.1), viewup=(0, 0, 1))
        pl.reset_camera()
        pl.camera.zoom(1.25)
    pl.screenshot("versions/table-bubbler-v3-plates.png")
    pl.close()


if __name__ == "__main__":
    assembled(); exploded(); plates()
    print("wrote versions/table-bubbler-v3-{assembled,exploded,plates}.png")
