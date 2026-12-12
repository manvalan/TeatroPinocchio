"""Pinocchio 18 cm: tutti i pezzi, in coordinate 'in piedi' assemblate.
Snodo S1: forcella 3+4,6+3 = 10,6 mm, linguetta 4 mm, perno D Ø4, foro Ø4,3.
Snodo S2: fori Ø2,6 per anellini di cordino."""
import math
from lib import *

PIN_D = 4.0
HOLE_D = 4.3             # gioco 0,3 (provino, 2 tacche)
CHEEK = 3.0
TONGUE = 4.0            # gola 4,6 -> 0,3 per lato
FORK_GAP = 4.6
FORK_W = 10.6           # = presa del perno
EYE_R = 1.3             # foro S2 Ø2,6
STR_R = 0.85            # foro filo Ø1,7 (ripassabile a 1,5-1,8)
KNOT_R = 2.1            # sede nodo Ø4,2
# ---- graffette di filo (anellino di filo Ø1 chiuso con stagno) per collo e spalle
WIRE_D = 1.0            # filo di ferro zincato o rame stagnato Ø1
WIRE_HOLE_R = 0.9       # foro Ø1,8 negli occhielli
FIN_T = 4.0             # spessore occhiello
RING_ID_SHOULDER = 10.0 # diametro interno anellino spalle e polsi (mandrino Ø10 della dima)
RING_ID_NECK = 12.0     # diametro interno anellino collo (mandrino Ø12)
LIP_W = 2.4             # spessore dente di fermo
LIP_GAP = 0.3

def wire_hole(axis, x, y, z, L, up=None):
    """Foro a clessidra per l'anellino di filo: gola Ø1,8 a meta' occhiello, svasato 35°
    verso le due facce, cosi' il filo puo' inclinarsi. up: punta a goccia ('y' o 'z') se orizzontale."""
    r0 = WIRE_HOLE_R
    r1 = r0 + (L / 2 + 0.3) * math.tan(math.radians(35))
    h = L / 2 + 0.3
    if axis == 'x':
        a = cylX(r0, x - 0.01, x + h, y, z, r2=r1, seg=24); b = cylX(r1, x - h, x + 0.01, y, z, r2=r0, seg=24)
    else:
        a = cylY(r0, y - 0.01, y + h, x, z, r2=r1, seg=24); b = cylY(r1, y - h, y + 0.01, x, z, r2=r0, seg=24)
    if up is None:
        return a + b
    off = {'y': (0, r1 * 1.414, 0), 'z': (0, 0, r1 * 1.414)}[up]
    p = sphere(0.01, x + off[0], y + off[1], z + off[2], seg=6)
    pa = sphere(0.01, x + off[0], y + off[1], z + off[2], seg=6)
    return hull(a, p) + hull(b, pa)

# ---------------------------------------------------------------- snodo S1
def tongue_end(D, ze, s, neck, cut_front=False, cut_back=False):
    R = D / 2
    y0 = LIP_W + LIP_GAP if cut_back else 0
    y1 = D - (LIP_W + LIP_GAP) if cut_front else D
    t = TONGUE / 2
    n = box(-t, t, y0, y1, min(ze, ze + s * (neck + 0.6)), max(ze, ze + s * (neck + 0.6)))
    return n + cylX(R, -t, t, R, ze)

def fork_end(D, ze, s, body_end, lip=None, lip_top=None, floor=0.6):
    """Forcella con asse in ze; il corpo del pezzo sta dal lato s (+1 sopra, -1 sotto).
    body_end: quota dove inizia il corpo largo. lip: 'front'|'back'."""
    R = D / 2
    h = FORK_W / 2
    zf = ze + s * (R + floor)          # fondo forcella
    blk = box(-h, h, 0, D, min(ze, body_end), max(ze, body_end)) + cylX(R, -h, h, R, ze)
    g = FORK_GAP / 2
    far = ze - s * (R + 6)
    blk = blk - box(-g, g, -1, D + 1, min(zf, far), max(zf, far))
    if lip:
        ly0, ly1 = (D - LIP_W, D) if lip == 'front' else (0, LIP_W)
        zt = ze - s * lip_top
        lipb = box(-h, h, ly0, ly1, min(ze, zt), max(ze, zt))
        z0 = math.sqrt(R ** 2 - (R - LIP_W - LIP_GAP) ** 2) + 0.3
        zz = ze - s * z0
        lipb = lipb - box(-g, g, ly0 - 1, ly1 + 1, min(ze + s, zz), max(ze + s, zz))
        blk = blk + lipb
    return blk

def pin_hole(D, ze, half=7):
    return tearX(HOLE_D / 2, -half, half, D / 2, ze, up='y')

