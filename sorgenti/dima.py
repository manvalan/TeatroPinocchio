"""Dima per gli anellini di filo Ø1 (collo e spalle). Coordinate di stampa, Z su."""
import math
import numpy as np
from lib import *
from parts import WIRE_D, RING_ID_SHOULDER, RING_ID_NECK
from manifold3d import CrossSection

OVERLAP = 6.0   # sovrapposizione delle due estremita' da saldare

def cut_len(idia):
    return math.pi * (idia + WIRE_D) + OVERLAP

def text3d(txt, size, x, y, z0, h):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), txt, size=size, prop=FontProperties(family='DejaVu Sans', weight='bold'))
    polys = [p for p in tp.to_polygons() if len(p) > 2]
    cs = CrossSection.even_odd([np.asarray(p, float) for p in polys]) if hasattr(CrossSection, 'even_odd') else CrossSection([np.asarray(p, float) for p in polys])
    return M.extrude(cs, h).translate((x, y, z0))

def dima():
    L, W, T = 96.0, 44.0, 3.0
    base = hull(*[cylZ(4, 0, T, x, y) for x in (4, L - 4) for y in (4, W - 4)])
    parts = [base]
    holes = []
    for i, (idia, lab) in enumerate(((RING_ID_SHOULDER, 'SPALLE E POLSI'), (RING_ID_NECK, 'COLLO'))):
        cx, cy = 14 + i * 26, 32
        r = idia / 2
        parts.append(cylZ(r, T - 0.01, T + 9, cx, cy, seg=64))
        holes.append(cylZ(0.75, -1, T + 1, cx + r + 0.6, cy, seg=16))          # foro per bloccare l'inizio del filo
        # scanalatura di misura: il filo va dal fermo alla fine della scanalatura, poi si taglia
        ln = cut_len(idia)
        y = 6 + i * 9
        parts.append(box(4, 6, y - 2, y + 2, T - 0.01, T + 3))                  # fermo
        holes.append(box(6, 6 + ln, y - 0.7, y + 0.7, T - 1.2, T + 1))          # canale 1,4 mm
        holes.append(box(6 + ln - 0.4, 6 + ln + 0.4, y - 3, y + 3, T - 0.6, T + 1))  # tacca di taglio
        holes.append(text3d(lab, 3.6, 6 + ln + 3, y - 1.8, T - 0.5, 1))
        holes.append(text3d('%d' % idia, 4.2, cx - 2.6 * len('%d' % idia) / 2 - 0.4, cy - 2.1, T + 9 - 0.6, 1))
    m = union(parts)
    for h in holes:
        m = m - h
    return m
if __name__ == '__main__':
    d = dima(); print(d.status(), [round(v, 1) for v in d.bounding_box()], cut_len(10), cut_len(12))
