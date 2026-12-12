# Bambu Studio project for v6: one plate, the gun base and the lid, tree supports on (build plate
# only) for both. Run export_v6.py first.
# Gitignored output (gun geometry): versions/table-bubbler-v6-gun-plate.3mf
#   uv run --with trimesh --with rtree --with scipy --with networkx python plates_v6.py
import zipfile, numpy as np, trimesh, uuid
V = 'versions/'
BED, STRIDE = 256.0, 256.0 * 1.2          # X1C bed; Bambu lays plate 2 one stride to the right
parts = [  # file, plate, centre on its plate (x, y)
    ('table-bubbler-v6-gun-base.stl', 1, (75.0, 128.0)),
    ('table-bubbler-v6-gun-lid.stl', 1, (180.0, 128.0)),
]
objs, boxes = [], []
for i, (f, plate, (cx, cy)) in enumerate(parts):
    m = trimesh.load(V + f); lo, hi = m.bounds
    m.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    e = m.extents; x0, x1, y0, y1 = cx - e[0] / 2, cx + e[0] / 2, cy - e[1] / 2, cy + e[1] / 2
    assert 2 <= x0 and x1 <= BED - 2 and 2 <= y0 and y1 <= BED - 2, (f, x0, x1, y0, y1)
    for p, b in boxes:
        if p == plate: assert x1 + 5 < b[0] or b[1] + 5 < x0 or y1 + 5 < b[2] or b[3] + 5 < y0, ('overlap', f)
    boxes.append((plate, (x0, x1, y0, y1)))
    objs.append((i * 2 + 2, f, plate, m, (cx + (plate - 1) * STRIDE, cy)))
    print(f'plate {plate}: {f}  footprint {e[0]:.1f} x {e[1]:.1f}, height {e[2]:.1f}, at {cx:.0f},{cy:.0f}')

def mesh_xml(m):
    v = '\n'.join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in m.vertices)
    t = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<mesh><vertices>\n{v}\n</vertices><triangles>\n{t}\n</triangles></mesh>'

res, build = [], []
for oid, f, plate, m, (x, y) in objs:
    res.append(f' <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">{mesh_xml(m)}</object>')
    build.append(f'  <item objectid="{oid}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 {x:.4f} {y:.4f} 0" printable="1"/>')
model = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">
 <metadata name="Application">BambuStudio-02.05.00.66</metadata>
 <metadata name="BambuStudio:3mfVersion">1</metadata>
 <metadata name="Title">table-bubbler v6</metadata>
 <resources>
{chr(10).join(res)}
 </resources>
 <build p:UUID="{uuid.uuid4()}">
{chr(10).join(build)}
 </build>
</model>'''
cfg = ['<?xml version="1.0" encoding="UTF-8"?>', '<config>']
for oid, f, plate, m, _ in objs:
    cfg += [f'  <object id="{oid}">', f'    <metadata key="name" value="{f}"/>', '    <metadata key="extruder" value="1"/>',
            '    <metadata key="enable_support" value="1"/>', '    <metadata key="support_type" value="tree(auto)"/>',
            '    <metadata key="support_on_build_plate_only" value="1"/>',
            f'    <part id="{oid - 1}" subtype="normal_part">', f'      <metadata key="name" value="{f}"/>',
            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>', '    </part>', '  </object>']
for plate in (1,):
    cfg += ['  <plate>', f'    <metadata key="plater_id" value="{plate}"/>',
            '    <metadata key="plater_name" value="gun base + lid"/>',
            '    <metadata key="locked" value="false"/>']
    for oid, f, p, m, _ in objs:
        if p == plate:
            cfg += ['    <model_instance>', f'      <metadata key="object_id" value="{oid}"/>',
                    '      <metadata key="instance_id" value="0"/>', '    </model_instance>']
    cfg += ['  </plate>']
cfg += ['</config>']
ct = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="png" ContentType="image/png"/>
</Types>'''
rels = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''
out = V + 'table-bubbler-v6-gun-plate.3mf'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels)
    z.writestr('3D/3dmodel.model', model); z.writestr('Metadata/model_settings.config', '\n'.join(cfg))
print('wrote', out)
