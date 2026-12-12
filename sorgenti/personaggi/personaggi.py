"""I sei personaggi: Geppetto, Gatto, Volpe, Fata Turchina, Mangiafuoco, Grillo Parlante.
Ogni funzione ritorna dict(fig, parts=[Part], slots=[(nome colore, hex)], fili=n)."""
import math
from lib import *
from snodi import *
from figura import Fig, Part, sup45

# ---- 8 filamenti Bambu Lab PLA Basic scelti da Michele (12/12/2026)
PALETTE = {'Beige': ('10201', '#F7E6DE', 'pelle'), 'Brown': ('10800', '#9D432C', 'marrone'), 'Red': ('10200', '#C12E1F', 'rosso'),
           'Jade White': ('10100', '#FFFFFF', 'bianco'), 'Black': ('10101', '#000000', 'nero'), 'Orange': ('10300', '#FF6A13', 'arancio'),
           'Bright Green': ('10503', '#BECF00', 'verde'), 'Blue': ('10601', '#0A2989', 'blu')}

def pal(*names):
    return [(n, PALETTE[n][1]) for n in names]

def dedupe(d):
    """Unisce gli slot con lo stesso filamento e rinumera 1..n."""
    names = [n for n, _ in d['slots']]
    uniq = []
    for n in names:
        if n not in uniq: uniq.append(n)
    mp = {i + 1: uniq.index(n) + 1 for i, n in enumerate(names)}
    items = d['parts'] + ([d['stecca']] if 'stecca' in d else [])
    for p in d['parts']:
        p.base = mp[p.base]; p.regions = [(mp[s], R) for s, R in p.regions]
    d['slots'] = [(n, PALETTE[n][1]) for n in uniq]
    return d

def band(z0, z1, x0=-200, x1=200, y0=-200, y1=200):
    return box(x0, x1, y0, y1, z0, z1)

def tail_peg_hole(F, z):
    """Foro cieco sul dorso del busto per lo spinotto della coda (Ø3,4, prof. 7)."""
    return cylZ(1.7, -0.1, 7, seg=24).rotate((-90, 0, 0)).translate((0, 0, z)) if False else cylY(1.7, -1, 7, 0, z, seg=24)

def peg():
    """Spinotto coda Ø3 x 12, stampato in piedi."""
    return cylZ(1.5, 0, 12, seg=24) + cylZ(1.5, 12, 12.6, r2=1.0, seg=24)

def std_torso_parts(F, costume, upright=False, extra=(), holes=()):
    t = F.torso(upright=upright, extra=extra)
    for h in holes: t = t - h
    return Part('busto', t, costume['busto'], costume.get('busto_zone', []), orient='up' if upright else 'back')

# =========================================================== GEPPETTO 19,5 cm
def geppetto():
    PELLE, MARRONE, GIALLO, GRIGIO, NERO = 1, 2, 3, 4, 5
    F = Fig('geppetto', k=1.157, wx=1.15, wy=1.1, lf=1.05, R=15)
    zc, R, HY = F.ZC, F.R, F.HY
    h = F.head_base()
    wig = sphere(R + 1.3, 0, HY, zc, seg=72) ^ (band(zc + 2, 400) + band(zc - 9, 400, y1=HY - 3))
    curls = []
    for sx in (-1, 1):
        c = ellipsoid(3.2, 4.5, 5, sx * (R - 1.0), HY - 2.5, zc - 3.5)
        curls.append(sup45(c, dx=-sx, dy=0, d=3))
    curls = union(curls)
    nose = sup45(ellipsoid(3.2, 4.0, 3.4, 0, F.face_y(0, zc - 1) + 1.2, zc - 1))
    mous = union([sup45(ellipsoid(5.5, 2.2, 2.0).rotate((0, -sx * 18, 0)).translate((sx * 4.6, F.face_y(4.6, zc - 5.8) - 0.4, zc - 5.8)), d=2) for sx in (-1, 1)])
    eyes = union([sphere(1.7, sx * 5.0, F.face_y(5.0, zc + 2.8) - 0.4, zc + 2.8, seg=24) for sx in (-1, 1)])
    head = union([h, wig, curls, nose, mous, eyes])
    head = F.head_holes(head)
    costume = dict(busto=MARRONE, busto_zone=[(GRIGIO, band(F.z_sh + 4 * F.k, 400))],
                   coscia=MARRONE, gamba=MARRONE, gamba_zone=[(NERO, band(-1, 10.5))],
                   braccio=MARRONE, avambraccio=MARRONE, mano=PELLE)
    parts = [Part('testa', head, PELLE, [(NERO, eyes), (GRIGIO, mous), (GIALLO, wig + curls)], orient='up'),
             std_torso_parts(F, costume)] + F.limbs(costume)
    slots = pal('Beige', 'Brown', 'Jade White', 'Jade White', 'Black')
    return dict(fig=F, parts=parts, slots=slots, fili=6, nome='Geppetto', H=195)

