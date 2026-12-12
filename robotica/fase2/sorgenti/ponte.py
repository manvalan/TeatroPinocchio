# -*- coding: utf-8 -*-
"""Ponte corsia (fase 2). Unita' mm, PETG. Riferimento locale della testata sinistra:
X lungo il ponte (verso il centro +), Y avanti(+)/fondo(-) cioe' la direzione di scorrimento,
Z su; z=0 = faccia superiore del listello-binario laterale. Il binario e' centrato su x=0."""
import math, numpy as np
from manifold3d import Manifold as M, CrossSection as CS
from lib import box, cylZ, cylX, cylY, hull, union

# ---------- legno e commerciali (da verificare)
RAIL_W = 40.0          # binario laterale: listello 40 x 20 posato di piatto
BAR_W, BAR_H = 40.0, 20.0   # ponte: listello 40 x 20 (40 in Y)
SPAN = 1600.0          # interasse dei binari (larghezza del teatrino)
B608_D, B608_W = 22.0, 7.0
B623_D, B623_W = 10.0, 4.0
NEMA = 42.3; NEMA_HOLES = 31.0; NEMA_BOSS = 22.2
SHAFT = 8.0
G = 0.3                # gioco
# ---------- ingranaggi modulo 1,5
MOD = 1.5; Z_PIN = 16; PA = math.radians(20)
R_PITCH = MOD * Z_PIN / 2                  # 12
RACK_BASE = 6.0
Z_PITCH_LINE = RACK_BASE + 1.25 * MOD       # linea primitiva della cremagliera
Z_SHAFT = Z_PITCH_LINE + R_PITCH            # asse del tondino sopra il binario
X_RACK = (4.0, 16.0)                        # cremagliera sulla meta' interna del binario
X_WHEEL = -11.0                             # ruote (cuscinetti 608) sulla meta' esterna
Y_WHEEL = 35.0
Z_BAR = 34.0                                # faccia inferiore del listello-ponte
Y_CAVI = -30.0                              # piano dei cavi portanti (dietro il listello)

def involute_gear(z, m, pa=PA, clearance=0.25, npts=8):
    rp = m * z / 2; rb = rp * math.cos(pa); ra = rp + m; rf = rp - (1 + clearance) * m
    def inv(a): return math.tan(a) - a
    ap = math.acos(rb / rp); half = math.pi / (2 * z) + inv(ap)   # semi-spessore angolare alla base
    pts = []
    for k in range(z):
        c = 2 * math.pi * k / z
        flank = []
        for i in range(npts + 1):
            r = rb + (ra - rb) * i / npts
            if r < rb: r = rb
            a = math.acos(rb / r); t = half - inv(a)
            flank.append((r, t))
        left = [(r * math.cos(c - t), r * math.sin(c - t)) for r, t in flank]
        right = [(r * math.cos(c + t), r * math.sin(c + t)) for r, t in reversed(flank)]
        r0 = max(rf, 0.5)
        pts.append((r0 * math.cos(c - half - 0.04), r0 * math.sin(c - half - 0.04)))
        pts += left + right
        pts.append((r0 * math.cos(c + half + 0.04), r0 * math.sin(c + half + 0.04)))
    return CS([pts])

def pignone():
    """Pignone z16 m1,5 spesso 12, foro 8 con grano M3 radiale (dado nella tasca)."""
    g = M.extrude(involute_gear(Z_PIN, MOD), 12.0)
    cuts = [cylZ(SHAFT / 2 + 0.15, -1, 13), cylX(1.6, 0, 11, 0, 6.0), box(5.2, 7.8, -2.9, 2.9, 6 - 2.9, 13)]
    return g - union(cuts)

