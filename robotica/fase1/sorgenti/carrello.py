# -*- coding: utf-8 -*-
"""Carrello-bilancino robot (fase 1: Pinocchio). Unita' mm, PETG.
Assi: X lunghezza (sx -, dx +), Y profondita' (davanti +, verso il pubblico), Z su.
Tutte le quote dei componenti commerciali sono in testa: controllarle col calibro."""
import numpy as np
from manifold3d import Manifold as M
from lib import box, cylZ, cylX, cylY, hull, union

# ---------------- quote servo MG90S (da verificare col calibro)
SV_L, SV_W, SV_H = 22.8, 12.2, 22.8     # corpo: lunghezza, larghezza, altezza (senza albero)
SV_TAB_LEN = 32.3                       # lunghezza totale con alette
SV_TAB_FROM_TOP = 4.3                   # faccia albero -> faccia superiore aletta
SV_SHAFT_FROM_END = 6.0                 # asse albero dall'estremita' corta del corpo
SV_HOLE_SPAN = 27.8                     # interasse fori alette
GIOCO = 0.3
# ---------------- telaio
L = 160.0          # lunghezza interna fra le testate
WALL = 3.0
YF = 20.0          # faccia esterna parete davanti (y=+YF) e dietro (y=-YF)
HW = 40.0          # altezza pareti
TOP = 3.0          # spessore piano superiore
ZS0 = 8.0          # quota inferiore della feritoia servo
SLOT_W, SLOT_L = SV_W + 2 * GIOCO, SV_L + 2 * GIOCO
Z_SHAFT = ZS0 + GIOCO + SV_SHAFT_FROM_END
# servo: (nome, lato 'F' davanti / 'B' dietro, x, diametro gola puleggia, lato uscita filo +1/-1)
SERVI = [
    ("mano_sx",      'F', -59.5, 44, -1),
    ("ginocchio_sx", 'F', -17.5, 28, -1),
    ("ginocchio_dx", 'F',  17.5, 28, +1),
    ("mano_dx",      'F',  59.5, 44, +1),
    ("riserva_sx",   'B', -62, 22, -1),
    ("testa_sx",     'B', -34, 22, +1),
    ("schiena",      'B',   0, 22, +1),
    ("testa_dx",     'B',  34, 22, -1),
]
# il servo "riserva_sx" e' l'8° canale (bocca/occhi): la feritoia c'e', il servo e' facoltativo
PUL_T = 9.4                       # spessore puleggia
HORN_GAP = 4.0                    # faccia albero -> faccia corno (mozzo + scanalato)
Y_PUL0 = YF + SV_TAB_FROM_TOP + HORN_GAP   # faccia interna puleggia davanti
Y_GROOVE = Y_PUL0 + PUL_T / 2               # piano del filo
Z_PETT = -32.0                    # quota faccia superiore del pettine
PETT_T = 3.0

def tab_keyhole(cx, cy, z0, dirx, diry, w=16, l=13, t=4):
    """Linguetta con asola a buco di serratura: il cavo entra di taglio dal bordo,
    il terminale (cilindretto D6) si siede in una sede sotto la linguetta."""
    # linguetta che sporge nella direzione (dirx, diry)
    if dirx:
        x0, x1 = sorted((cx, cx + dirx * l)); y0, y1 = cy - w / 2, cy + w / 2
    else:
        y0, y1 = sorted((cy, cy + diry * l)); x0, x1 = cx - w / 2, cx + w / 2
    tab = box(x0, x1, y0, y1, z0, z0 + t)
    hx, hy = cx + dirx * (l - 6.0), cy + diry * (l - 6.0)
    cup = cylZ(3.3, z0 - 0.01, z0 + 2.6, hx, hy)            # sede del terminale (da sotto)
    hole = cylZ(0.9, z0 - 1, z0 + t + 1, hx, hy)
    if dirx:
        slot = box(min(hx, cx + dirx * l + dirx * 2), max(hx, cx + dirx * l + dirx * 2), hy - 0.6, hy + 0.6, z0 - 1, z0 + t + 1)
        mouth = box(min(hx, cx + dirx * (l + 2)), max(hx, cx + dirx * (l + 2)), hy - 3.3, hy + 3.3, z0 - 1, z0 + 2.6)
    else:
        slot = box(hx - 0.6, hx + 0.6, min(hy, cy + diry * (l + 2)), max(hy, cy + diry * (l + 2)), z0 - 1, z0 + t + 1)
        mouth = box(hx - 3.3, hx + 3.3, min(hy, cy + diry * (l + 2)), max(hy, cy + diry * (l + 2)), z0 - 1, z0 + 2.6)
    return tab, [cup, hole, slot, mouth]

