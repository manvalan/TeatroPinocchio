import numpy as np, trimesh
from manifold3d import Manifold as M
import carrello as c
from lib import box, cylZ, cylY, union

def servo(lato, x):
    s = 1 if lato == 'F' else -1
    yface = c.YF + c.SV_TAB_FROM_TOP           # faccia albero (lato F)
    z0 = c.ZS0 + c.GIOCO
    body = box(x - c.SV_W/2, x + c.SV_W/2, yface - c.SV_H, yface, z0, z0 + c.SV_L)
    tab = box(x - c.SV_W/2, x + c.SV_W/2, c.YF + 0.01, c.YF + 2.5, z0 - (c.SV_TAB_LEN - c.SV_L)/2, z0 + c.SV_L + (c.SV_TAB_LEN - c.SV_L)/2)
    boss = cylY(5.9, yface, yface + c.HORN_GAP - 0.3, x, z0 + c.SV_SHAFT_FROM_END)
    m = union([body, tab, boss])
    if s < 0:
        m = m.scale((1, -1, 1))
    return m

def puleggia_pos(lato, x, d):
    p = c.puleggia(d)
    if lato == 'F':
        p = p.rotate((90, 0, 0)).translate((x, c.Y_PUL0 + c.PUL_T, c.Z_SHAFT))
    else:
        p = p.rotate((-90, 0, 0)).translate((x, -c.Y_PUL0 - c.PUL_T, c.Z_SHAFT))
    return p

def build():
    tel = c.telaio(); pet = c.pettine(); mon = c.montante().translate((0, 0, c.HW + c.TOP))
    servi = [servo(l, x) for _, l, x, d, _ in c.SERVI]
    pul = [puleggia_pos(l, x, d) for _, l, x, d, _ in c.SERVI]
    return tel, pet, mon, servi, pul

if __name__ == '__main__':
    tel, pet, mon, servi, pul = build()
    fixed = {'telaio': tel, 'pettine': pet, 'montante': mon}
    print('controllo interferenze (mm3):')
    allp = list(fixed.items()) + [(f's{i}', s) for i, s in enumerate(servi)] + [(f'p{i}', p) for i, p in enumerate(pul)]
    for i in range(len(allp)):
        for j in range(i + 1, len(allp)):
            v = (allp[i][1] ^ allp[j][1]).volume()
            if v > 0.5: print('  ', allp[i][0], allp[j][0], round(v, 1))
    print('fine')
