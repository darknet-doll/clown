# Renders of v4 (the Unicorn remix), from export_v4_unicorn.py's output. Gitignored output
# (it is their geometry): versions/table-bubbler-v4-unicorn-{assembled,cutaway}.png
#
#   uv run --with trimesh --with manifold3d --with pyvista --with matplotlib --with shapely \
#       --with rtree --with scipy --with networkx python render_v4_unicorn.py

import glob
import numpy as np, trimesh, pyvista as pv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

REF, OUT, NAME = 'reference/unicorn/stl', 'versions', 'table-bubbler-v4-unicorn'
L = np.load(f'{OUT}/{NAME}-layout.npz')
body = trimesh.load(f'{OUT}/{NAME}-body.stl')
B = trimesh.load(glob.glob(f'{REF}/obj_14_*')[0])          # head, 1.0


def head_on_seat():
    T = L['head_T']; h = B.copy(); h.apply_transform(T)
    return h, T[:3, :3] @ np.array([0, .866, .5])


head, snout = head_on_seat()
dx, dz, z0 = float(L['dx']), float(L['dz']), float(L['z0'])
pod = trimesh.creation.box([dx - 1, float(L['yback'] - L['yfront']) - 1, dz - 1])
pod.apply_translation([496.5, (L['yfront'] + L['yback']) / 2, z0 + dz / 2])
hose = np.array(L['hose']); bottle_c = hose + np.array([-45, 0, 0]); bottle_c[2] = 0
bottle = trimesh.creation.cylinder(radius=30, height=120, sections=48)
bottle.apply_translation([bottle_c[0] - 10, bottle_c[1], 60])
tube = pv.Spline(np.array([L['seat'] + [0, 0, -6], [496.5 - 20, hose[1], hose[2] + 20],
                           hose + [55, 0, 0], hose, [bottle_c[0] - 10, hose[1], 125]]), 40).tube(radius=2.5)
print('head', np.round(head.bounds, 1).tolist(), 'snout', np.round(snout, 3))
print('head ∩ body', round(trimesh.boolean.intersection([head, body], engine='manifold').volume / 1000, 2), 'cm3')
print('pod ∩ body', round(trimesh.boolean.intersection([pod, body], engine='manifold').volume / 1000, 2), 'cm3')

pl = pv.Plotter(off_screen=True, shape=(1, 4), window_size=(2400, 700))
views = (('front', (0, -1, 0.15)), ('viewer\'s left side', (-1, 0, 0.15)), ('back', (0, 1, 0.25)), ('iso', (-1, -1.2, 0.8)))
for i, (t, v) in enumerate(views):
    pl.subplot(0, i)
    pl.add_mesh(pv.wrap(body), color='#c9a0ff', opacity=0.55 if t != 'front' else 1.0)
    pl.add_mesh(pv.wrap(head), color='#ffb0d0')
    pl.add_mesh(pv.wrap(pod), color='#333333')
    pl.add_mesh(pv.wrap(bottle), color='#88ccff', opacity=0.5)
    pl.add_mesh(tube, color='#ffffff')
    pl.add_text(t, font_size=11)
    c = np.r_[body.centroid[:2], 90]
    pl.camera_position = [tuple(c + 420 * np.array(v) / np.linalg.norm(v)), tuple(c), (0, 0, 1)]
pl.screenshot(f'{OUT}/{NAME}-assembled.png')

fig, axs = plt.subplots(1, 3, figsize=(24, 8))
def draw(ax, m, o, n, cols, col, alpha=0.85):
    s = m.section(plane_origin=o, plane_normal=n)
    if s is None: return
    for e in s.discrete: ax.fill(e[:, cols[0]], e[:, cols[1]], fc=col, ec='k', lw=0.5, alpha=alpha)
for ax, (o, n, cols, t) in zip(axs, (
        ([496.5, 0, 0], [1, 0, 0], (1, 2), 'centre line, from the viewer\'s left (Y, Z)'),
        ([0, 0, z0 + dz / 2], [0, 0, 1], (0, 1), f'level with the pod\'s middle, Z {z0 + dz / 2:.0f} (X, Y)'),
        ([0, float(L['hose'][1]), 0], [0, 1, 0], (0, 2), f'through the hose hole, Y {L["hose"][1]:.0f} (X, Z)'))):
    draw(ax, body, o, n, cols, '#c9a0ff'); draw(ax, head, o, n, cols, '#ffb0d0'); draw(ax, pod, o, n, cols, '#555555', 0.6)
    ax.set_aspect('equal'); ax.grid(True, lw=0.3); ax.set_title(t)
fig.tight_layout(); fig.savefig(f'{OUT}/{NAME}-cutaway.png', dpi=60)
