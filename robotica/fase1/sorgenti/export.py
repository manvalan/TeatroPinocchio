import numpy as np, trimesh, os
import carrello as c, bambu3mf, render as R
OUT = 'out'   # cartella di uscita (relativa); os.makedirs(OUT + '/stl', exist_ok=True)
def VF(m):
    me = m.to_mesh(); return np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts)
def bed(m):
    b = m.bounding_box(); cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
    return m.translate((-cx, -cy, -b[2]))
P = c.pezzi()
orient = {
    'telaio': bed(P['telaio'].rotate((180, 0, 0))),        # piano superiore sul piatto
    'pettine': bed(P['pettine']),
    'montante_gancio': bed(P['montante_gancio']),
    'puleggia_22': bed(P['puleggia_22']), 'puleggia_28': bed(P['puleggia_28']), 'puleggia_44': bed(P['puleggia_44']),
    'terminale': bed(P['terminale']), 'fermaglio': bed(P['fermaglio']),
}
qty = {'telaio': 1, 'pettine': 1, 'montante_gancio': 1, 'puleggia_22': 4, 'puleggia_28': 2, 'puleggia_44': 2, 'terminale': 5, 'fermaglio': 3}
for k, m in orient.items():
    V, F = VF(m); trimesh.Trimesh(V, F).export(f'{OUT}/stl/{k}' + (f'_x{qty[k]}' if qty[k] > 1 else '') + '.stl')
layout = [('telaio', (128, 28)), ('pettine', (128, 92)),
          ('puleggia_44', (40, 165)), ('puleggia_44', (95, 165)), ('puleggia_28', (145, 165)), ('puleggia_28', (185, 165)),
          ('montante_gancio', (225, 165)),
          ('puleggia_22', (30, 215)), ('puleggia_22', (65, 215)), ('puleggia_22', (100, 215)), ('puleggia_22', (135, 215)),
          ('fermaglio', (170, 212)), ('fermaglio', (185, 212)), ('fermaglio', (200, 212)),
          ('terminale', (220, 205)), ('terminale', (232, 205)), ('terminale', (244, 205)), ('terminale', (220, 220)), ('terminale', (232, 220))]
objs = []
for i, (k, pos) in enumerate(layout):
    V, F = VF(orient[k]); objs.append(dict(name=f'{k}_{i}', pos=pos, parts=[(k, 1, V, F)]))
os.makedirs(OUT + '/3mf', exist_ok=True)
bambu3mf.write(OUT + '/3mf/12_carrello_pinocchio_PETG.3mf', objs, [('PETG', '#F29E33')], plate_name='Carrello Pinocchio')
# controllo ingombri sul piatto
bbs = []
for k, (x, y) in layout:
    b = orient[k].bounding_box(); bbs.append((k, x + b[0], y + b[1], x + b[3], y + b[4]))
for i in range(len(bbs)):
    k, a0, b0, a1, b1 = bbs[i]
    assert 0 <= a0 and a1 <= 256 and 0 <= b0 and b1 <= 256, ('fuori piatto', bbs[i])
    for j in range(i + 1, len(bbs)):
        k2, c0, d0, c1, d1 = bbs[j]
        if a0 < c1 - 1 and c0 < a1 - 1 and b0 < d1 - 1 and d0 < b1 - 1: print('sovrapposti', k, k2)
# anteprima piatto
def tm(m):
    V, F = VF(m); return trimesh.Trimesh(V, F, process=False)
items = [(tm(orient[k].translate((x, y, 0))), (0.95, 0.62, 0.2)) for k, (x, y) in layout]
items.append((tm(__import__('lib').box(0, 256, 0, 256, -1, 0)), (0.85, 0.85, 0.85)))
R.render(items, az=0, el=89, size=800, fname=OUT + '/piatto_carrello.png')
tot = sum(orient[k].volume() for k, _ in layout) / 1000
print('volume pezzi %.0f cm3 -> circa %.0f g PETG pieno' % (tot, tot * 1.27))