def str_hole_y(x, z, D, knot=True):
    h = cylY(STR_R, -1, D + 1, x, z, seg=16)
    if knot:
        h = h + cylY(KNOT_R, -1, 1.5, x, z, seg=24)   # sede nodo sul dorso (lato piatto)
    return h

# ---------------------------------------------------------------- quote
LEG_D, ARM_D = 12.0, 11.0
Z_KNEE, Z_HIP = 40.0, 78.0
KNEE_NECK = 10.0
HIP_NECK = 7.0
Z_ELB, Z_SH_ARM, Z_WRIST, Z_HAND_EYE = 92.0, 120.0, 66.0, 57.0
ELB_NECK = 9.0
X_LEG, X_ARM, X_SH = 9.5, 25.0, 13.0
HY = 8.5                 # centro testa in y
Z_HEAD = 155.0
HEAD_R = 14.0
Z_NOSE = 153.0

def thigh():
    D = LEG_D; R = D / 2
    body = rbox_y(-6, 6, Z_KNEE + KNEE_NECK, Z_HIP - (R + 0.6 + 1.5) + 0.4, 0, D, r=2.5)
    f = fork_end(D, Z_HIP, -1, Z_HIP - (R + 0.6 + 1.5))
    t = tongue_end(D, Z_KNEE, +1, KNEE_NECK, cut_front=True)
    m = body + f + t
    m = m - pin_hole(D, Z_HIP) - pin_hole(D, Z_KNEE)
    m = m - str_hole_y(0, Z_KNEE + 16, D)            # filo ginocchio (5/6)
    return m

def shin():
    D = LEG_D; R = D / 2
    zb = Z_KNEE - (R + 2.5 + 1.5)
    f = fork_end(D, Z_KNEE, -1, zb, lip='front', lip_top=KNEE_NECK - 1.0, floor=2.5)
    body = rbox_y(-5.5, 5.5, 6, zb + 0.4, 0, D, r=2.5)
    foot = rbox_y(-6.8, 6.8, 0, 10, 0, 24, r=3, ch=1.5)
    # punta: smusso sopra la punta per forma di scarpa (sagoma XZ resta stampabile)
    m = f + body + foot
    m = m - pin_hole(D, Z_KNEE)
    # sede dado M4 (zavorra) nella suola, a pressione con una goccia di colla
    hexp = M.cylinder(3.7, 7.3 / math.sqrt(3), 7.3 / math.sqrt(3), 6).translate((0, 13.5, -0.1))  # lato piatto in alto (ponte)
    m = m - hexp
    return m

def upper_arm():
    """Braccio destro (x>0) in coordinate locali; l'occhiello sul dorso sporge verso il busto."""
    D = ARM_D
    body = rbox_y(-5.3, 5.3, Z_ELB + ELB_NECK, 114.0, 0, D, r=4)
    t = tongue_end(D, Z_ELB, +1, ELB_NECK, cut_back=True)
    fin = hull(box(-1.8, 5.3, 0, FIN_T, 109, 115.5), cylY(3.6, 0, FIN_T, 1.8, 119), cylY(3.6, 0, FIN_T, 1.7, 119))
    m = body + t + fin
    m = m - pin_hole(D, Z_ELB) - wire_hole('y', 1.8, FIN_T / 2, 119, FIN_T)
    return m

def forearm():
    D = ARM_D; R = D / 2
    zb = Z_ELB - (R + 2.5 + 1.5)
    f = fork_end(D, Z_ELB, -1, zb, lip='back', lip_top=ELB_NECK - 1.0, floor=2.5)
    body = rbox_y(-5, 5, Z_WRIST + 2.5, zb + 0.4, 0, D, r=4)
    fin = hull(box(-3.6, 3.6, 0, FIN_T, Z_WRIST + 1, Z_WRIST + 4.0), cylY(3.6, 0, FIN_T, 0, Z_WRIST))   # occhiello polso
    m = f + body + fin
    m = m - pin_hole(D, Z_ELB) - wire_hole('y', 0, FIN_T / 2, Z_WRIST, FIN_T)
    return m

def hand(side=+1):
    D = 9.0
    m = rbox_y(-5, 5, 43, Z_HAND_EYE - 3.0, 0, D, r=4.5)
    fin = hull(box(-3.6, 3.6, 0, FIN_T, Z_HAND_EYE - 4.0, Z_HAND_EYE - 1), cylY(3.6, 0, FIN_T, 0, Z_HAND_EYE))
    m = m + fin
    # pollice verso il corpo (lato -x per la mano destra x>0)
    th = rbox_y(-7.5, -3, 47, 53, 0, 7, r=2.2, ch=1.0)
    if side < 0:
        th = th.mirror((1, 0, 0))
    m = m + th
    m = m - wire_hole('y', 0, FIN_T / 2, Z_HAND_EYE, FIN_T)
    m = m - str_hole_y(0, 48.5, D)                 # filo mani (3)
    return m