def telaio():
    X0, X1 = -L / 2 - WALL, L / 2 + WALL
    parts = [
        box(X0, X1, YF - WALL, YF, 0, HW),            # parete davanti
        box(X0, X1, -YF, -YF + WALL, 0, HW),          # parete dietro
        box(X0, X0 + WALL, -YF, YF, 0, HW),           # testata sx
        box(X1 - WALL, X1, -YF, YF, 0, HW),           # testata dx
        box(X0, X1, -YF, YF, HW, HW + TOP),           # piano superiore
    ]
    cuts = []
    # angoli rinforzati con fori per il pettine (vite M3 autofilettante)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (L / 2 - 4), sy * (YF - 4)
            parts.append(box(cx - 4, cx + 4, cy - 4, cy + 4, 0, 12))
            cuts.append(cylZ(1.3, -1, 10, cx, cy))
    # linguette ganci laterali (cavi portanti) e mozzetti PCB
    for sx in (-1, 1):
        t, c = tab_keyhole(sx * X1, 0, HW + TOP - 4, sx, 0)
        parts.append(t); cuts += c
    PCBX = -35.0   # scheda 50 x 35, fori M3 a 43 x 28: distanziali M3 da 6 mm
    for dx in (-21.5, 21.5):
        for dy in (-14, 14):
            cuts.append(cylZ(1.3, HW - 1, HW + TOP + 1, PCBX + dx, dy))
    # feritoie servo e asole viti alette
    for nome, lato, x, d, _ in SERVI:
        yw0, yw1 = (YF - WALL - 1, YF + 1) if lato == 'F' else (-YF - 1, -YF + WALL + 1)
        cuts.append(box(x - SLOT_W / 2, x + SLOT_W / 2, yw0, yw1, ZS0, ZS0 + SLOT_L))
        zc = ZS0 + SLOT_L / 2
        for s in (-1, 1):
            zh = zc + s * SV_HOLE_SPAN / 2
            cuts.append(hull(cylY(0.9, yw0, yw1, x, zh - 0.9), cylY(0.9, yw0, yw1, x, zh + 0.9)))
    # passaggi cavi servo nel piano superiore
    for x0, x1 in ((-70, -30), (30, 70)):
        cuts.append(box(x0, x1, -5, 5, HW - 1, HW + TOP + 1))
    # asole per la fascetta del pacco pile (lato dx)
    for x in (17, 70):
        cuts.append(box(x - 1.5, x + 1.5, -13, 13, HW - 1, HW + TOP + 1))
    # fori M3 per il montante del gancio centrale
    for dx in (-6, 6):
        cuts.append(cylZ(1.3, HW - 1, HW + TOP + 1, dx, 0))
    # alleggerimenti nelle pareti fra i servo (finestre)
    for lato_y, xs in ((YF - WALL / 2, (-36, 0, 36)), (-YF + WALL / 2, (-48, -17, 17, 50))):
        for x in xs:
            w = 8 if abs(x) < 40 else 6
            cuts.append(box(x - w / 2, x + w / 2, lato_y - 3, lato_y + 3, 14, 30))
    body = union(parts)
    return body - union(cuts)

def montante():
    """Montante del gancio centrale: il terzo cavo sale verso il fondo (-Y)."""
    H = 22.0
    parts = [box(-11, 11, -8, 8, 0, 4), box(-5, 5, -5, 5, 0, H)]
    t, c = tab_keyhole(0, -5, H - 4, 0, -1, w=14, l=13)
    parts.append(t)
    cuts = c + [cylZ(1.7, -1, 5, dx, 0) for dx in (-6, 6)] + [cylZ(3.1, 4, 8, dx, 0) for dx in (-6, 6)]
    parts.append(hull(box(-5, 5, -5, 5, 4, H), box(-5, 5, -18, -14, H - 4, H)))
    return union(parts) - union(cuts)