# =========================================================== GATTO 16,5 cm
def gatto():
    CHIARO, SCURO, NERO, BIANCO = 1, 2, 3, 4
    F = Fig('gatto', k=0.896, wx=0.95, wy=0.95, R=14)
    zc, R, HY = F.ZC, F.R, F.HY
    h = F.head_base()
    ears = []
    for sx in (-1, 1):
        e = cylZ(5.2, 0, 9, r2=0.9, seg=32).scale((1, 0.6, 1)).rotate((0, sx * 22, 0))
        ears.append(e.translate((sx * 7.2, HY - 1, zc + math.sqrt(R ** 2 - 7.2 ** 2 - 1) - 2.5)))
    ears = union(ears)
    muz = union([sup45(ellipsoid(4.2, 3.0, 3.4, sx * 2.8, F.face_y(2.8, zc - 4.8) - 1.2, zc - 4.8), d=2.5) for sx in (-1, 1)])
    nose = sup45(ellipsoid(2.2, 1.6, 1.6, 0, F.face_y(0, zc - 1.8) + 0.6, zc - 1.8), d=2)
    gl = []
    for sx in (-1, 1):
        x, z = sx * 5.0, zc + 2.6
        yf = F.face_y(x, z)
        gl.append(sup45(cylY(4.0, yf - 3.5, yf + 1.3, x, z, seg=40), d=2))
    gl.append(box(-2, 2, F.face_y(0, zc + 3.2) - 1.5, F.face_y(0, zc + 3.2) + 1.0, zc + 2.4, zc + 3.6))
    gl = union(gl)
    head = F.head_holes(union([h, ears, muz, nose, gl]))
    # coda a catenella: 1° tratto fisso con spinotto, 2 anelli appesi con anellini di filo
    zt = F.torso_bot + 6.5
    costume = dict(busto=SCURO, coscia=SCURO, gamba=CHIARO, braccio=SCURO, avambraccio=SCURO, mano=BIANCO)
    busto = std_torso_parts(F, costume, holes=[cylY(1.75, -1, 7.5, 0, zt, seg=24)])
    tails = []
    segs = [(zt, zt - 18, 3.4, 3.0), (0, -16, 3.0, 2.6), (0, -13, 2.6, 2.6)]
    placed_z = zt
    for i, (za, zb, ra, rb) in enumerate(segs):
        T = 4.0
        m = hull(cylY(ra, -T, 0, 0, za, seg=32), cylY(rb, -T, 0, 0, zb, seg=32))
        if i == 0:
            m = m - cylY(1.75, -T + 1.0, 1, 0, za, seg=24)          # foro spinotto (cieco dal davanti)
        else:
            m = m - wire_hole('y', 0, -T / 2, za, T)
        if i < 2:
            m = m - wire_hole('y', 0, -T / 2, zb, T)
        p = Part('coda_%d' % (i + 1), m, CHIARO if i < 2 else BIANCO, [], orient='back')
        # posizione per anteprima: appesi uno sotto l'altro
        if i == 0:
            p.placed = m; zlast = zb
        else:
            p.placed = m.translate((0, 0, zlast - 8.0)); zlast = zlast - 8.0 + zb
        tails.append(p)
    pg = Part('spinotto_coda', peg(), CHIARO, [], orient='up')
    pg.placed = None
    parts = [Part('testa', head, CHIARO, [(NERO, gl), (CHIARO, nose), (BIANCO, muz)], orient='up'), busto] + F.limbs(costume) + tails + [pg]
    slots = pal('Black', 'Black', 'Blue', 'Jade White')
    return dict(fig=F, parts=parts, slots=slots, fili=6, nome='Gatto', H=165)

