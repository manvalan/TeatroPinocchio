"""Scrittore 3MF nel formato progetto di Bambu Studio: ogni pezzo e' un oggetto con
una 'parte' per colore; ogni parte ha il suo filamento (slot AMS) in model_settings.config."""
import zipfile, numpy as np, json

def _mesh_xml(oid, V, F):
    out = [f' <object id="{oid}" type="model">\n  <mesh>\n   <vertices>\n']
    out += [f'    <vertex x="{v[0]:.4f}" y="{v[1]:.4f}" z="{v[2]:.4f}"/>\n' for v in V]
    out.append('   </vertices>\n   <triangles>\n')
    out += [f'    <triangle v1="{f[0]}" v2="{f[1]}" v3="{f[2]}"/>\n' for f in F]
    out.append('   </triangles>\n  </mesh>\n </object>\n')
    return ''.join(out)

def write(fn, objects, slots, plate_name='', version='02.04.00.70'):
    """objects: lista di dict(name, pos=(x,y), parts=[(nome_parte, slot, V, F)]); coordinate parti
    relative all'oggetto (centrato in xy, z da 0). slots: [(nome, '#RRGGBB')]."""
    res, build, cfg = [], [], []
    oid = 1
    plate = []
    for ob in objects:
        comp_ids = []
        for (pn, slot, V, F) in ob['parts']:
            res.append(_mesh_xml(oid, V, F)); comp_ids.append((oid, pn, slot, len(F))); oid += 1
        parent = oid; oid += 1
        res.append(f' <object id="{parent}" type="model">\n  <components>\n' +
                   ''.join(f'   <component objectid="{c}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for c, _, _, _ in comp_ids) +
                   '  </components>\n </object>\n')
        x, y = ob['pos']
        build.append(f'  <item objectid="{parent}" transform="1 0 0 0 1 0 0 0 1 {x:.3f} {y:.3f} 0" printable="1"/>\n')
        c = [f'  <object id="{parent}">\n    <metadata key="name" value="{ob["name"]}"/>\n    <metadata key="extruder" value="{comp_ids[0][2]}"/>\n']
        for (cid, pn, slot, nf) in comp_ids:
            c.append(f'    <part id="{cid}" subtype="normal_part">\n      <metadata key="name" value="{pn}"/>\n'
                     f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                     f'      <metadata key="extruder" value="{slot}"/>\n'
                     f'      <mesh_stat face_count="{nf}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
        c.append('  </object>\n'); cfg.append(''.join(c))
        plate.append(f'    <model_instance>\n      <metadata key="object_id" value="{parent}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100 + parent}"/>\n    </model_instance>\n')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n'
             f' <metadata name="Application">BambuStudio-{version}</metadata>\n'
             ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
             f' <metadata name="Title">{plate_name}</metadata>\n'
             ' <resources>\n' + ''.join(res) + ' </resources>\n <build>\n' + ''.join(build) + ' </build>\n</model>\n')
    config = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + ''.join(cfg) +
              '  <plate>\n    <metadata key="plater_id" value="1"/>\n'
              f'    <metadata key="plater_name" value="{plate_name}"/>\n    <metadata key="locked" value="false"/>\n' + ''.join(plate) +
              '  </plate>\n</config>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
          ' <Default Extension="png" ContentType="image/png"/>\n'
          ' <Default Extension="config" ContentType="text/xml"/>\n</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')
    with zipfile.ZipFile(fn, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct)
        z.writestr('_rels/.rels', rels)
        z.writestr('3D/3dmodel.model', model)
        z.writestr('Metadata/model_settings.config', config)