def puleggia(dg):
    """Puleggia a gola a V. dg = diametro sul fondo della gola. Tasca per il corno a due bracci."""
    R = dg / 2; Rf = R + 2.5
    zs = [0, 1.2, 4.2, 5.2, 8.2, 9.4]
    p = union([cylZ(Rf, zs[0], zs[1]), cylZ(Rf, zs[1], zs[2], r2=R), cylZ(R, zs[2], zs[3]),
               cylZ(R, zs[3], zs[4], r2=Rf), cylZ(Rf, zs[4], zs[5])])
    arm = min(13.8, Rf - 3.2)
    pocket = hull(cylZ(3.85, PUL_T - 2.2, PUL_T + 1), cylZ(2.35, PUL_T - 2.2, PUL_T + 1, arm, 0),
                  cylZ(2.35, PUL_T - 2.2, PUL_T + 1, -arm, 0))
    cuts = [pocket, cylZ(2.6, -1, PUL_T + 1),
            cylZ(0.8, -1, PUL_T + 1, 0, R + 0.4)]          # foro per annodare il filo
    return p - union(cuts)

def pettine():
    """Guidafili sotto il carrello: due barre con gli occhielli (davanti e dietro) unite alle
    estremita', con 4 colonnine che si avvitano agli angoli del telaio (viti M3 x 12)."""
    X = L / 2 + WALL
    zt = Z_PETT
    parts, cuts = [], []
    for sy in (-1, 1):
        parts.append(box(-X, X, sy * Y_GROOVE - 5, sy * Y_GROOVE + 5, zt - PETT_T, zt))
    for sx in (-1, 1):
        parts.append(box(sx * (L / 2 - 4) - 4, sx * (L / 2 - 4) + 4, -Y_GROOVE - 5, Y_GROOVE + 5, zt - PETT_T, zt))
    parts.append(box(-4, 4, -Y_GROOVE - 5, Y_GROOVE + 5, zt - PETT_T, zt))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (L / 2 - 4), sy * (YF - 4)
            parts.append(box(cx - 3.5, cx + 3.5, cy - 3.5, cy + 3.5, zt - 0.01, 0))
            cuts.append(cylZ(3.2, zt - PETT_T - 1, -5, cx, cy))     # canna per il cacciavite
            cuts.append(cylZ(1.7, -6, 1, cx, cy))                   # passaggio vite M3
    for nome, lato, x, d, side in SERVI:
        y = Y_GROOVE if lato == 'F' else -Y_GROOVE
        xo = x + side * d / 2
        cuts.append(cylZ(1.0, zt - PETT_T - 1, zt + 1, xo, y))
        cuts.append(cylZ(1.0, zt - 1.2, zt + 0.01, xo, y, r2=2.2))
        cuts.append(cylZ(2.2, zt - PETT_T - 0.01, zt - PETT_T + 1.2, xo, y, r2=1.0))
    return union(parts) - union(cuts)

def terminale():
    """Cilindretto D6 x 5 da annodare all'estremita' di ogni cavo di sospensione."""
    return cylZ(3.0, 0, 5) - union([cylZ(0.8, -1, 6), cylZ(1.6, 3.5, 6)])

def fermaglio():
    """Cappuccio che chiude l'imbocco dell'asola (si infila a pressione sulla linguetta)."""
    o = box(0, 8, -9.5, 9.5, -1.6, 5.6)
    i = box(-1, 5.5, -8.2, 8.2, 0.0 - 0.2, 4.0 + 0.2)
    return o - i - box(-1, 9, -0.9, 0.9, 4.0, 6)   # feritoia per il cavo

def pezzi():
    return {
        'telaio': telaio(), 'montante_gancio': montante(), 'pettine': pettine(),
        'puleggia_22': puleggia(22), 'puleggia_28': puleggia(28), 'puleggia_44': puleggia(44),
        'terminale': terminale(), 'fermaglio': fermaglio(),
    }