# =========================================================== VOLPE 17,5 cm
def volpe():
    ARANCIO, MARRONE, BIANCO, NERO = 1, 2, 3, 4
    F = Fig('volpe', k=0.953, wx=0.95, wy=0.95, R=13)
    zc, R, HY = F.ZC, F.R, F.HY
    h = F.head_base()
    ears = []; tips = []
    for sx in (-1, 1):
        e = cylZ(4.8, 0, 15, r2=0.8, seg=32).scale((1, 0.55, 1)).rotate((0, sx * 14, 0))
        e = e.translate((sx * 6.0, HY - 1, zc + math.sqrt(R ** 2 - 36 - 1) - 3))
        ears.append(e)
    ears = union(ears)
    tips = ears ^ band(zc + R + 6.5, 400)
    cheeks = union([sup45(ellipsoid(4.0, 2.6, 3.6, sx * 7.5, F.face_y(7.5, zc - 6) - 1.0, zc - 6), dx=0, d=2.5) for sx in (-1, 1)])
    eyes = union([sphere(1.4, sx * 4.6, F.face_y(4.6, zc + 3.5) - 0.6, zc + 3.5, seg=24) for sx in (-1, 1)])
    z0 = zc - 2.0
    P = HY + math.sqrt(R ** 2 - 5.4 ** 2 - 2.0 ** 2) - 0.1
    head = union([h, ears, cheeks, eyes]) - bayonet_socket(P, 0, z0)
    head = F.head_holes(head)
    # muso a baionetta (stampato in piedi, punta in alto)
    L = 15.0
    snout = bayonet_plug() + cylZ(5.0, 0, L, r2=2.3, seg=48) + sphere(2.6, 0, 0, L, seg=32)
    sn = Part('muso', snout, ARANCIO, [(NERO, band(L - 1.2, 400))], orient='up')
    sn.placed = snout.rotate((0, 0, 90)).rotate((-90, 0, 0)).translate((0, P, z0))
    # coda folta: tratto fisso con spinotto + coda appesa con anellino di filo, punta bianca
    zt = F.torso_bot + 6.5
    costume = dict(busto=MARRONE, coscia=MARRONE, gamba=ARANCIO, gamba_zone=[(NERO, band(-1, 10.5))],
                   braccio=MARRONE, avambraccio=MARRONE, mano=ARANCIO)
    busto = std_torso_parts(F, costume, holes=[cylY(1.75, -1, 7.5, 0, zt, seg=24)])
    T = 4.0
    s1 = hull(cylY(3.4, -T, 0, 0, zt, seg=32), cylY(3.0, -T, 0, 0, zt - 12, seg=32))
    s1 = s1 - cylY(1.75, -T + 1.0, 1, 0, zt, seg=24) - wire_hole('y', 0, -T / 2, zt - 12, T)
    t1 = Part('coda_attacco', s1, ARANCIO, [], orient='back'); t1.placed = s1
    bush = hull(ellipsoid(4, 3, 4, 0, 0, -3), ellipsoid(8.5, 5.5, 11, 0, 0, -20), ellipsoid(5, 4, 5, 0, 0, -38)) ^ box(-20, 20, -10, 0, -60, 10)
    bush = (bush + hull(cylY(3.2, -4, 0, 0, 0, seg=32), cylY(3.2, -4, 0, 0, -4, seg=32))) - wire_hole('y', 0, -2, 0, 4)
    t2 = Part('coda_folta', bush, ARANCIO, [(BIANCO, band(-100, -31))], orient='flip')
    t2.placed = bush.translate((0, 0, zt - 12 - 8.0))
    pg = Part('spinotto_coda', peg(), MARRONE, [], orient='up'); pg.placed = None
    parts = [Part('testa', head, ARANCIO, [(NERO, eyes + tips), (BIANCO, cheeks)], orient='up'), sn, busto] + F.limbs(costume) + [t1, t2, pg]
    slots = pal('Orange', 'Brown', 'Jade White', 'Black')
    return dict(fig=F, parts=parts, slots=slots, fili=6, nome='Volpe', H=175)