def torso():
    body = hull(ellipsoid(7, 15, 7, -10, 0, 119), ellipsoid(7, 15, 7, 10, 0, 119),
                ellipsoid(8, 14, 8, -7, 0, 93), ellipsoid(8, 14, 8, 7, 0, 93),
                ellipsoid(15, 16.5, 9, 0, 0, 108))
    body = body ^ box(-30, 30, 0, 30, 60, 140)
    parts = [body]
    for sx in (-1, 1):
        x = sx * X_LEG
        parts.append(tongue_end(LEG_D, Z_HIP, +1, HIP_NECK + 6).translate((x, 0, 0)))
    f = FIN_T / 2
    tab = hull(box(-f, f, 0, 12.5, 118, 127.5), cylX(3.5, -f, f, 9.0, 127.5), cylX(3.5, -f, f, 3.5, 127.5))
    parts.append(tab)
    for sx in (-1, 1):
        sh = hull(box(13.0, 14.5, 0, FIN_T, 115.4, 122.6), cylY(3.6, 0, FIN_T, 18.6, 119))
        parts.append(sh if sx > 0 else sh.mirror((1, 0, 0)))
    m = union(parts)
    for sx in (-1, 1):
        x = sx * X_LEG
        m = m - pin_hole(LEG_D, Z_HIP).translate((x, 0, 0))
        m = m - wire_hole('y', sx * 18.6, FIN_T / 2, 119, FIN_T)            # occhiello spalla
    m = m - wire_hole('x', 0, 8.5, 127.5, FIN_T, up='y')               # occhiello collo
    # filo schiena (4): canale verticale + finestra per il nodo aperta sul dorso
    m = m - hull(cylZ(STR_R, 106, 135, 3.6, 2.5, seg=16), cylZ(0.01, 106, 135, 3.6, 2.5 + STR_R * 1.414, seg=8))
    m = m - box(3.6 - 2.2, 3.6 + 2.2, -1, 4.6, 103.5, 108.2)
    return m

# ---------------------------------------------------------------- testa e nasi
NOSE_P = HY + math.sqrt(HEAD_R ** 2 - 5.4 ** 2) - 0.1   # piano di battuta naso
LUG_A0, LUG_A1 = 6.2, 8.2    # posizione alette lungo il codolo (dalla battuta)
GROOVE_A0, GROOVE_A1 = 6.0, 8.4
SOCK_DEPTH = 9.6

def head():
    zc = Z_HEAD
    s = sphere(HEAD_R, 0, HY, zc, seg=72)
    rt = HEAD_R / math.sqrt(2)
    cone = cylZ(2.0, zc - rt - (rt - 2.0), zc - rt + 0.01, 0, HY, r2=rt, seg=72)
    f = FIN_T / 2
    stub = hull(box(-f, f, HY - 6, HY + 6, 134, 136.5), cylX(3.5, -f, f, HY - 2.5, 137.5), cylX(3.5, -f, f, HY + 2.5, 137.5)) + box(-f, f, HY - 2.5, HY + 2.5, 136, 141.5)
    band = cylZ(12.7, 159.6, 160.5, 0, HY, r2=13.6, seg=72) + cylZ(13.6, 160.5, 163, 0, HY, seg=72)
    hat = cylZ(13.0, 163, 181, 0, HY, r2=1.2, seg=72)
    ears = []
    for sx in (-1, 1):
        e = hull(cylX(4.5, 10, 10.6, 6.0, 156.5), cylX(2.2, 15, 15.6, 6.0, 158.6))
        ears.append(e if sx > 0 else e.mirror((1, 0, 0)))
    m = union([s, cone, stub, band, hat] + ears)
    # collo S2 (foro a goccia verso +Z, la testa si stampa in piedi)
    m = m - wire_hole('x', 0, HY, 137.5, FIN_T, up='z')        # occhiello collo
    # fili testa 1-2: foro passante orecchio-orecchio + sedi nodo
    m = m - tearX(STR_R, -20, 20, 6.0, 158.0, up='z')
    for sx in (-1, 1):
        m = m - cylX(1.8, sx * 14.8 if sx > 0 else -20, 20 if sx > 0 else -14.8, 6.0, 158.0, seg=24)
    m = m - nose_socket()
    return m

