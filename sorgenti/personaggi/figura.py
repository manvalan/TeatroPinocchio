"""Figura generica 'alla Pinocchio' parametrica: busto, gambe S1, braccia S1 al gomito,
spalle e collo a graffetta di filo, polsi a cordino. Coordinate 'in piedi' (X destra, Y avanti, Z su)."""
import math
from lib import *
from snodi import *

class Part:
    """Pezzo: geometria + zone colore (slot AMS) + orientamento di stampa."""
    def __init__(self, name, geom, base, regions=(), orient='back', qty=1, note=''):
        self.name, self.geom, self.base, self.regions = name, geom, base, list(regions)
        self.orient, self.qty, self.note = orient, qty, note

def sup45(f, dx=0.0, dy=-1.0, d=3.0):
    """Aggiunge sotto una sporgenza un raccordo a 45° verso l'interno (stampa senza supporti)."""
    return hull(f, f.translate((dx * d, dy * d, -d)))

class Fig:
    def __init__(s, name, k, wx=1.0, wy=1.0, lf=1.0, R=14.0, HY=8.5, belly=1.0,
                 hand_len=11.0, hand_nut=False, legs=True, arm_extra=0.0, xleg=None):
        s.name, s.k, s.wx, s.wy, s.lf, s.R, s.HY, s.belly = name, k, wx, wy, lf, R, HY, belly
        s.hand_len, s.hand_nut, s.legs = hand_len, hand_nut, legs
        s.Z_NECK = 128 * k
        s.z_sh, s.z_belly, s.z_hipell = 119 * k, 108 * k, 93 * k
        s.torso_bot = s.z_hipell - 8 * k
        s.Z_HIP = s.torso_bot - 7
        s.Z_KNEE = s.Z_HIP * 40 / 78
        s.sh_half = 17 * wx                         # mezza larghezza spalle
        s.X_TF = s.sh_half + 1.6                    # foro occhiello spalla sul busto
        s.X_ARM = s.X_TF + SH_RING_SPAN - 1.8 + arm_extra
        s.X_AH = s.X_ARM + 1.8                      # foro occhiello braccio (globale)
        s.Z_SHR = s.z_sh                            # quota anellino spalla
        s.Z_ELB = s.Z_SHR - 27 * k
        s.Z_WRIST = s.Z_ELB - 26 * k
        s.Z_HAND_EYE = s.Z_WRIST - 9
        s.X_LEG = xleg if xleg else max(9.5, 9.5 * wx)
        s.ZC = s.Z_NECK + 9.5 + 1.414 * R           # centro testa
        s.Z_HEAD_STR = s.ZC + 3                     # fili testa 1-2
        s.Y_HEAD_STR = s.HY - 2.5
        s.lip_front_knee = True

    # ------------------------------------------------ gambe
    def thigh(s):
        D = LEG_D; R = D / 2; w = 6 * s.lf
        body = rbox_y(-w, w, s.Z_KNEE + 10, s.Z_HIP - (R + 0.6 + 1.5) + 0.4, 0, D, r=2.5)
        f = fork_end(D, s.Z_HIP, -1, s.Z_HIP - (R + 0.6 + 1.5))
        t = tongue_end(D, s.Z_KNEE, +1, 10, cut_front=True)
        m = body + f + t
        m = m - pin_hole(D, s.Z_HIP) - pin_hole(D, s.Z_KNEE)
        m = m - str_hole_y(0, s.Z_KNEE + 16, D)
        return m

    def shin(s, foot_len=24.0):
        D = LEG_D; R = D / 2
        zb = s.Z_KNEE - (R + 2.5 + 1.5)
        f = fork_end(D, s.Z_KNEE, -1, zb, lip='front', lip_top=10 - 1.0, floor=2.5)
        w = 5.5 * s.lf
        body = rbox_y(-w, w, 6, zb + 0.4, 0, D, r=2.5)
        fw = 6.8 * max(1.0, s.lf)
        foot = rbox_y(-fw, fw, 0, 10, 0, foot_len, r=3, ch=1.5)
        m = f + body + foot
        m = m - pin_hole(D, s.Z_KNEE)
        hexp = M.cylinder(3.7, 7.3 / math.sqrt(3), 7.3 / math.sqrt(3), 6).translate((0, 13.5, -0.1))
        return m - hexp

    # ------------------------------------------------ braccia (pezzo destro, x locale 0 = asse braccio)
    def upper_arm(s):
        D = ARM_D; w = 5.3 * s.lf
        zh = s.Z_SHR
        body = rbox_y(-w, w, s.Z_ELB + 9, zh - 5, 0, D, r=4)
        t = tongue_end(D, s.Z_ELB, +1, 9, cut_back=True)
        fin = hull(box(-1.8, w, 0, FIN_T, zh - 10, zh - 3.5), cylY(3.6, 0, FIN_T, 1.8, zh), cylY(3.6, 0, FIN_T, 1.7, zh))
        m = body + t + fin
        return m - pin_hole(D, s.Z_ELB) - wire_hole('y', 1.8, FIN_T / 2, zh, FIN_T)

    def forearm(s):
        D = ARM_D; R = D / 2; w = 5 * s.lf
        zb = s.Z_ELB - (R + 2.5 + 1.5)
        f = fork_end(D, s.Z_ELB, -1, zb, lip='back', lip_top=9 - 1.0, floor=2.5)
        body = rbox_y(-w, w, s.Z_WRIST + 2.5, zb + 0.4, 0, D, r=4)
        fin = hull(box(-3.6, 3.6, 0, FIN_T, s.Z_WRIST + 1, s.Z_WRIST + 4.0), cylY(3.6, 0, FIN_T, 0, s.Z_WRIST))
        m = f + body + fin
        return m - pin_hole(D, s.Z_ELB) - wire_hole('y', 0, FIN_T / 2, s.Z_WRIST, FIN_T)

    def hand(s, side=+1):
        """Mano: occhiello sul dorso (anellino di filo verticale col polso), filo mani sotto."""
        D = 9.0; w = 5 * s.lf
        e = s.Z_HAND_EYE
        top = e - 3.0; bot = top - s.hand_len
        m = rbox_y(-w, w, bot, top, 0, D, r=4.5)
        fin = hull(box(-3.6, 3.6, 0, FIN_T, e - 4.0, e - 1), cylY(3.6, 0, FIN_T, 0, e))
        th = rbox_y(-w - 2.5, -w + 2, bot + 4, bot + 10, 0, 7, r=2.2, ch=1.0)
        if side < 0: th = th.mirror((1, 0, 0))
        m = m + fin + th
        m = m - wire_hole('y', 0, FIN_T / 2, e, FIN_T)
        m = m - str_hole_y(0, bot + 5.5, D)
        if s.hand_nut:      # zavorra: dado M4 a pressione dal dorso
            zc = bot + 12.2
            hexp = M.cylinder(3.7, 7.3 / math.sqrt(3), 7.3 / math.sqrt(3), 6).rotate((0, 0, 30)).rotate((-90, 0, 0)).translate((0, 3.6, zc))
            m = m - hexp
        return m

    # ------------------------------------------------ busto
    def torso_shell(s):
        k, wx, wy = s.k, s.wx, s.wy
        return hull(ellipsoid(7 * wx, 15 * wy, 7 * k, -10 * wx, 0, s.z_sh), ellipsoid(7 * wx, 15 * wy, 7 * k, 10 * wx, 0, s.z_sh),
                    ellipsoid(8 * wx, 14 * wy, 8 * k, -7 * wx, 0, s.z_hipell), ellipsoid(8 * wx, 14 * wy, 8 * k, 7 * wx, 0, s.z_hipell),
                    ellipsoid(15 * wx, 16.5 * wy * s.belly, 9 * k, 0, 0, s.z_belly)) ^ box(-60, 60, 0, 60, 0, 300)

    def torso(s, upright=False, extra=()):
        parts = [s.torso_shell()] + list(extra)
        if s.legs:
            for sx in (-1, 1):
                parts.append(tongue_end(LEG_D, s.Z_HIP, +1, s.torso_bot - s.Z_HIP + 6).translate((sx * s.X_LEG, 0, 0)))
        f = FIN_T / 2; zn = s.Z_NECK - 0.5
        parts.append(hull(box(-f, f, 0, s.HY + 4, zn - 9.5, zn), cylX(3.5, -f, f, s.HY + 0.5, zn), cylX(3.5, -f, f, 3.5, zn)))
        for sx in (-1, 1):
            sh = hull(box(s.sh_half - 4, s.sh_half - 2.5, 0, FIN_T, s.Z_SHR - 3.6, s.Z_SHR + 3.6), cylY(3.6, 0, FIN_T, s.X_TF, s.Z_SHR))
            parts.append(sh if sx > 0 else sh.mirror((1, 0, 0)))
        m = union(parts)
        if s.legs:
            for sx in (-1, 1):
                m = m - pin_hole(LEG_D, s.Z_HIP).translate((sx * s.X_LEG, 0, 0))
        for sx in (-1, 1):
            m = m - wire_hole('y', sx * s.X_TF, FIN_T / 2, s.Z_SHR, FIN_T, up=('z' if upright else None))
        m = m - wire_hole('x', 0, s.HY, zn, FIN_T, up=('z' if upright else 'y'))
        # filo schiena (4): canale verticale + finestra per il nodo sul dorso
        zw = s.z_belly - 4.5 * s.k
        xs = 3.6
        if upright:
            ch = cylZ(STR_R, zw + 2, s.Z_NECK + 7, xs, 2.5, seg=16)
        else:
            ch = hull(cylZ(STR_R, zw + 2, s.Z_NECK + 7, xs, 2.5, seg=16), cylZ(0.01, zw + 2, s.Z_NECK + 7, xs, 2.5 + STR_R * 1.414, seg=8))
        m = m - ch - box(xs - 2.2, xs + 2.2, -1, 4.6, zw, zw + 4.7)
        return m

    # ------------------------------------------------ testa: base comune (sfera, cono, occhiello collo)
    def head_base(s):
        R, zc, HY = s.R, s.ZC, s.HY
        sph = sphere(R, 0, HY, zc, seg=72)
        rt = R / math.sqrt(2)
        cone = cylZ(2.0, zc - rt - (rt - 2.0), zc - rt + 0.01, 0, HY, r2=rt, seg=72)
        f = FIN_T / 2; zn = s.Z_NECK
        stub = hull(box(-f, f, HY - 6, HY + 6, zn + 6, zn + 8.5), cylX(3.5, -f, f, HY - 2.5, zn + 9.5), cylX(3.5, -f, f, HY + 2.5, zn + 9.5)) \
            + box(-f, f, HY - 2.5, HY + 2.5, zn + 8, zc - rt - (rt - 2.0) + 1.0)
        return sph + cone + stub

    def head_holes(s, m, half=None):
        """Occhiello collo + foro passante dei fili 1-2 con sedi nodo (dopo i capelli)."""
        zn = s.Z_NECK
        m = m - wire_hole('x', 0, s.HY, zn + 9.5, FIN_T, up='z')
        y, z = s.Y_HEAD_STR, s.Z_HEAD_STR
        xs = math.sqrt(max(s.R ** 2 - (z - s.ZC) ** 2 - (y - s.HY) ** 2, 1)) - 1.2
        L = s.R + 15
        m = m - tearX(STR_R, -L, L, y, z, up='z')
        for sx in (-1, 1):
            m = m - (cylX(1.8, xs, L, y, z, seg=24) if sx > 0 else cylX(1.8, -L, -xs, y, z, seg=24))
        return m

    def face_y(s, x, z, r=None):
        """y della superficie frontale della sfera testa nel punto (x,z)."""
        R = s.R if r is None else r
        return s.HY + math.sqrt(max(R ** 2 - x ** 2 - (z - s.ZC) ** 2, 0))

    # ------------------------------------------------ assieme
    def limbs(s, costume):
        """Ritorna i Part di gambe e braccia secondo il costume (dict di slot/bande)."""
        P = []
        if s.legs:
            P.append(Part('coscia', s.thigh(), costume['coscia'], costume.get('coscia_zone', []), qty=2))
            P.append(Part('gamba_con_piede', s.shin(), costume['gamba'], costume.get('gamba_zone', []), qty=2))
        P.append(Part('braccio', s.upper_arm(), costume['braccio'], costume.get('braccio_zone', []), qty=2))
        P.append(Part('avambraccio', s.forearm(), costume['avambraccio'], costume.get('avambraccio_zone', []), qty=2))
        P.append(Part('mano_destra', s.hand(+1), costume['mano'], []))
        P.append(Part('mano_sinistra', s.hand(-1), costume['mano'], []))
        return P

    def assembled(s, parts, with_pins=True):
        """Pezzi in posizione (per anteprime e controlli). parts: dict nome->Part."""
        A = {}
        for nm, p in parts.items():
            g = p.geom
            if nm in ('coscia', 'gamba_con_piede'):
                A[nm + '_dx'] = (g.translate((s.X_LEG, 0, 0)), p)
                A[nm + '_sx'] = (g.translate((s.X_LEG, 0, 0)).mirror((1, 0, 0)), p)
            elif nm in ('braccio', 'avambraccio'):
                A[nm + '_dx'] = (g.translate((s.X_ARM, 0, 0)), p)
                A[nm + '_sx'] = (g.translate((s.X_ARM, 0, 0)).mirror((1, 0, 0)), p)
            elif nm == 'mano_destra':
                A[nm] = (g.translate((s.X_ARM, 0, 0)), p)
            elif nm == 'mano_sinistra':
                A[nm] = (g.translate((-s.X_ARM, 0, 0)), p)
            elif p.orient == 'asm':
                continue
            else:
                pl = getattr(p, 'placed', g)
                if pl is not None: A[nm] = (pl, p)
        if with_pins:
            pins = []
            for sx in (-1, 1):
                if s.legs:
                    for z in (s.Z_HIP, s.Z_KNEE):
                        pins.append(pin_at(sx * (s.X_LEG + FORK_W / 2 + PIN_HEAD_T), 6, z, -sx))
                pins.append(pin_at(sx * (s.X_ARM - FORK_W / 2 - PIN_HEAD_T), 5.5, s.Z_ELB, sx))
            A['perni'] = (union(pins), None)
        return A