# =========================================================== FATA TURCHINA 19 cm
def fata():
    PELLE, AZZURRO, BLU, BIANCO, ROSSO = 1, 2, 3, 4, 5
    F = Fig('fata', k=1.114, wx=0.9, wy=0.9, R=13.5, legs=False)
    zc, R, HY = F.ZC, F.R, F.HY
    h = F.head_base()
    hair = sphere(R + 1.3, 0, HY, zc, seg=72) ^ (band(zc + 0.5, 400) + band(zc - 11, 400, y1=HY - 2))
    bun = sup45(sphere(5.0, 0, HY - 5.5, zc + R - 1.0, seg=40), dx=0, dy=1, d=3)
    eyes = union([sphere(1.4, sx * 4.6, F.face_y(4.6, zc + 2.5) - 0.6, zc + 2.5, seg=24) for sx in (-1, 1)])
    mouth = sup45(ellipsoid(2.0, 0.9, 0.9, 0, F.face_y(0, zc - 5.5) - 0.3, zc - 5.5), d=1)
    head = F.head_holes(union([h, hair, bun, eyes, mouth]))
    # gonna a campana (stampata in piedi con il busto, cava, pareti 2 mm, niente supporti)
    yc, sy = 8.0, 0.85
    zt = F.z_hipell + 2
    prof = [(0, 30.0), (30, 18.0), (50, 15.0), (60, 14.5), (zt, 13.5)]
    def ring(r, z0, z1, r2):
        return cylZ(r, z0, z1, r2=r2, seg=72).scale((1, sy, 1)).translate((0, yc, 0))
    outer = union([ring(prof[i][1], prof[i][0], prof[i + 1][0], prof[i + 1][1]) for i in range(len(prof) - 1)])
    inner = union([ring(prof[i][1] - 2, prof[i][0] - (1 if i == 0 else 0), prof[i + 1][0], prof[i + 1][1] - 2) for i in range(2)])
    inner = inner + ring(13.0, 50 - 0.01, 50 + 13.0 / sy, 0.5)
    skirt = outer - inner
    hem_hole = tearY(STR_R + 0.1, yc - sy * 34, yc - sy * 20, 0, 10)
    costume = dict(busto=AZZURRO, busto_zone=[(BIANCO, band(F.z_sh + 4.5 * F.k, 400)), (BIANCO, band(-1, 4))],
                   braccio=AZZURRO, avambraccio=PELLE, mano=PELLE)
    busto = std_torso_parts(F, costume, upright=True, extra=[skirt], holes=[hem_hole])
    busto.name = 'busto_con_gonna'
    parts = [Part('testa', head, PELLE, [(AZZURRO, eyes), (ROSSO, mouth), (BLU, hair + bun)], orient='up'), busto] + F.limbs(costume)
    slots = pal('Beige', 'Blue', 'Blue', 'Jade White', 'Red')
    return dict(fig=F, parts=parts, slots=slots, fili=5, nome='Fata Turchina', H=190)

# =========================================================== MANGIAFUOCO 20 cm
def mangiafuoco():
    PELLE, ROSSO, NERO, MARRONE = 1, 2, 3, 4
    F = Fig('mangiafuoco', k=1.175, wx=1.35, wy=1.3, belly=1.15, lf=1.2, R=16, HY=12, hand_len=17, hand_nut=True)
    zc, R, HY = F.ZC, F.R, F.HY
    h = F.head_base()
    hair = sphere(R + 1.4, 0, HY, zc, seg=72) ^ (band(zc + 4.5, 400) + band(zc - 10, 400, y1=HY - 4))
    brows = union([sup45(ellipsoid(4.6, 1.8, 1.7).rotate((0, sx * 12, 0)).translate((sx * 5.6, F.face_y(5.6, zc + 5.2) - 0.2, zc + 5.2)), d=2) for sx in (-1, 1)])
    eyes = union([sphere(1.6, sx * 5.4, F.face_y(5.4, zc + 2.2) - 0.7, zc + 2.2, seg=24) for sx in (-1, 1)])
    nose = sup45(ellipsoid(4.0, 4.4, 4.0, 0, F.face_y(0, zc - 1) + 1.6, zc - 1))
    mous = union([sup45(ellipsoid(6.5, 2.6, 2.4).rotate((0, -sx * 22, 0)).translate((sx * 5.4, F.face_y(5.4, zc - 6.2) - 0.4, zc - 6.2)), d=2.5) for sx in (-1, 1)])
    yb = F.face_y(0, zc - 10) - 0.3                   # piano posteriore della barba
    zp = zc - 11.5
    head = union([h, hair, brows, eyes, nose, mous])
    head = F.head_holes(head) - tearY(1.75, yb - 6.5, yb + 3, 0, zp)          # foro spinotto barba
    beard = hull(ellipsoid(11.5, 6.5, 5, 0, yb, zc - 12), ellipsoid(8.5, 5.5, 7, 0, yb, zc - 28), ellipsoid(4, 4, 4, 0, yb, zc - 42)) ^ box(-30, 30, yb, yb + 20, 0, 400)
    beard = beard - head - head.translate((0, 0.3, 0)) - head.translate((0, 0.2, -0.3)) - cylY(1.75, yb - 1, yb + 5, 0, zp, seg=24)
    bd = Part('barba', beard, NERO, [], orient='back'); bd.placed = beard
    pgb = Part('spinotto_barba', peg(), NERO, [], orient='up'); pgb.placed = None
    costume = dict(busto=ROSSO, busto_zone=[(NERO, band(F.z_hipell + 1, F.z_hipell + 5))],
                   coscia=MARRONE, gamba=NERO, braccio=ROSSO, avambraccio=ROSSO, mano=PELLE)
    parts = [Part('testa', head, PELLE, [(NERO, hair + brows + eyes + mous)], orient='up'), bd, pgb,
             std_torso_parts(F, costume)] + F.limbs(costume)
    slots = pal('Beige', 'Red', 'Black', 'Brown')
    return dict(fig=F, parts=parts, slots=slots, fili=6, nome='Mangiafuoco', H=200)

