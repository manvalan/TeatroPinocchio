import numpy as np, trimesh, os
import ponte as P, bambu3mf, render as R
from lib import box, cylX, cylZ
OUT = 'out'; os.makedirs(OUT + '/stl', exist_ok=True); os.makedirs(OUT + '/3mf', exist_ok=True)
def VF(m):
    me = m.to_mesh(); return np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts)
def tm(m):
    V, F = VF(m); return trimesh.Trimesh(V, F, process=False)
def bed(m):
    b = m.bounding_box(); return m.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
pz = P.pezzi()
O = {
 'testata_sx_motore': bed(pz['testata_sx_motore']), 'testata_dx': bed(pz['testata_dx']),
 'pignone': bed(pz['pignone']), 'cremagliera_200': bed(pz['cremagliera_200']),
 'supporto_argano': bed(pz['supporto_argano']), 'tamburo': bed(pz['tamburo']),
 'puleggia_rinvio': bed(pz['puleggia_rinvio']), 'montante_centrale': bed(pz['montante_centrale'].rotate((0, 90, 0))),
 'supporto_tondino': bed(pz['supporto_tondino'].rotate((0, 90, 0))), 'battuta': bed(pz['battuta']),
 'culla': bed(pz['culla']), 'supporto_scheda': bed(pz['supporto_scheda'].rotate((180, 0, 0))),
}
QTA = {'testata_sx_motore': 1, 'testata_dx': 1, 'pignone': 2, 'supporto_argano': 3, 'tamburo': 3, 'puleggia_rinvio': 3,
       'montante_centrale': 1, 'supporto_tondino': 2, 'culla': 2, 'supporto_scheda': 1, 'cremagliera_200': 6, 'battuta': 2}
for k, m in O.items():
    trimesh.Trimesh(*VF(m)).export(f'{OUT}/stl/{k}_x{QTA[k]}.stl')
def piatto(nome, layout, titolo):
    objs = []
    for i, (k, pos) in enumerate(layout):
        V, F = VF(O[k]); objs.append(dict(name=f'{k}_{i}', pos=pos, parts=[(k, 1, V, F)]))
    bb = []
    for k, (x, y) in layout:
        b = O[k].bounding_box(); bb.append((k, x + b[0], y + b[1], x + b[3], y + b[4], b[5]))
    for i, a in enumerate(bb):
        assert a[1] >= 0 and a[3] <= 256 and a[2] >= 0 and a[4] <= 256 and a[5] <= 250, ('fuori', a)
        for c in bb[i + 1:]:
            if a[1] < c[3] - 1 and c[1] < a[3] - 1 and a[2] < c[4] - 1 and c[2] < a[4] - 1: print('SOVRAPPOSTI', nome, a[0], c[0])
    bambu3mf.write(f'{OUT}/3mf/{nome}.3mf', objs, [('PETG', '#F29E33')], plate_name=titolo)
    items = [(tm(O[k].translate((x, y, 0))), (0.95, 0.62, 0.2)) for k, (x, y) in layout] + [(tm(box(0, 256, 0, 256, -1, 0)), (0.85, 0.85, 0.85))]
    R.render(items, az=0, el=89, size=700, fname=f'{OUT}/{nome}.png')
    print(nome, 'ok')
piatto('A2_ponte_testate_PETG', [('testata_sx_motore', (128, 60)), ('testata_dx', (128, 185))], 'Ponte: testate (con supporti)')
piatto('A3_ponte_argani_e_supporti_PETG', [
    ('supporto_argano', (42, 30)), ('supporto_argano', (125, 30)), ('supporto_argano', (208, 30)),
    ('tamburo', (22, 75)), ('tamburo', (58, 75)), ('tamburo', (94, 75)),
    ('pignone', (128, 75)), ('pignone', (158, 75)), ('puleggia_rinvio', (186, 75)), ('puleggia_rinvio', (212, 75)), ('puleggia_rinvio', (238, 75)),
    ('supporto_tondino', (30, 118)), ('supporto_tondino', (88, 118)), ('culla', (135, 118)), ('battuta', (165, 118)), ('battuta', (185, 118)), ('culla', (220, 118)),
    ('montante_centrale', (128, 199))],
    'Ponte: argani e supporti')
piatto('A4_cremagliere_e_scheda_PETG', [('cremagliera_200', (14 + 22 * i, 128)) for i in range(6)] + [('supporto_scheda', (195, 128))], 'Cremagliere (per tutto il teatrino) e supporto scheda')
