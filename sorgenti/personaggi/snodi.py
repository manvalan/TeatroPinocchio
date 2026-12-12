"""Snodi comuni a tutti i personaggi, gioco 0,3 mm per lato (scelta di Michele).
S1: forcella 3 + 4,6 + 3 = 10,6 mm, linguetta 4,0, foro 4,3, perno a scatto D Ø4 (invariato).
S2: fori Ø2,6 per graffette di fil di ferro (o anellini di cordino)."""
import math
from lib import *

PIN_D = 4.0
HOLE_D = 4.3            # gioco 0,3 (leva "2 tacche" del provino)
TONGUE = 4.0            # gola 4,6 -> 0,3 per lato
FORK_GAP = 4.6
FORK_W = 10.6
EYE_R = 1.3             # S2 Ø2,6
STR_R = 0.85            # foro filo Ø1,7
KNOT_R = 2.1            # sede nodo Ø4,2
LIP_W = 2.4
LIP_GAP = 0.3
LEG_D, ARM_D = 12.0, 11.0

def tongue_end(D, ze, s, neck, cut_front=False, cut_back=False, half=None):
    R = D / 2
    y0 = LIP_W + LIP_GAP if cut_back else 0
    y1 = D - (LIP_W + LIP_GAP) if cut_front else D
    t = TONGUE / 2
    n = box(-t, t, y0, y1, min(ze, ze + s * (neck + 0.6)), max(ze, ze + s * (neck + 0.6)))
    return n + cylX(R, -t, t, R, ze)

def fork_end(D, ze, s, body_end, lip=None, lip_top=None, floor=0.6):
    R = D / 2
    h = FORK_W / 2
    zf = ze + s * (R + floor)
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

def str_hole_y(x, z, D, knot=True, front=False):
    h = cylY(STR_R, -1, D + 1, x, z, seg=16)
    if knot:
        h = h + (cylY(KNOT_R, D - 1.5, D + 1, x, z, seg=24) if front else cylY(KNOT_R, -1, 1.5, x, z, seg=24))
    return h

def eye_y(x, z, y0=-1, y1=40, upright=False):
    """Foro S2 lungo Y. upright=True: pezzo stampato in piedi -> goccia verso +Z."""
    return tearY(EYE_R, y0, y1, x, z) if upright else cylY(EYE_R, y0, y1, x, z, seg=24)

# ---- perno a scatto (identico a Pinocchio)
PIN_HEAD_T = 1.6
PIN_SHANK = FORK_W + 0.2
PIN_FLAT = 1.5
def snap_pin():
    head = cylX(3.2, 0, PIN_HEAD_T, seg=40)
    sh = cylX(2.0, PIN_HEAD_T - 0.01, PIN_HEAD_T + PIN_SHANK + 0.01, seg=40)
    x1 = PIN_HEAD_T + PIN_SHANK
    barb = cylX(2.4, x1, x1 + 1.0, seg=40) + cylX(2.4, x1 + 1.0, x1 + 2.6, r2=1.6, seg=40)
    m = head + sh + barb
    m = m - box(x1 - 6.0, x1 + 5, -0.6, 0.6, -5, 5)
    m = m - box(-1, 30, -5, 5, -5, -PIN_FLAT)
    return m.translate((0, 0, PIN_FLAT))

def pin_at(x_head_side, y, z, direction=+1):
    p = snap_pin().translate((0, 0, -PIN_FLAT))
    if direction < 0: p = p.mirror((1, 0, 0))
    return p.translate((x_head_side, y, z))

# ---- baionetta a quarto di giro (come il naso di Pinocchio), per musi separati
SOCK_DEPTH = 9.6
LUG_A0, LUG_A1 = 6.2, 8.2
GROOVE_A0, GROOVE_A1 = 6.0, 8.4

def bayonet_socket(P, x0, z0):
    """Sede lungo +Y con battuta al piano y=P, centro (x0,z0). Testa stampata in piedi."""
    c = cylY(5.4, P, P + 14, x0, z0)
    cs = cylY(3.4, P - 2.0, P + 0.01, x0, z0, r2=5.4)
    hole = cylY(3.2, P - SOCK_DEPTH, P + 0.1, x0, z0)
    slots = box(x0 - 1.3, x0 + 1.3, P - GROOVE_A1, P + 0.1, z0 - 4.4, z0 + 4.4)
    ring = cylY(4.4, P - GROOVE_A1, P - GROOVE_A0, x0, z0) - cylY(3.0, P - 10, P, x0, z0)
    q1 = box(x0 - 1.3, x0 + 10, P - 10, P + 1, z0 - 1.3, z0 + 10)
    q3 = box(x0 - 10, x0 + 1.3, P - 10, P + 1, z0 - 10, z0 + 1.3)
    ring = ring ^ (q1 + q3)
    roof = tearY(3.2, P - SOCK_DEPTH, P, x0, z0)
    return union([c, cs, hole, slots, ring, roof])

def bayonet_plug():
    """Codolo in coordinate di stampa (asse Z, battuta a z=0, codolo sotto)."""
    zb = -(SOCK_DEPTH - 0.6)
    plug = cylZ(2.5, zb, zb + 0.5, r2=3.0, seg=40) + cylZ(3.0, zb + 0.49, 0.01, seg=40)
    collar = cylZ(3.0, -2.0, 0.01, r2=5.0, seg=48)
    lugs = []
    for sy in (-1, 1):
        lugs.append(hull(box(-1.0, 1.0, sy * 2.6 - 0.6, sy * 2.6 + 0.6, -LUG_A1, -LUG_A0),
                         box(-1.0, 1.0, sy * 4.2 - 0.01, sy * 4.2 + 0.01, -LUG_A1 + 0.4, -LUG_A0)))
    return union([plug, collar] + lugs)

# ---- graffette di filo Ø1 chiuse a stagno (collo e spalle), come Pinocchio (parts.py)
WIRE_D = 1.0
WIRE_HOLE_R = 0.9
FIN_T = 4.0
RING_ID_SHOULDER = 10.0
RING_ID_NECK = 12.0
SH_RING_SPAN = 8.2      # distanza fra i fori busto-braccio alla spalla (come Pinocchio)

def wire_hole(axis, x, y, z, L, up=None):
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
    return hull(a, p) + hull(b, p)