ALL = dict(geppetto=geppetto, gatto=gatto, volpe=volpe, fata=fata, mangiafuoco=mangiafuoco)

# =========================================================== GRILLO PARLANTE 7 cm
def grillo():
    CHIARO, SCURO, BIANCO, NERO = 1, 2, 3, 4
    F = None
    # corpo unico stampato di schiena (dorso piatto y=0)
    head = ellipsoid(9.5, 8.5, 8.5, 0, 0, 59)
    thor = ellipsoid(7.5, 7.5, 8, 0, 0, 45)
    abd = ellipsoid(9, 9.5, 13, 0, 0, 27)
    neck = hull(ellipsoid(5, 6, 3, 0, 0, 51), ellipsoid(5, 6, 3, 0, 0, 53))
    body = (hull(thor, abd) + head + neck) ^ box(-30, 30, 0, 30, 0, 100)
    lug = hull(cylY(3.4, 0, FIN_T, 0, 70.5, seg=32), box(-3, 3, 0, FIN_T, 64, 66))      # occhiello filo testa
    sh_fins = []; hip_fins = []
    for sx in (-1, 1):
        sh_fins.append(hull(cylY(3.4, 0, FIN_T, sx * 9.5, 46, seg=32), box(sx * 4 - 1, sx * 4 + 1, 0, FIN_T, 43, 49)))
        hip_fins.append(hull(cylY(3.4, 0, FIN_T, sx * 9.5, 19, seg=32), box(sx * 5 - 1, sx * 5 + 1, 0, FIN_T, 16, 22)))
    eyesW = []; eyesN = []
    for sx in (-1, 1):
        x, z = sx * 4.6, 61.5
        y = 8.5 * math.sqrt(max(1 - (x / 9.5) ** 2 - ((z - 59) / 8.5) ** 2, 0))
        eyesW.append(sphere(3.3, x, y - 1.2, z, seg=32))
        eyesN.append(sphere(1.5, x * 1.05, y + 1.4, z + 0.4, seg=24))
    eyesW, eyesN = union(eyesW), union(eyesN)
    smile = ellipsoid(3, 0.8, 0.8, 0, 8.5 * math.sqrt(1 - (5.5 / 8.5) ** 2) - 0.2, 53.5)
    m = union([body, lug] + sh_fins + hip_fins + [eyesW, eyesN, smile])
    m = m - wire_hole('y', 0, FIN_T / 2, 70.5, FIN_T)
    for sx in (-1, 1):
        m = m - wire_hole('y', sx * 9.5, FIN_T / 2, 46, FIN_T) - wire_hole('y', sx * 9.5, FIN_T / 2, 19, FIN_T)
        m = m - tearX(0.7, sx * 2.5 - 0.01, sx * 2.5 + 0.01, 0, 0) if False else m
    # antenne: due fori Ø1,2 per filo di nylon, dall'alto della testa (in stampa orizzontali, piccoli)
    for sx in (-1, 1):
        m = m - hull(cylZ(0.6, 60, 70, sx * 3.5, 4.5, seg=12), cylZ(0.01, 60, 70, sx * 3.5, 4.5 + 0.85, seg=6))
    # filo schiena: foro con sede nodo sul davanti della pancia
    m = m - str_hole_y(0, 30, 9.5, front=True)
    back = box(-30, 30, -1, 1.6, 0, 100)
    corpo = Part('corpo', m, CHIARO, [(NERO, eyesN), (BIANCO, eyesW), (SCURO, back), (NERO, smile)], orient='back')
    # braccia e zampe: pezzi piatti con occhiello in alto
    def limb(pts, r0, r1, hole_z, end_hole=None, T=4.0):
        segs = []
        for (a, b, ra, rb) in pts:
            segs.append(hull(cylY(ra, 0, T, a[0], a[1], seg=24), cylY(rb, 0, T, b[0], b[1], seg=24)))
        lm = union(segs)
        lm = lm - wire_hole('y', pts[0][0][0], T / 2, pts[0][0][1], T)
        if end_hole: lm = lm - str_hole_y(end_hole[0], end_hole[1], T, knot=False)
        return lm
    xa = 9.5 + SH_RING_SPAN
    arm = limb([((xa, 46), (xa + 1.5, 36), 3.4, 2.4), ((xa + 1.5, 36), (xa + 0.5, 28), 2.4, 3.2)], 0, 0, 46, end_hole=(xa + 0.5, 28.5))
    xl = 9.5 + SH_RING_SPAN - 2
    leg = limb([((xl, 19), (xl + 5, 11), 3.4, 2.6), ((xl + 5, 11), (xl + 1, 2.5), 2.6, 2.2), ((xl + 1, 2.5), (xl + 7, 2.2), 2.2, 2.2)], 0, 0, 19)
    braccio = Part('braccio_destro', arm, SCURO, [], orient='back')
    braccio_s = Part('braccio_sinistro', arm.mirror((1, 0, 0)), SCURO, [], orient='back')
    zampa = Part('zampa_destra', leg, SCURO, [], orient='back')
    zampa_s = Part('zampa_sinistra', leg.mirror((1, 0, 0)), SCURO, [], orient='back')
    for p in (corpo, braccio, braccio_s, zampa, zampa_s): p.placed = p.geom
    # stecca di comando (PETG): 3 fili
    st = hull(cylZ(6, 0, 8, 6, 0), cylZ(6, 0, 8, 144, 0)) - cylZ(STR_R + 0.05, -1, 9, 10, 0, seg=16) - cylZ(KNOT_R + 0.2, 6, 9, 10, 0, seg=24)
    st = st - cylZ(STR_R + 0.05, -1, 9, 140, 0, seg=16) - cylZ(KNOT_R + 0.2, 6, 9, 140, 0, seg=24)
    st = st - cylZ(2.5, -1, 9, 75, 0) - cylZ(4.0, -0.01, 1.5, 75, 0, r2=2.5) - cylZ(2.5, 6.5, 8.01, 75, 0, r2=4.0)
    for i in range(5):
        st = st - cylZ(1.0, 1.5, 6.5, 30 + 7 * i, 6.4, seg=16) - cylZ(1.0, 1.5, 6.5, 30 + 7 * i, -6.4, seg=16)
    stecca = Part('stecca_comando', st, 1, [], orient='flat', note='PETG')
    parts = [corpo, braccio, braccio_s, zampa, zampa_s]
    slots = pal('Bright Green', 'Bright Green', 'Jade White', 'Black')
    return dict(fig=None, parts=parts, slots=slots, fili=3, nome='Grillo Parlante', H=70, stecca=stecca)