def nose_socket():
    P, x0, z0 = NOSE_P, 0.0, Z_NOSE
    c = cylY(5.4, P, P + 10, x0, z0)                                  # spiana davanti
    cs = cylY(3.4, P - 2.0, P + 0.01, x0, z0, r2=5.4)                  # svasatura 45°
    hole = cylY(3.2, P - SOCK_DEPTH, P + 0.1, x0, z0)
    slots = box(-1.3, 1.3, P - GROOVE_A1, P + 0.1, z0 - 4.4, z0 + 4.4)   # imbocchi alto/basso
    ring = cylY(4.4, P - GROOVE_A1, P - GROOVE_A0, x0, z0) - cylY(3.0, P - 10, P, x0, z0)
    # scanalatura a quarto di giro: quadranti I e III (vista frontale) + margine
    q1 = box(-1.3, 10, P - 10, P + 1, z0 - 1.3, z0 + 10)
    q3 = box(-10, 1.3, P - 10, P + 1, z0 - 10, z0 + 1.3)
    ring = ring ^ (q1 + q3)
    # tetto a goccia sopra il foro (stampa in piedi)
    roof = tearY(3.2, P - SOCK_DEPTH, P, x0, z0)
    return union([c, cs, hole, slots, ring, roof])

def nose(L, branch=False):
    """Naso in coordinate di stampa: codolo in basso (z<0), battuta a z=0, punta in alto."""
    zb = -(SOCK_DEPTH - 0.6)
    plug = cylZ(2.5, zb, zb + 0.5, r2=3.0, seg=40) + cylZ(3.0, zb + 0.49, 0.01, seg=40)
    collar = cylZ(3.0, -2.0, 0.01, r2=5.0, seg=48)
    cone = cylZ(5.0, 0, L, r2=1.4, seg=48) + sphere(1.4, 0, 0, L, seg=24)
    lugs = []
    for sy in (-1, 1):
        # aletta con smusso 45° verso la punta del codolo (lato piatto di stampa)
        lug = hull(box(-1.0, 1.0, sy * 2.6 - 0.6, sy * 2.6 + 0.6, -LUG_A1, -LUG_A0),
                   box(-1.0, 1.0, sy * 4.2 - 0.01, sy * 4.2 + 0.01, -LUG_A1 + 0.4, -LUG_A0))
        lugs.append(lug)
    m = union([plug, collar, cone] + lugs)
    if branch:
        zb = L * 0.55
        rb = 5.0 + (1.4 - 5.0) * zb / L
        br = cylZ(1.3, 0, 11, seg=24).rotate((0, 45, 0)).translate((rb - 1.0, 0, zb))
        tip = (rb - 1.0 + 11 * math.sin(math.radians(45)), 0, zb + 11 * math.cos(math.radians(45)))
        leaf = ellipsoid(2.6, 1.3, 4.5, seg=32).rotate((0, 30, 0)).translate((tip[0] + 1.5, 0, tip[2] + 2.5))
        m = m + (br + leaf + sphere(1.3, *tip, seg=20)).mirror((1, 0, 0))   # ramo verso l'alto a naso montato
    return m

def nose_assembled(L, branch=False, turned=True):
    """Naso montato sulla testa (per anteprima): alette ruotate di 90° (bloccato)."""
    n = nose(L, branch)
    if turned:
        n = n.rotate((0, 0, 90))
    # z (asse naso) -> +y ; ruota attorno X di -90
    n = n.rotate((-90, 0, 0))
    return n.translate((0, NOSE_P, Z_NOSE))

# ---------------------------------------------------------------- perno a scatto
PIN_HEAD_T = 1.6
PIN_SHANK = FORK_W + 0.2
PIN_FLAT = 1.5          # piano a "D" a 1,5 mm dall'asse

def snap_pin():
    """Perno in coordinate di stampa: asse X, piano D appoggiato a z=0."""
    head = cylX(3.2, 0, PIN_HEAD_T, seg=40)
    sh = cylX(2.0, PIN_HEAD_T - 0.01, PIN_HEAD_T + PIN_SHANK + 0.01, seg=40)
    x1 = PIN_HEAD_T + PIN_SHANK
    barb = cylX(2.4, x1, x1 + 1.0, seg=40) + cylX(2.4, x1 + 1.0, x1 + 2.6, r2=1.6, seg=40)
    m = head + sh + barb
    m = m - box(x1 - 6.0, x1 + 5, -0.6, 0.6, -5, 5)        # fessura elastica
    m = m - box(-1, 30, -5, 5, -5, -PIN_FLAT)               # piano D
    return m.translate((0, 0, PIN_FLAT))

PIN_LEN = PIN_HEAD_T + PIN_SHANK + 2.6
