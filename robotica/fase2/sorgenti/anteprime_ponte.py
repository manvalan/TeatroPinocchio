import numpy as np, trimesh
import ponte as P, render as R, assieme_ponte as A
from lib import box, cylX, cylZ, cylY
def tm(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)
d = A.parti_testata_sx()
pin = P.pignone().rotate((0, 0, 11.8)).rotate((0, 90, 0)); b = pin.bounding_box(); d['pignone'] = pin.translate((3.5 - b[0], 0, P.Z_SHAFT))
d['listello'] = box(29.5, 420, -20, 20, P.Z_BAR, P.Z_BAR + P.BAR_H)
d['tondino'] = cylX(4, -50, 420, 0, P.Z_SHAFT)
# argano sinistro sul listello
arg = P.supporto_argano().translate((260, -15, P.Z_BAR + P.BAR_H))
tam = P.tamburo().translate((260, -15, P.Z_BAR + P.BAR_H + 44))
mot = box(260 - 21, 260 + 21, -15 - 21, -15 + 21, P.Z_BAR + P.BAR_H, P.Z_BAR + P.BAR_H + 40)
cav1 = cylX(0.6, 92, 260, -30, 118, seg=8)
cav2 = cylZ(0.6, -150, 108, 82, -30, seg=8)
col = {'testata': (0.95, 0.62, 0.2), 'binario': (0.78, 0.62, 0.42), 'cremagliera': (0.95, 0.75, 0.3), 'pignone': (0.3, 0.55, 0.85),
       'ruota1': (0.6, 0.6, 0.65), 'ruota2': (0.6, 0.6, 0.65), 'tondino': (0.7, 0.7, 0.72), 'listello': (0.85, 0.7, 0.5),
       'motore': (0.25, 0.25, 0.27), 'giunto': (0.75, 0.75, 0.8), 'rinvio': (0.3, 0.55, 0.85)}
items = [(tm(m), col[k]) for k, m in d.items()]
items += [(tm(arg), (0.95, 0.62, 0.2)), (tm(tam), (0.3, 0.55, 0.85)), (tm(mot), (0.25, 0.25, 0.27)), (tm(cav1), (0.7, 0.1, 0.1)), (tm(cav2), (0.7, 0.1, 0.1))]
R.render(items, az=-30, el=25, size=900, fname='out/testata_assieme.png')
R.render(items, az=150, el=20, size=900, fname='out/testata_retro.png')
print('ok')