ALL['grillo'] = grillo

# =========================================================== LUCIGNOLO 19 cm
def lucignolo():
    PELLE, VERDE, MARRONE, ROSSO = 1, 2, 3, 4
    F = Fig('lucignolo', k=1.093, wx=0.92, wy=0.92, R=13.5)
    zc, R, HY = F.ZC, F.R, F.HY
    h = F.head_base()
    hair = sphere(R + 1.2, 0, HY, zc, seg=72) ^ (band(zc + 1.5, 400) + band(zc - 8, 400, y1=HY - 2))
    tuft = sup45(ellipsoid(4.5, 2.2, 3.0, 2.5, F.face_y(2.5, zc + 6.5) + 0.3, zc + 6.5).rotate((0, 0, 0)), d=2)
    cap = sphere(R + 2.2, 0, HY - 0.8, zc + 0.5, seg=72) ^ band(zc + 7.5, 400)
    rt = math.sqrt((R + 2.2) ** 2 - 7.0 ** 2)
    cap = cap + (cylZ(rt - 2.4, zc + 5.1, zc + 7.51, 0, HY - 0.8, r2=rt, seg=72) ^ sphere(R + 2.2, 0, HY - 0.8, zc + 0.5, seg=72))   # brim a 45°
    tip = hull(sphere(5.5, 0, HY - 2.5, zc + R + 1.5, seg=40), sphere(3.2, 0, HY - 9.5, zc + R + 4.5, seg=32))
    tip = sup45(tip, dx=0, dy=1, d=3)
    pom = sphere(3.0, 0, HY - 12.0, zc + R + 5.5, seg=32)
    pom = sup45(pom, dx=0, dy=1, d=3)
    nose = sup45(ellipsoid(2.3, 2.6, 2.3, 0, F.face_y(0, zc - 0.5) + 0.8, zc - 0.5), d=2)
    eyes = union([sphere(1.6, sx * 4.7, F.face_y(4.7, zc + 2.6) - 0.5, zc + 2.6, seg=24) for sx in (-1, 1)])
    mouth = sup45(ellipsoid(2.6, 0.9, 0.8, 0, F.face_y(0, zc - 5.5) - 0.3, zc - 5.5), d=1)
    head = F.head_holes(union([h, hair, tuft, cap, tip, pom, nose, eyes, mouth]))
    costume = dict(busto=VERDE, busto_zone=[(ROSSO, band(F.z_sh + 4 * F.k, 400))],
                   coscia=MARRONE, gamba=PELLE, gamba_zone=[(MARRONE, band(-1, 10.5)), (MARRONE, band(F.Z_KNEE - 9, 400))],
                   braccio=VERDE, avambraccio=VERDE, mano=PELLE)
    parts = [Part('testa', head, PELLE, [(MARRONE, eyes + hair + tuft), (ROSSO, cap + tip + pom + mouth)], orient='up'),
             std_torso_parts(F, costume)] + F.limbs(costume)
    slots = pal('Beige', 'Bright Green', 'Brown', 'Red')
    return dict(fig=F, parts=parts, slots=slots, fili=6, nome='Lucignolo', H=190)

