# Renders of v5 from export_v5.py's output. Gitignored output (it shows their mouth and lock
# ring): versions/table-bubbler-v5-unicorn-{assembled,cutaway}.png
#
#   uv run --with trimesh --with manifold3d --with pyvista --with matplotlib --with shapely \
#       --with mapbox-earcut --with rtree --with scipy --with networkx python render_v5.py

import glob
import numpy as np, trimesh, pyvista as pv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import export_v3 as V3

heart = trimesh.load('versions/table-bubbler-v5-heart-unicorn-mouth.stl'); heart.apply_transform(V3.TO_WORLD)
box = trimesh.load('versions/table-bubbler-v5-box.stl'); box.apply_translation((0, V3.Y0, 0))
tray = trimesh.load('versions/table-bubbler-v3-tray.stl')
ring = trimesh.load(glob.glob('reference/unicorn/stl/obj_20_*')[0])


def holes(m, z, T=None):
    """Angles of the small round holes in a section."""
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    out = []
    for e in s.discrete:
        c = e.mean(0); r = np.linalg.norm(e - c, axis=1)
        if r.mean() < 2 and np.linalg.norm(c[:2]) > 20: out.append(np.degrees(np.arctan2(c[1], c[0])))
    return sorted(out)


# lock ring: flange on the heart's face, its 45 end out front, holes on the mouth's holes
ring.apply_translation(-np.r_[ring.bounds.mean(0)[:2], 0])
hp = trimesh.load('versions/table-bubbler-v5-heart-unicorn-mouth.stl')
ah, ar = holes(hp, 2.0), holes(ring, 2.0)
print('mouth holes', np.round(ah, 1), 'ring holes', np.round(ar, 1))
# ring frame -> heart print frame: flip Z (its flange face z=0 on the heart face, the rest
# in front at -Z), mirroring X with it; then turn so a hole lands on a hole
F = np.diag([-1, 1, -1, 1.0]); ring.apply_transform(F)
ar2 = holes(ring, -2.0)
best = min(((a - b) for a in ah for b in ar2), key=lambda d: sum(min(abs(((x + d) - y + 180) % 360 - 180) for y in ah) for x in ar2))
ring.apply_transform(trimesh.transformations.rotation_matrix(np.radians(best), [0, 0, 1]))
ring.apply_transform(V3.TO_WORLD)

pod = trimesh.creation.box(V3.POD); pod.apply_translation((0, V3.POD_Y0 + V3.POD[1] / 2, V3.FLOOR + V3.POD[2] / 2))
print('ring ∩ heart', round(trimesh.boolean.intersection([ring, heart], engine='manifold').volume, 1), 'mm3')

pl = pv.Plotter(off_screen=True, shape=(1, 4), window_size=(2400, 700))
views = (('front', (0, -1, 0.1)), ('viewer\'s left side', (-1, 0, 0.1)), ('back', (0, 1, 0.3)), ('iso, behind', (0.8, 1.2, 0.9)))
for i, (t, v) in enumerate(views):
    pl.subplot(0, i)
    pl.add_mesh(pv.wrap(heart), color='#c9a0ff'); pl.add_mesh(pv.wrap(ring), color='#ffffff')
    pl.add_mesh(pv.wrap(box), color='#9a7fd0', opacity=0.6 if i else 1.0)
    pl.add_mesh(pv.wrap(tray), color='#b9a0e0'); pl.add_mesh(pv.wrap(pod), color='#333333')
    pl.add_text(t, font_size=11)
    c = np.array([0, 40, 85.0])
    pl.camera_position = [tuple(c + 420 * np.array(v) / np.linalg.norm(v)), tuple(c), (0, 0, 1)]
pl.screenshot('versions/table-bubbler-v5-unicorn-assembled.png')

fig, axs = plt.subplots(1, 2, figsize=(18, 8))
for ax, (o, n, cols, t) in zip(axs, (([0, 0, 0], [1, 0, 0], (1, 2), 'centre line (y depth, z up)'),
                                     ([0, 0, V3.H], [0, 0, 1], (0, 1), 'level with the blower axis (x, y)'))):
    for m, fc in ((heart, '#c9a0ff'), (ring, '#dddddd'), (box, '#9a7fd0'), (pod, '#555555'), (tray, '#b9a0e0')):
        s = m.section(plane_origin=o, plane_normal=n)
        if s is None: continue
        for e in s.discrete: ax.fill(e[:, cols[0]], e[:, cols[1]], fc=fc, ec='k', lw=0.5, alpha=0.8)
    ax.set_aspect('equal'); ax.grid(True, lw=0.3); ax.set_title(t)
fig.tight_layout(); fig.savefig('versions/table-bubbler-v5-unicorn-cutaway.png', dpi=60)