def cremagliera(lung=200.0, w=X_RACK[1] - X_RACK[0]):
    """Spezzone di cremagliera: denti lungo Y, si avvita sul binario (3 viti da legno 3,5)."""
    p = math.pi * MOD; ha = MOD; hf = 1.25 * MOD
    top = RACK_BASE + hf + ha; base = RACK_BASE
    tw_pitch = p / 2; dt = math.tan(PA)
    teeth = []
    n = int(lung // p)
    for i in range(n):
        y0 = i * p + p / 4
        yl = y0 - tw_pitch / 2; yr = y0 + tw_pitch / 2
        prof = [(yl - hf * dt, base + 0.0), (yr + hf * dt, base), (yr - ha * dt, top), (yl + ha * dt, top)]
        cs = CS([[(y, z) for y, z in prof]])
        t = M.extrude(cs, w).rotate((90, 0, 90)).translate((0, 0, 0))
        teeth.append(t)
    body = box(0, w, 0, n * p, 0, base + 0.01)
    # l'extrude di (y,z) lungo X: costruiamo esplicitamente
    r = union([body] + [m for m in teeth])
    holes = [cylZ(1.9, -1, base + 5, w / 2, y) for y in (p * 2.5, n * p / 2 + p / 4, n * p - p * 2.5)]
    heads = [cylZ(3.6, base - 2.5, base + 10, w / 2, y, r2=3.6) for y in (p * 2.5, n * p / 2 + p / 4, n * p - p * 2.5)]
    return r - union(holes)

def testata(motore=True):
    parts, cuts = [], []
    # parete esterna con labbro che scorre contro il fianco del binario
    parts.append(box(-RAIL_W / 2 - 4.5, -RAIL_W / 2 + 0.5 - G * 0 - 0.0, -45, 45, -14, 44))
    cuts.append(box(-RAIL_W / 2 - 0.5 + 0.0, -RAIL_W / 2 + 1, -46, 46, -15, 1.0))   # gioco 0,5 sul fianco
    # parete fra ruote e cremagliera
    parts.append(box(-3, 2, -45, 45, 1.0, 44))
    # parete del cuscinetto del tondino
    parts.append(box(19, 27, -26, 26, 1.0, 44))
    # piano superiore e alloggio del listello-ponte
    parts.append(box(-RAIL_W / 2 - 4.5, 27, -45, 45, 44, 50))
    parts.append(box(27, 80, -BAR_W / 2 - 4, BAR_W / 2 + 4, Z_BAR - 3, Z_BAR + BAR_H + 3))
    cuts.append(box(29, 81, -BAR_W / 2 - G, BAR_W / 2 + G, Z_BAR - G, Z_BAR + BAR_H + G))
    for x in (45, 68):
        cuts.append(cylZ(2.0, Z_BAR + BAR_H - 1, Z_BAR + BAR_H + 4, x, 0))          # viti da legno dall'alto
        cuts.append(cylZ(4.0, Z_BAR + BAR_H + 1.5, Z_BAR + BAR_H + 4, x, 0))
    # ruote: cuscinetti 608 su vite M8 fra parete esterna e parete interna
    for y in (-Y_WHEEL, Y_WHEEL):
        cuts.append(cylX(4.1, -RAIL_W / 2 - 6, 3, y, B608_D / 2 + 0.0))
        cuts.append(box(-18, -4, y - 12.5, y + 12.5, -1, 23.5))               # vano ruota
    # tondino: cuscinetto 608 nella parete, foro passante nelle altre
    cuts.append(cylX(B608_D / 2 + 0.1, 19.5, 27.1, 0, Z_SHAFT))
    cuts.append(cylX(SHAFT / 2 + 1.0, -40, 30, 0, Z_SHAFT))
    # vano pignone (il pignone sta sopra la cremagliera)
    cuts.append(box(2.5, 18.5, -16, 16, 1.0, 34.5))
    cuts.append(box(-2.9, 1.9, -10, 10, Z_SHAFT - 5, Z_SHAFT + 5))           # passaggio mozzo
    # rinvio del cavo portante: staffa dietro il listello, puleggia su 623ZZ con asse lungo Y
    xr = 92.0; zr = 108.0
    parts.append(box(78, 104, Y_CAVI - 14, -BAR_W / 2 - 4, Z_BAR - 3, Z_BAR + 3))
    parts.append(box(80, 104, Y_CAVI - 14, Y_CAVI - 8, Z_BAR - 3, zr + 9))
    parts.append(box(80, 104, Y_CAVI + 8, Y_CAVI + 10.5, Z_BAR + BAR_H + 3, zr + 9))
    cuts.append(cylY(1.65, Y_CAVI - 15, Y_CAVI + 11, xr, zr))
    cuts.append(hull(cylZ(2.5, Z_BAR - 4, Z_BAR + 4, xr - 10, Y_CAVI), cylZ(2.5, Z_BAR - 4, Z_BAR + 4, xr - 14, Y_CAVI)))   # passaggio del cavo che scende
    cuts.append(box(79, 105, Y_CAVI - 8.01, Y_CAVI + 8.01, Z_BAR + BAR_H + 3.01, zr + 20))
    # supporti microinterruttori finecorsa (davanti e dietro), fori 2,2 a 9,5
    for s in (-1, 1):
        parts.append(box(-RAIL_W / 2 - 4.5, -RAIL_W / 2 - 0.5, s * 45, s * 52, -14, 8))
        for z in (-10.0, -0.5):
            cuts.append(cylY(1.1, s * 44, s * 53, -RAIL_W / 2 - 2.5, z))
    if motore:
        # flangia NEMA17 coassiale col tondino, fuori dal binario (giunto 5x8)
        xf = -RAIL_W / 2 - 4.5 - 45
        parts.append(box(xf - 5, xf, -NEMA / 2, NEMA / 2, Z_SHAFT - NEMA / 2, Z_SHAFT + NEMA / 2))
        for s in (-1, 1):
            parts.append(box(xf - 5, -RAIL_W / 2 - 4.5 + 0.01, s * NEMA / 2 - (5 if s > 0 else 0), s * NEMA / 2 + (0 if s > 0 else 5), Z_SHAFT - NEMA / 2, Z_SHAFT + NEMA / 2))
        parts.append(box(xf - 5, -RAIL_W / 2 - 4.5 + 0.01, -NEMA / 2, NEMA / 2, Z_SHAFT + NEMA / 2 - 5, Z_SHAFT + NEMA / 2))
        cuts.append(cylX(NEMA_BOSS / 2 + 0.3, xf - 6, xf + 1, 0, Z_SHAFT))
        for dy in (-1, 1):
            for dz in (-1, 1):
                cuts.append(cylX(1.7, xf - 6, xf + 1, dy * NEMA_HOLES / 2, Z_SHAFT + dz * NEMA_HOLES / 2))
    return union(parts) - union(cuts)

def supporto_argano():
    """Torretta che tiene il NEMA17 con l'albero in su, avvitata sul listello-ponte."""
    S = NEMA + 2 * G; H = 40.0; t = 3.0
    o = box(-S / 2 - t, S / 2 + t, -S / 2 - t, S / 2 + t, 0, H + 4)
    i = box(-S / 2, S / 2, -S / 2, S / 2, -1, H)
    p = o - i
    cuts = [cylZ(NEMA_BOSS / 2 + 0.3, H - 1, H + 5)]
    for dx in (-1, 1):
        for dy in (-1, 1):
            cuts.append(cylZ(1.7, H - 1, H + 5, dx * NEMA_HOLES / 2, dy * NEMA_HOLES / 2))
    # piedini con fori per viti da legno, finestre per il cavo motore e l'aria
    for s in (-1, 1):
        p = p + box(-S / 2 - t - 12, -S / 2 - t + 0.01, s * 8 - 6, s * 8 + 6, 0, 4) if s < 0 else p + box(S / 2 + t - 0.01, S / 2 + t + 12, s * 8 - 6, s * 8 + 6, 0, 4)
    for x in (-S / 2 - t - 6, S / 2 + t + 6):
        for y in (-8, 8):
            cuts.append(cylZ(2.0, -1, 5, x, y))
    cuts.append(box(-12, 12, S / 2 - 1, S / 2 + t + 1, 4, 16))
    cuts.append(box(-S / 2 - t - 1, -S / 2 + 1, -10, 10, 8, 30))
    return p - union(cuts)

def tamburo():
    """Tamburo D30 con gola elicoidale passo 1,2 mm (circa 24 giri = 2,2 m di cavo).
    Mozzo in basso: foro D5 a D per l'albero del NEMA17 con grano M3."""
    R = 15.0; L = 30.0; pitch = 1.2; z0 = 10.2
    body = union([cylZ(8, 0, 8.01), cylZ(R + 1.2, 8, z0), cylZ(R, z0, z0 + L), cylZ(R + 1.2, z0 + L, z0 + L + 2.2)])
    groove = []
    for i in range(int(L / pitch * 24)):
        a = 2 * math.pi * i / 24; z = z0 + 1 + pitch * i / 24
        if z > z0 + L - 1: break
        groove.append(M.sphere(0.45, 8).translate((R * math.cos(a), R * math.sin(a), z)))
    d = cylZ(2.6, -1, z0 + L + 3) - box(1.95, 4, -4, 4, -2, z0 + L + 4)
    cuts = [d, cylX(1.6, 0, 10, 0, 4.0), box(3.6, 6.4, -3.1, 3.1, 4 - 3.1, 4 + 3.1) + box(3.6, 6.4, -3.1, 3.1, -1, 4),
            cylZ(0.8, z0 - 3, z0 + 3, R - 1.5, 0)]
    return body - union(groove) - union(cuts)

def puleggia_rinvio():
    """Puleggia D20 per cuscinetto 623ZZ (3x10x4), gola a V."""
    R = 10.0; Rf = 12.5
    p = union([cylZ(Rf, 0, 1), cylZ(Rf, 1, 3, r2=R), cylZ(R, 3, 3.6), cylZ(R, 3.6, 5.6, r2=Rf), cylZ(Rf, 5.6, 6.6)])
    return p - cylZ(B623_D / 2 + 0.05, -1, 8)

def montante_centrale():
    """Montante del rinvio centrale (spesso 16, si stampa coricato): abbraccia il listello e porta
    in alto, 50 mm verso il fondo rispetto al piano dei cavi, un anello guidafilo in ceramica
    da canna da pesca (diametro esterno 10)."""
    H = 200.0; T = 8.0
    base = Z_BAR + BAR_H
    parts = [box(-T, T, -BAR_W / 2 - 4, BAR_W / 2 + 4, Z_BAR - 4, base + 4),
             box(-T, T, -BAR_W / 2 - 4, -BAR_W / 2 + 6, Z_BAR - 4, base + H)]
    top = base + H
    y_eye = Y_CAVI - 50
    parts.append(hull(box(-T, T, -BAR_W / 2 - 4, -BAR_W / 2 + 6, top - 90, top),
                      box(-T, T, y_eye - 9, y_eye + 9, top - 10, top)))
    cuts = [box(-T - 1, T + 1, -BAR_W / 2 - G, BAR_W / 2 + G, Z_BAR - G, base + G),
            cylZ(5.1, top - 11, top + 1, 0, y_eye),
            cylZ(5.1, top - 40, top - 10, 0, y_eye, r2=3.0),
            cylY(2.0, BAR_W / 2 - 1, BAR_W / 2 + 5, 0, Z_BAR + BAR_H / 2),
            cylY(2.0, -BAR_W / 2 - 5, -BAR_W / 2 + 1, 0, Z_BAR + BAR_H / 2)]
    return union(parts) - union(cuts)

def supporto_tondino():
    """Supporto intermedio del tondino sotto il listello (cuscinetto 608)."""
    zs = Z_SHAFT - Z_BAR       # quota asse rispetto alla faccia inferiore del listello (negativa)
    p = box(-6, 6, -BAR_W / 2 - 4, BAR_W / 2 + 4, zs - 15, 0) + box(-6, 6, -BAR_W / 2 - 4, BAR_W / 2 + 4, 0, BAR_H + 4)
    cuts = [box(-7, 7, -BAR_W / 2 - G, BAR_W / 2 + G, 0, BAR_H + G),
            cylX(B608_D / 2 + 0.1, -3.5, 3.6, 0, zs), cylX(SHAFT / 2 + 1, -7, 7, 0, zs),
            cylZ(2.0, BAR_H - 1, BAR_H + 5, 0, 0)]
    return p - union(cuts)

def battuta():
    """Battuta di fine corsa da avvitare sul fianco del binario (davanti e dietro)."""
    return box(0, 12, 0, 15, 0, 22) - union([cylX(2.0, -1, 13, 7.5, 6), cylX(2.0, -1, 13, 7.5, 16)])

def culla():
    """Culla di parcheggio: forcella in cui si appoggia la linguetta del carrello, su un tondino
    di legno D10 appeso al listello in quinta. Posizione nota per l'azzeramento."""
    clamp = box(-10, 10, -10, 10, 0, 20) - cylZ(5.15, -1, 21) - cylX(1.6, -11, 0, 0, 10)
    fork = box(-14, 14, -10, 10, 20, 26) + box(-14, -8, -10, 10, 26, 40) + box(8, 14, -10, 10, 26, 40)
    return union([clamp, fork])

def supporto_scheda():
    """Piastra per la scheda ponte 100 x 80 (fori M3 a 92 x 72), a cavallo del listello."""
    p = box(-50, 50, -45, 45, 0, 3) + box(-50, 50, -BAR_W / 2 - 4, -BAR_W / 2 + 0.01, -BAR_H, 0) + box(-50, 50, BAR_W / 2 - 0.01, BAR_W / 2 + 4, -BAR_H, 0)
    cuts = [cylZ(1.3, -1, 4, dx, dy) for dx in (-46, 46) for dy in (-36, 36)]
    cuts += [box(-30, 30, -30, 30, -1, 4)]
    cuts += [cylZ(2.0, -1, 4, dx, 0) for dx in (-40, 40)]
    p = p + box(-36, -24, -3, 3, 0, 3) + box(24, 36, -3, 3, 0, 3)
    return p - union(cuts)

def pezzi():
    return {'testata_sx_motore': testata(True), 'testata_dx': testata(False).mirror((1, 0, 0)),
            'pignone': pignone(), 'cremagliera_200': cremagliera(), 'supporto_argano': supporto_argano(),
            'tamburo': tamburo(), 'puleggia_rinvio': puleggia_rinvio(), 'montante_centrale': montante_centrale(),
            'supporto_tondino': supporto_tondino(), 'battuta': battuta(), 'culla': culla(), 'supporto_scheda': supporto_scheda()}
