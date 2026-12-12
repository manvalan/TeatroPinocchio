"""Bilancino a una mano (PETG), coordinate d'uso = coordinate di stampa:
X lungo l'asta (0 coda -> 175 punta), Y di lato, Z su."""
import math
from lib import *
from parts import FORK_W, FORK_GAP, TONGUE, HOLE_D, STR_R, KNOT_R

ROD_L, ROD_W, ROD_H = 175.0, 14.0, FORK_W     # alta 10,6 = presa del perno al giunto a mezzo legno
X_TAIL, X_ROCK, X_HOOK, X_BAR, X_RING = 6.0, 97.0, 124.0, 146.0, 165.0
PIVOT_H = ROD_H + 8.7          # asse bilanciere/gancio (fermo a ±30°)
CHEEK_R = 6.0
BAR_L, BAR_W = 124.0, FORK_W
ROCK_L = 104.0

def cheeks(xc):
    h, g = FORK_W / 2, FORK_GAP / 2
    prof = box(-h, h, -CHEEK_R, CHEEK_R, ROD_H - 0.5, PIVOT_H) + cylX(CHEEK_R, -h, h, 0, PIVOT_H)
    prof = prof - box(-g, g, -10, 10, ROD_H, 40)
    return prof.translate((xc, 0, 0))

def pivot_hole(xc):
    return tearX(HOLE_D / 2, xc - 7, xc + 7, 0, PIVOT_H, up='z')

def rod():
    c = 1.5
    m = hull(box(0, ROD_L, -ROD_W / 2, ROD_W / 2, 0, ROD_H - c),
             box(c, ROD_L - c, -ROD_W / 2 + c, ROD_W / 2 - c, ROD_H - c, ROD_H))
    # arrotonda in pianta coda e punta
    m = m ^ (box(7, ROD_L - 7, -10, 10, -1, 20) + cylZ(7, -1, 20, 7, 0) + cylZ(7, -1, 20, ROD_L - 7, 0))
    m = m + cheeks(X_ROCK) + cheeks(X_HOOK)
    m = m - pivot_hole(X_ROCK) - pivot_hole(X_HOOK)
    # giunto a mezzo legno per la barra testa + foro perno verticale
    m = m - box(X_BAR - BAR_W / 2 - 0.2, X_BAR + BAR_W / 2 + 0.2, -10, 10, ROD_H / 2, ROD_H + 1)
    m = m - cylZ(HOLE_D / 2, -1, ROD_H + 1, X_BAR, 0)
    # filo 4 (schiena) in coda: foro + sede nodo sopra
    m = m - cylZ(STR_R + 0.05, -1, ROD_H + 1, X_TAIL, 0, seg=16) - cylZ(KNOT_R + 0.2, ROD_H - 2, ROD_H + 1, X_TAIL, 0, seg=24)
    # anello del filo 3 (mani): foro Ø5 svasato sopra e sotto, il filo scorre
    m = m - cylZ(2.5, -1, ROD_H + 1, X_RING, 0) - cylZ(4.0, -0.01, 1.5, X_RING, 0, r2=2.5) - cylZ(2.5, ROD_H - 1.5, ROD_H + 0.01, X_RING, 0, r2=4.0)
    # zigrinatura impugnatura: scanalature leggere sui fianchi
    for i in range(7):
        x = 22 + i * 9
        for sy in (-1, 1):
            m = m - cylZ(1.0, 2.0, ROD_H - 2.5, x, sy * (ROD_W / 2 + 0.4), seg=16)
    return m

def head_bar():
    """Barra testa: in coordinate d'uso (centrata su X_BAR)."""
    h = BAR_W / 2
    m = hull(cylZ(h, 0, ROD_H - 1.2, X_BAR, -BAR_L / 2 + h), cylZ(h, 0, ROD_H - 1.2, X_BAR, BAR_L / 2 - h),
             cylZ(h - 1.2, ROD_H - 1.2, ROD_H, X_BAR, -BAR_L / 2 + h), cylZ(h - 1.2, ROD_H - 1.2, ROD_H, X_BAR, BAR_L / 2 - h))
    m = m - box(X_BAR - 10, X_BAR + 10, -ROD_W / 2 - 0.2, ROD_W / 2 + 0.2, -1, ROD_H / 2)
    m = m - cylZ(HOLE_D / 2, -1, ROD_H + 1, X_BAR, 0)
    for sy in (-1, 1):
        y = sy * (BAR_L / 2 - 6)
        m = m - cylZ(STR_R + 0.05, -1, ROD_H + 1, X_BAR, y, seg=16) - cylZ(KNOT_R + 0.2, ROD_H - 2, ROD_H + 1, X_BAR, y, seg=24)
    return m

def rocker():
    """Bilanciere ginocchia (linguetta 4 mm), in coordinate d'uso."""
    t = TONGUE / 2
    bar = hull(cylX(5.0, -t, t, -ROCK_L / 2 + 7, PIVOT_H), cylX(5.0, -t, t, ROCK_L / 2 - 7, PIVOT_H))
    pads = cylX(7.0, -t, t, -ROCK_L / 2 + 7, PIVOT_H) + cylX(7.0, -t, t, ROCK_L / 2 - 7, PIVOT_H)
    boss = cylX(CHEEK_R, -t, t, 0, PIVOT_H)
    m = bar + pads + boss
    m = m - cylX(HOLE_D / 2, -5, 5, 0, PIVOT_H)
    for sy in (-1, 1):
        m = m - cylX(STR_R + 0.1, -5, 5, sy * (ROCK_L / 2 - 7), PIVOT_H - 3.0, seg=16)
    return m.translate((X_ROCK, 0, 0))

def hook():
    """Gancio fisso (linguetta 4 mm): la base squadrata appoggia sull'asta e non ruota."""
    t = TONGUE / 2
    base = box(-t, t, -CHEEK_R, CHEEK_R, ROD_H + 0.3, PIVOT_H) + cylX(CHEEK_R, -t, t, 0, PIVOT_H)
    zs = PIVOT_H + 26
    shank = box(-t, t, -3, 3, PIVOT_H, zs)
    yc = -6.5
    ring = (cylX(9.5, -t, t, yc, zs) - cylX(3.5, -t - 1, t + 1, yc, zs)) ^ box(-t, t, -30, 30, zs, zs + 20)
    tipc = box(-t, t, yc - 9.5, yc - 3.5, zs - 5, zs + 0.01) + cylX(3.0, -t, t, yc - 6.5, zs - 5)
    m = base + shank + ring + tipc
    m = m - cylX(HOLE_D / 2, -5, 5, 0, PIVOT_H)
    return m.translate((X_HOOK, 0, 0))

def comb():
    """Pettine fermafili: 6 tacche, foro per appenderlo al gancio."""
    m = hull(cylZ(4, 0, 4, 4, 4), cylZ(4, 0, 4, 76, 4), cylZ(4, 0, 4, 4, 18), cylZ(4, 0, 4, 76, 18))
    for i in range(6):
        x = 12 + i * 11.2
        m = m - box(x - 0.5, x + 0.5, 10, 30, -1, 5) - hull(box(x - 0.5, x + 0.5, 19, 19.01, -1, 5), box(x - 2.0, x + 2.0, 22.5, 22.6, -1, 5))
    m = m - cylZ(3.0, -1, 5, 40, 6) if False else m
    m = m - cylZ(3.5, -1, 5, 40 + 0, 5.5)
    return m
