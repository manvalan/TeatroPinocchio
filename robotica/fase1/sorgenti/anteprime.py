import numpy as np, trimesh, os
import render as R
import assieme as A, carrello as c
OUT = 'out'   # cartella di uscita (relativa); os.makedirs(OUT, exist_ok=True)
def tm(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
tel, pet, mon, servi, pul = A.build()
items = [(tm(tel), (0.85, 0.63, 0.40)), (tm(pet), (0.42, 0.38, 0.35)), (tm(mon), (0.85, 0.63, 0.40))]
items += [(tm(s), (0.23, 0.43, 0.65)) for s in servi]
items += [(tm(p), (0.95, 0.78, 0.45)) for p in pul]
# fili (cilindretti sottili)
from lib import cylZ
for nome, lato, x, d, side in c.SERVI:
    y = c.Y_GROOVE if lato == 'F' else -c.Y_GROOVE
    items.append((tm(cylZ(0.5, -90, c.Z_SHAFT, x + side * d / 2, y, seg=8)), (0.2, 0.2, 0.2)))
# cavi di sospensione (indicativi)
R.render(items, az=35, el=22, size=900, fname=f'{OUT}/carrello_assieme.png')
R.render(items, az=-145, el=18, size=900, fname=f'{OUT}/carrello_retro.png')
print('ok')