ALL['lucignolo'] = lucignolo

# =========================================================== PINOCCHIO (pezzi dal thread di Pinocchio, solo colori)
def pinocchio():
    import sys, types, importlib
    src = '/mnt/project-files/modelli/sorgenti'
    if src not in sys.path: sys.path.append(src)
    PP = importlib.import_module('parts')
    PELLE, ROSSO, BLU, MARRONE = 1, 2, 3, 4
    F = types.SimpleNamespace(X_LEG=PP.X_LEG, X_ARM=PP.X_ARM, Z_HIP=PP.Z_HIP, Z_KNEE=PP.Z_KNEE, Z_ELB=PP.Z_ELB, legs=True,
                              HY=PP.HY, Z_NECK=128.0, X_TF=18.6, Z_SHR=119.0, Z_WRIST=PP.Z_WRIST)
    parts = [Part('testa', PP.head(), PELLE, [(ROSSO, band(160.2, 400))], orient='up'),
             Part('busto', PP.torso(), ROSSO, [(BLU, band(-1, 88))], orient='back'),
             Part('coscia', PP.thigh(), BLU, [], qty=2),
             Part('gamba_con_piede', PP.shin(), PELLE, [(MARRONE, band(-1, 10.5))], qty=2),
             Part('braccio', PP.upper_arm(), ROSSO, [], qty=2),
             Part('avambraccio', PP.forearm(), ROSSO, [], qty=2),
             Part('mano_destra', PP.hand(+1), PELLE, []), Part('mano_sinistra', PP.hand(-1), PELLE, [])]
    for L, br, nm in ((10, False, 'naso_corto'), (22, False, 'naso_medio'), (36, True, 'naso_lungo_con_foglia')):
        n = Part(nm, PP.nose(L, br), PELLE, [], orient='up')
        if nm == 'naso_medio':
            n.T = lambda m: m.rotate((0, 0, 90)).rotate((-90, 0, 0)).translate((0, PP.NOSE_P, PP.Z_NOSE))
        else:
            n.placed = None
        parts.append(n)
    slots = pal('Beige', 'Red', 'Blue', 'Brown')
    return dict(fig=F, parts=parts, slots=slots, fili=6, nome='Pinocchio', H=180)

ALL['pinocchio'] = pinocchio
ALL = {k: (lambda f=f: dedupe(f())) for k, f in ALL.items()}
