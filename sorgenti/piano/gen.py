# -*- coding: utf-8 -*-
"""Genera il piano illustrato (HTML) delle marionette di Pinocchio."""
import math

RED = "#b3261e"; TEAL = "#1f6f8b"; WOOD = "#d9a066"; INK = "#1d1a17"; MUTE = "#6b625a"; PAPER = "#ffffff"

def pt(x, y, a, l):
    r = math.radians(a)
    return (x + l * math.sin(r), y + l * math.cos(r))

# ---------------------------------------------------------------- personaggi
CH = {
 "pinocchio": dict(H=180, skin="#e8b98a", body="#c8102e", legs="#2e6fb5", limb="#e8b98a", w=16, name="Pinocchio"),
 "geppetto":  dict(H=195, skin="#f0c9a0", body="#6b4f2a", legs="#4a4a4a", limb="#6b4f2a", w=19, name="Geppetto"),
 "fata":      dict(H=190, skin="#f3d3b8", body="#3fa7d6", legs="#3fa7d6", limb="#f3d3b8", w=15, name="Fata Turchina"),
 "mangia":    dict(H=200, skin="#e0a27a", body="#8e1b1b", legs="#3a2a1a", limb="#8e1b1b", w=24, name="Mangiafuoco"),
 "gatto":     dict(H=165, skin="#8a8f98", body="#55606e", legs="#55606e", limb="#8a8f98", w=14, name="Gatto"),
 "volpe":     dict(H=175, skin="#e07a2e", body="#7a5a3a", legs="#7a5a3a", limb="#e07a2e", w=14, name="Volpe"),
 "grillo":    dict(H=70,  skin="#6dbb3c", body="#3f8a2a", legs="#3f8a2a", limb="#6dbb3c", w=0, name="Grillo Parlante"),
}

def grillo(g):
    # disegnato in mm, piedi a y=0, alto 70
    o = []
    o.append(f'<ellipse cx="0" cy="-28" rx="9" ry="16" fill="{g["body"]}"/>')
    o.append(f'<circle cx="0" cy="-50" r="9" fill="{g["skin"]}"/>')
    o.append('<circle cx="-3.5" cy="-52" r="2.2" fill="#fff"/><circle cx="3.5" cy="-52" r="2.2" fill="#fff"/>')
    o.append(f'<circle cx="-3.5" cy="-52" r="1" fill="{INK}"/><circle cx="3.5" cy="-52" r="1" fill="{INK}"/>')
    o.append(f'<path d="M-3 -58 Q-10 -70 -16 -68 M3 -58 Q10 -70 16 -68" stroke="{g["body"]}" stroke-width="1.4" fill="none"/>')
    o.append(f'<path d="M-6 -15 L-9 0 M6 -15 L9 0" stroke="{g["body"]}" stroke-width="3" stroke-linecap="round"/>')
    o.append(f'<path d="M-8 -34 L-15 -22 M8 -34 L15 -22" stroke="{g["skin"]}" stroke-width="2.6" stroke-linecap="round"/>')
    o.append(f'<path d="M-9 -60 h18 l-2 -4 h-14 z" fill="{INK}"/><rect x="-5" y="-68" width="10" height="5" fill="{INK}"/>')
    return "".join(o)

def figure(kind, pose=None, joints=False):
    """Restituisce SVG in coordinate mm (piedi a y=0)."""
    g = CH[kind]
    if kind == "grillo":
        return grillo(g)
    u = g["H"] / 180.0
    w = g["w"] * u
    P = pose or {}
    la = P.get("la", (12, 5)); ra = P.get("ra", (12, 5))
    o = []
    sh = -104 * u; hipY = -54 * u
    # gambe
    for sgn in (-1, 1):
        hx = sgn * 9 * u
        k = pt(hx, hipY, 0, 27 * u); a = pt(k[0], k[1], 0, 22 * u)
        if kind != "fata":
            o.append(f'<path d="M{hx:.1f} {hipY:.1f} L{k[0]:.1f} {k[1]:.1f} L{a[0]:.1f} {a[1]:.1f}" stroke="{g["legs"]}" stroke-width="{9*u:.1f}" stroke-linecap="round" fill="none"/>')
            o.append(f'<ellipse cx="{a[0]+sgn*3*u:.1f}" cy="{-3*u:.1f}" rx="{8*u:.1f}" ry="{4*u:.1f}" fill="{INK}"/>')
    # coda per gatto e volpe
    if kind in ("gatto", "volpe"):
        col = g["skin"]
        o.append(f'<path d="M{w*0.8:.1f} {-60*u:.1f} C{w+18*u:.1f} {-50*u:.1f} {w+22*u:.1f} {-90*u:.1f} {w+12*u:.1f} {-105*u:.1f}" stroke="{col}" stroke-width="{7*u:.1f}" fill="none" stroke-linecap="round"/>')
        if kind == "volpe":
            o.append(f'<circle cx="{w+12*u:.1f}" cy="{-105*u:.1f}" r="{4*u:.1f}" fill="#fff"/>')
    # gonna fata
    if kind == "fata":
        o.append(f'<path d="M{-w:.1f} {-70*u:.1f} L{w:.1f} {-70*u:.1f} L{30*u:.1f} {-2*u:.1f} Q0 {4*u:.1f} {-30*u:.1f} {-2*u:.1f} Z" fill="{g["body"]}"/>')
    # busto
    o.append(f'<rect x="{-w:.1f}" y="{-110*u:.1f}" width="{2*w:.1f}" height="{52*u:.1f}" rx="{5*u:.1f}" fill="{g["body"]}"/>')
    if kind == "pinocchio":
        o.append(f'<rect x="{-17*u:.1f}" y="{-66*u:.1f}" width="{34*u:.1f}" height="{14*u:.1f}" rx="3" fill="#e9c46a"/>')
        o.append(f'<path d="M-9 -110 L0 -100 L9 -110 Z" fill="#fff"/>')
    if kind == "geppetto":
        o.append(f'<rect x="{-w:.1f}" y="{-72*u:.1f}" width="{2*w:.1f}" height="{14*u:.1f}" fill="#e9c46a"/>')
    # braccia
    for sgn, (a1, a2) in ((-1, la), (1, ra)):
        sx = sgn * (w + 3 * u)
        e = pt(sx, sh, sgn * a1, 28 * u)
        wr = pt(e[0], e[1], sgn * a2, 26 * u)
        o.append(f'<path d="M{sx:.1f} {sh:.1f} L{e[0]:.1f} {e[1]:.1f} L{wr[0]:.1f} {wr[1]:.1f}" stroke="{g["limb"]}" stroke-width="{7*u:.1f}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
        o.append(f'<circle cx="{wr[0]:.1f}" cy="{wr[1]+4*u:.1f}" r="{5*u:.1f}" fill="{g["skin"]}"/>')
    # testa
    hy = -130 * u; r = 18 * u
    if kind == "mangia":
        o.append(f'<path d="M{-16*u:.1f} {hy:.1f} Q{-20*u:.1f} {-80*u:.1f} 0 {-62*u:.1f} Q{20*u:.1f} {-80*u:.1f} {16*u:.1f} {hy:.1f} Z" fill="#1b1b1b"/>')
    if kind == "fata":
        o.append(f'<path d="M{-21*u:.1f} {hy:.1f} Q{-24*u:.1f} {-95*u:.1f} {-12*u:.1f} {-98*u:.1f} L{12*u:.1f} {-98*u:.1f} Q{24*u:.1f} {-95*u:.1f} {21*u:.1f} {hy:.1f} Q0 {-160*u:.1f} {-21*u:.1f} {hy:.1f} Z" fill="#2a8fd0"/>')
    o.append(f'<circle cx="0" cy="{hy:.1f}" r="{r:.1f}" fill="{g["skin"]}"/>')
    ex = 6 * u
    o.append(f'<circle cx="{-ex:.1f}" cy="{hy-3*u:.1f}" r="{2*u:.1f}" fill="{INK}"/><circle cx="{ex:.1f}" cy="{hy-3*u:.1f}" r="{2*u:.1f}" fill="{INK}"/>')
    if kind == "pinocchio":
        o.append(f'<rect x="{14*u:.1f}" y="{hy-1*u:.1f}" width="{20*u:.1f}" height="{4.5*u:.1f}" rx="2" fill="#d99b62"/>')
        o.append(f'<polygon points="{-17*u:.1f},{hy-10*u:.1f} {17*u:.1f},{hy-10*u:.1f} {6*u:.1f},{hy-48*u:.1f}" fill="#f4f1e8" stroke="{INK}" stroke-width="0.8"/>')
    if kind == "geppetto":
        o.append(f'<path d="M{-19*u:.1f} {hy:.1f} Q{-20*u:.1f} {hy-24*u:.1f} 0 {hy-22*u:.1f} Q{20*u:.1f} {hy-24*u:.1f} {19*u:.1f} {hy:.1f} Q{12*u:.1f} {hy-12*u:.1f} 0 {hy-14*u:.1f} Q{-12*u:.1f} {hy-12*u:.1f} {-19*u:.1f} {hy:.1f} Z" fill="#e9b949"/>')
        o.append(f'<path d="M{-10*u:.1f} {hy+7*u:.1f} Q0 {hy+3*u:.1f} {10*u:.1f} {hy+7*u:.1f}" stroke="#ddd" stroke-width="{3*u:.1f}" fill="none"/>')
    if kind == "mangia":
        o.append(f'<path d="M{-14*u:.1f} {hy-9*u:.1f} h{28*u:.1f}" stroke="#1b1b1b" stroke-width="{3*u:.1f}"/>')
    if kind in ("gatto", "volpe"):
        tall = 16 if kind == "volpe" else 11
        for sgn in (-1, 1):
            o.append(f'<polygon points="{sgn*6*u:.1f},{hy-15*u:.1f} {sgn*17*u:.1f},{hy-9*u:.1f} {sgn*15*u:.1f},{hy-(16+tall)*u:.1f}" fill="{g["skin"]}"/>')
        if kind == "volpe":
            o.append(f'<polygon points="{-7*u:.1f},{hy+4*u:.1f} {7*u:.1f},{hy+4*u:.1f} 0,{hy+15*u:.1f}" fill="#fff"/>')
        else:
            o.append(f'<path d="M{-14*u:.1f} {hy+4*u:.1f} h{-8*u:.1f} M{14*u:.1f} {hy+4*u:.1f} h{8*u:.1f}" stroke="{INK}" stroke-width="0.8"/>')
            o.append(f'<rect x="{-9*u:.1f}" y="{hy-6*u:.1f}" width="{7*u:.1f}" height="{5*u:.1f}" rx="1" fill="{INK}"/>')
    return "".join(o)

PINO_J = dict(  # coordinate mm per Pinocchio, posa standard
)

def pino_points():
    u = 1; w = 16
    sh = -104; hipY = -54
    pts = {}
    pts["collo"] = (0, -111)
    for name, sgn, (a1, a2) in (("sx", -1, (12, 5)), ("dx", 1, (12, 5))):
        sx = sgn * (w + 3)
        e = pt(sx, sh, sgn * a1, 28); wr = pt(e[0], e[1], sgn * a2, 26)
        pts["spalla_" + name] = (sx, sh); pts["gomito_" + name] = e; pts["polso_" + name] = wr
        pts["mano_" + name] = (wr[0], wr[1] + 4)
        hx = sgn * 9; k = pt(hx, hipY, 0, 27)
        pts["anca_" + name] = (hx, hipY); pts["ginocchio_" + name] = k
        pts["orecchio_" + name] = (sgn * 18, -130)
    pts["schiena"] = (0, -98)
    return pts

# ---------------------------------------------------------------- figure SVG
def svg_cover():
    s = 1.9; cx = 300; base = 600
    P = pino_points()
    T = lambda p: (cx + p[0] * s, base + p[1] * s)
    o = [f'<svg viewBox="0 0 600 620" role="img" aria-label="Marionetta di Pinocchio appesa al bilancino a una mano con sei fili">']
    # sipario
    o.append(f'<path d="M0 0 H600 V40 Q540 70 470 40 Q400 70 300 40 Q200 70 130 40 Q60 70 0 40 Z" fill="{RED}"/>')
    o.append(f'<path d="M0 0 V620 H40 Q70 300 20 0 Z M600 0 V620 H560 Q530 300 580 0 Z" fill="{RED}" opacity=".9"/>')
    o.append(f'<rect x="0" y="606" width="600" height="14" fill="{WOOD}"/>')
    # bilancino vista frontale
    cy = 110
    o.append(f'<rect x="{cx-75}" y="{cy}" width="150" height="10" rx="4" fill="{WOOD}" stroke="{INK}" stroke-width="1.2"/>')  # bilanciere gambe
    o.append(f'<rect x="{cx-53}" y="{cy+22}" width="106" height="10" rx="4" fill="#b97a3c" stroke="{INK}" stroke-width="1.2"/>')  # barra testa
    o.append(f'<rect x="{cx-7}" y="{cy-6}" width="14" height="44" rx="3" fill="#8a5a2b"/>')
    o.append(f'<path d="M{cx} {cy-6} V{cy-26} a12 12 0 1 1 12 -12" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    o.append(f'<circle cx="{cx}" cy="{cy+50}" r="6" fill="none" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<line x1="{cx}" y1="{cy+38}" x2="{cx}" y2="{cy+44}" stroke="{INK}" stroke-width="2"/>')
    fili = [((cx-50, cy+32), T(P["orecchio_sx"])), ((cx+50, cy+32), T(P["orecchio_dx"])),
            ((cx-72, cy+10), T(P["ginocchio_sx"])), ((cx+72, cy+10), T(P["ginocchio_dx"])),
            ((cx, cy+56), T(P["mano_sx"])), ((cx, cy+56), T(P["mano_dx"]))]
    o.append(f'<g transform="translate({cx},{base}) scale({s})">{figure("pinocchio")}</g>')
    for a, b in fili:
        o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{TEAL}" stroke-width="1.3"/>')
    b = T(P["schiena"])
    o.append(f'<line x1="{cx}" y1="{cy+38}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{TEAL}" stroke-width="1.3" stroke-dasharray="4 4"/>')
    o.append('</svg>')
    return "".join(o)


def svg_snodo():
    # sezione snodo S1 scala 10 px/mm
    o = ['<svg viewBox="0 0 680 245" role="img" aria-label="Sezione dello snodo a forcella con perno a scatto e quote principali">',
         '<defs><pattern id="hat" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#9c6b3a" stroke-width="2"/></pattern>',
         '<pattern id="hat2" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#2e6fb5" stroke-width="2"/></pattern>',
         f'<marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>']
    X0 = 40; Y0 = 70
    # forcella (parte A)
    o.append(f'<path d="M{X0} {Y0} H{X0+180} V{Y0+30} H{X0+60} V{Y0+76} H{X0+180} V{Y0+106} H{X0} Z" fill="url(#hat)" stroke="{INK}" stroke-width="1.5"/>')
    # linguetta (parte B)
    o.append(f'<rect x="{X0+100}" y="{Y0+33}" width="190" height="40" fill="url(#hat2)" stroke="{INK}" stroke-width="1.5"/>')
    # foro e perno
    px = X0 + 150
    o.append(f'<rect x="{px-21.5}" y="{Y0-2}" width="43" height="110" fill="{PAPER}" stroke="none"/>')
    o.append(f'<path d="M{px-20} {Y0-4} V{Y0+108} M{px+20} {Y0-4} V{Y0+108}" stroke="{RED}" stroke-width="2"/>')
    o.append(f'<rect x="{px-20}" y="{Y0-4}" width="40" height="112" fill="#f6d7d3" stroke="{RED}" stroke-width="2"/>')
    o.append(f'<rect x="{px-32}" y="{Y0-24}" width="64" height="20" rx="4" fill="#f6d7d3" stroke="{RED}" stroke-width="2"/>')
    o.append(f'<path d="M{px-20} {Y0+108} L{px-26} {Y0+116} L{px-14} {Y0+128} H{px-3} V{Y0+60} M{px+20} {Y0+108} L{px+26} {Y0+116} L{px+14} {Y0+128} H{px+3} V{Y0+60}" fill="#f6d7d3" stroke="{RED}" stroke-width="2"/>')
    o.append(f'<line x1="{px}" y1="{Y0-34}" x2="{px}" y2="{Y0+140}" stroke="{INK}" stroke-dasharray="8 3 2 3" stroke-width=".8"/>')
    # etichette parti
    o.append(f'<text x="{X0}" y="{Y0-12}" class="lb">A · forcella</text>')
    o.append(f'<text x="{X0+300}" y="{Y0+58}" class="lb">B · linguetta</text>')
    o.append(f'<text x="{px-34}" y="{Y0+158}" class="lb" fill="{RED}">perno a scatto</text>')
    # quote
    qx = 440
    q = [("parete forcella 3 mm", Y0 + 15), ("gioco 0,3 mm per lato", Y0 + 32), ("linguetta 4 mm", Y0 + 53), ("perno Ø 4 · foro Ø 4,3", Y0 + 92), ("testa Ø 6,4 mm", Y0 - 14)]
    tx = {Y0 + 15: X0 + 200, Y0 + 32: X0 + 230, Y0 + 53: X0 + 290, Y0 + 92: px + 22, Y0 - 14: px + 33}
    for t, y in q:
        o.append(f'<line x1="{tx[y]}" y1="{y}" x2="{qx-6}" y2="{y}" stroke="{MUTE}" stroke-width=".8"/><circle cx="{tx[y]}" cy="{y}" r="2" fill="{MUTE}"/>')
        o.append(f'<text x="{qx}" y="{y+4}" class="sm">{t}</text>')
    # quota spessore totale
    o.append(f'<line x1="{X0-14}" y1="{Y0}" x2="{X0-14}" y2="{Y0+106}" stroke="{INK}" marker-start="url(#ar)" marker-end="url(#ar)"/>')
    o.append(f'<text x="{X0-20}" y="{Y0+53}" class="sm" transform="rotate(-90 {X0-20} {Y0+53})" text-anchor="middle">10,6 mm</text>')
    o.append(f'<text x="{qx}" y="{Y0+150}" class="sm">sezione sull\'asse del perno, scala 10:1</text>')
    o.append('</svg>')
    return "".join(o)


def svg_snodi_tipi():
    o = [f'<svg viewBox="0 0 680 230" role="img" aria-label="Snodo a cerniera con fermo, snodo libero ad anelli e perno stampato coricato">',
         f'<defs><marker id="ar2" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>']
    # 1. ginocchio cerniera con fermo
    cx, cy = 110, 95
    o.append(f'<rect x="{cx-16}" y="{cy-80}" width="32" height="80" rx="14" fill="#2e6fb5"/>')
    o.append(f'<g transform="rotate(-35 {cx} {cy})"><rect x="{cx-14}" y="{cy}" width="28" height="80" rx="13" fill="#e8b98a"/></g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="#f6d7d3" stroke="{RED}" stroke-width="2"/>')
    o.append(f'<path d="M{cx+16} {cy-6} h12" stroke="{RED}" stroke-width="3"/>')
    o.append(f'<path d="M{cx+50} {cy+10} A60 60 0 0 1 {cx+20} {cy+62}" stroke="{INK}" fill="none" marker-end="url(#ar2)"/>')
    o.append(f'<text x="{cx+46}" y="{cy-4}" class="sm">fermo</text><text x="{cx+62}" y="{cy+44}" class="sm">0°–110°</text>')
    o.append(f'<text x="30" y="215" class="lb">S1 · cerniera con fermo</text>')
    # 2. anelli
    ax = 330
    o.append(f'<rect x="{ax-16}" y="20" width="32" height="70" rx="12" fill="{RED}"/>')
    o.append(f'<rect x="{ax-13}" y="118" width="26" height="70" rx="12" fill="#e8b98a"/>')
    o.append(f'<ellipse cx="{ax}" cy="94" rx="8" ry="11" fill="none" stroke="{INK}" stroke-width="3"/>')
    o.append(f'<ellipse cx="{ax}" cy="114" rx="8" ry="11" fill="none" stroke="{TEAL}" stroke-width="3"/>')
    o.append(f'<text x="{ax+26}" y="100" class="sm">occhiello stampato</text><text x="{ax+26}" y="118" class="sm" fill="{TEAL}">anello in cordino</text>')
    o.append(f'<text x="250" y="215" class="lb">S2 · libero ad anelli</text>')
    # 3. stampa perno coricato
    bx = 560
    o.append(f'<line x1="{bx-80}" y1="150" x2="{bx+90}" y2="150" stroke="{INK}" stroke-width="3"/>')
    o.append(f'<text x="{bx-80}" y="170" class="sm">piatto di stampa</text>')
    o.append(f'<path d="M{bx-17.3} 150 A20 20 0 1 1 {bx+17.3} 150 Z" fill="#f6d7d3" stroke="{RED}" stroke-width="2"/>')
    o.append(f'<text x="{bx-44}" y="100" class="sm">perno a sezione "D"</text>')
    o.append(f'<text x="{bx-44}" y="116" class="sm">stampato sul fianco piatto</text>')
    o.append(f'<text x="480" y="215" class="lb">Stampa senza supporti</text>')
    o.append('</svg>')
    return "".join(o)


def svg_schema():
    s = 2.3; cx = 210; base = 450
    P = pino_points()
    T = lambda p: (cx + p[0] * s, base + p[1] * s)
    o = [f'<svg viewBox="0 0 440 470" role="img" aria-label="Pinocchio in vista frontale con gli snodi colorati per tipo e i sei punti di attacco dei fili numerati">']
    o.append(f'<g transform="translate({cx},{base}) scale({s})">{figure("pinocchio")}</g>')
    s1 = ["gomito_sx", "gomito_dx", "anca_sx", "anca_dx", "ginocchio_sx", "ginocchio_dx"]
    s2 = ["collo", "spalla_sx", "spalla_dx", "polso_sx", "polso_dx"]
    for k in s1:
        x, y = T(P[k]); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#fff" stroke="{RED}" stroke-width="3"/>')
    for k in s2:
        x, y = T(P[k]); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#fff" stroke="{TEAL}" stroke-width="3"/>')
    att = [("1", "orecchio_sx", -1), ("2", "orecchio_dx", 1), ("3", "mano_sx", -1), ("3", "mano_dx", 1), ("4", "schiena", 0), ("5", "ginocchio_sx", -1), ("6", "ginocchio_dx", 1)]
    for n, k, sgn in att:
        x, y = T(P[k])
        if k == "schiena":
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{INK}"/><line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y-0:.1f}"/>')
            lx, ly = x + 0, y
            o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+64:.1f}" y2="{y+18:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="3 3"/>')
            o.append(f'<circle cx="{x+76:.1f}" cy="{y+22:.1f}" r="11" fill="{INK}"/><text x="{x+76:.1f}" y="{y+26.5:.1f}" class="num">{n}</text>')
            o.append(f'<text x="{x+92:.1f}" y="{y+26:.1f}" class="sm">sulla schiena</text>')
            continue
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{INK}"/>')
        lx = x + sgn * 34; ly = y - 30
        if k.startswith("ginocchio"):
            lx = x + sgn * 40; ly = y + 6
        o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="{INK}" stroke-width="1"/>')
        o.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="11" fill="{INK}"/><text x="{lx:.1f}" y="{ly+4.5:.1f}" class="num">{n}</text>')
    o.append('</svg>')
    return "".join(o)


def svg_bilancino():
    o = [f'<svg viewBox="0 0 680 470" role="img" aria-label="Bilancino a una mano in pianta e di fianco, con barra testa, bilanciere gambe, anello mani, gancio e fori numerati">',
         f'<defs><pattern id="grip" width="6" height="6" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="6" stroke="#8a5a2b" stroke-width="2"/></pattern>',
         f'<marker id="ar3" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>']
    o.append(f'<text x="20" y="24" class="lb">Pianta (visto dall\'alto)</text>')
    # asta principale
    o.append(f'<rect x="90" y="140" width="480" height="22" rx="8" fill="{WOOD}" stroke="{INK}" stroke-width="1.4"/>')
    o.append(f'<rect x="380" y="140" width="140" height="22" fill="url(#grip)" opacity=".7"/>')
    # bilanciere gambe
    o.append(f'<rect x="108" y="50" width="22" height="202" rx="8" fill="#b97a3c" stroke="{INK}" stroke-width="1.4"/>')
    o.append(f'<circle cx="119" cy="151" r="5" fill="{INK}"/>')
    o.append(f'<path d="M150 72 A110 110 0 0 1 150 230" stroke="{INK}" fill="none" stroke-dasharray="4 3" marker-start="url(#ar3)" marker-end="url(#ar3)"/>')
    # barra testa
    o.append(f'<rect x="270" y="80" width="22" height="142" rx="8" fill="#b97a3c" stroke="{INK}" stroke-width="1.4"/>')
    # anello mani e gancio
    o.append(f'<circle cx="340" cy="151" r="9" fill="none" stroke="{INK}" stroke-width="3"/>')
    o.append(f'<circle cx="305" cy="151" r="5" fill="{RED}"/>')
    # fori numerati
    holes = [("5", 119, 62), ("6", 119, 240), ("1", 281, 92), ("2", 281, 210), ("3", 340, 151), ("4", 556, 151)]
    for n, x, y in holes:
        o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>')
    lab = [("5", 119, 62, 70, 40), ("6", 119, 240, 70, 270), ("1", 281, 92, 250, 52), ("2", 281, 210, 250, 250), ("3", 340, 151, 372, 106), ("4", 556, 151, 600, 118)]
    for n, x, y, lx, ly in lab:
        o.append(f'<line x1="{x}" y1="{y}" x2="{lx}" y2="{ly}" stroke="{INK}" stroke-width="1"/><circle cx="{lx}" cy="{ly}" r="11" fill="{INK}"/><text x="{lx}" y="{ly+4.5}" class="num">{n}</text>')
    o.append(f'<text x="160" y="40" class="sm">bilanciere gambe (perno)</text>')
    o.append(f'<text x="304" y="74" class="sm">barra testa (fissa)</text>')
    o.append(f'<text x="404" y="190" class="sm">impugnatura</text>')
    o.append(f'<text x="300" y="134" class="sm" fill="{RED}">gancio</text>')
    o.append(f'<text x="22" y="156" class="sm">davanti</text>')
    o.append(f'<line x1="90" y1="282" x2="570" y2="282" stroke="{INK}" marker-start="url(#ar3)" marker-end="url(#ar3)"/>')
    o.append(f'<text x="330" y="298" class="sm" text-anchor="middle">circa 180 mm</text>')
    # vista laterale
    o.append(f'<text x="20" y="330" class="lb">Fianco</text>')
    y = 400
    o.append(f'<rect x="90" y="{y}" width="480" height="14" rx="6" fill="{WOOD}" stroke="{INK}" stroke-width="1.4"/>')
    o.append(f'<g transform="rotate(-12 119 {y-6})"><rect x="60" y="{y-12}" width="118" height="10" rx="4" fill="#b97a3c" stroke="{INK}" stroke-width="1.2"/></g>')
    o.append(f'<rect x="271" y="{y-14}" width="20" height="14" fill="#b97a3c" stroke="{INK}" stroke-width="1.2"/>')
    o.append(f'<path d="M305 {y} V{y-46} a14 14 0 1 1 14 -14" stroke="{RED}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    for x in (70, 168, 281, 340, 556):
        dash = ' stroke-dasharray="4 3"' if x == 556 else ''
        y0 = y + 14 if x not in (70, 168) else (y - 2 if x == 70 else y - 22)
        o.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="466" stroke="{TEAL}" stroke-width="1.4"{dash}/>')
    o.append(f'<text x="360" y="{y-30}" class="sm">pollice: dondola il bilanciere → cammina</text>')
    o.append(f'<text x="400" y="452" class="sm" fill="{TEAL}">fili verso la marionetta</text>')
    o.append('</svg>')
    return "".join(o)


def svg_scala():
    order = ["grillo", "gatto", "volpe", "pinocchio", "fata", "geppetto", "mangia"]
    s = 1.7; base = 400; left = 70; step = 82
    o = [f'<svg viewBox="0 0 680 450" role="img" aria-label="Sette personaggi affiancati in scala su un righello da 0 a 20 centimetri">']
    for cm in range(0, 21, 5):
        y = base - cm * 10 * s
        o.append(f'<line x1="{left-10}" y1="{y:.1f}" x2="670" y2="{y:.1f}" stroke="#d8cfc4" stroke-width="{1.2 if cm else 2}"/>')
        o.append(f'<text x="{left-16}" y="{y+4:.1f}" class="sm" text-anchor="end">{cm} cm</text>')
    # fascia 15-20
    o.append(f'<rect x="{left-10}" y="{base-200*s:.1f}" width="610" height="{50*s:.1f}" fill="{RED}" opacity=".07"/>')
    for i, k in enumerate(order):
        x = left + 34 + i * step
        o.append(f'<g transform="translate({x},{base}) scale({s})">{figure(k)}</g>')
        g = CH[k]
        o.append(f'<text x="{x}" y="{base+22}" class="sm" text-anchor="middle">{g["name"].replace(" Parlante","").replace(" Turchina","")}</text>')
        o.append(f'<text x="{x}" y="{base+38}" class="sm b" text-anchor="middle">{g["H"]/10:g} cm</text>')
    o.append('</svg>')
    return "".join(o)


def svg_fasi():
    fasi = [("1", "Snodi e bilancino", "provini, perno|e bilancino"),
            ("2", "Prototipo Pinocchio", "stampa, montaggio|e prova con i ragazzi"),
            ("3", "Altri sei personaggi", "stessi snodi|e stessa scala"),
            ("4", "Kit finale", "file 3MF, guida,|fili e colori")]
    o = [f'<svg viewBox="0 0 680 150" role="img" aria-label="Quattro fasi del progetto in sequenza">']
    o.append(f'<line x1="40" y1="50" x2="640" y2="50" stroke="{INK}" stroke-width="3"/>')
    for i, (n, t, d) in enumerate(fasi):
        x = 85 + i * 170
        o.append(f'<circle cx="{x}" cy="50" r="22" fill="{RED if i==0 else PAPER}" stroke="{RED}" stroke-width="3"/>')
        o.append(f'<text x="{x}" y="57" class="big" text-anchor="middle" fill="{"#fff" if i==0 else RED}">{n}</text>')
        o.append(f'<text x="{x}" y="98" class="lb" text-anchor="middle">{t}</text>')
        for j, line in enumerate(d.split("|")):
            o.append(f'<text x="{x}" y="{116+j*15}" class="sm" text-anchor="middle">{line}</text>')
    o.append(f'<text x="12" y="20" class="sm" fill="{RED}">✓ approvazione del piano</text>')
    o.append('</svg>')
    return "".join(o)

def svg_percorso():
    st = [("Stampa", "4–6 h di macchina"), ("Rifinitura", "30 min"), ("Prova a secco", "20 min"),
          ("Colorazione", "2 h + 24 h asciug."), ("Assemblaggio", "30 min"), ("Bilancino", "20 min"),
          ("Montaggio fili", "45 min"), ("Taratura", "15 min"), ("Prova e cura", "sempre")]
    o = [f'<svg viewBox="0 0 680 300" role="img" aria-label="Nove passi di realizzazione in sequenza a serpentina, dalla stampa alla prova">']
    xs = [80, 300, 510]; ys = [50, 150, 250]
    pts = []
    for r in range(3):
        row = xs if r % 2 == 0 else xs[::-1]
        for x in row: pts.append((x, ys[r]))
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    d = f"M{pts[0][0]} {pts[0][1]} H{pts[2][0]} C600 {ys[0]} 600 {ys[1]} {pts[3][0]} {ys[1]} H{pts[5][0]} C10 {ys[1]} 10 {ys[2]} {pts[6][0]} {ys[2]} H{pts[8][0]}"
    o.append(f'<path d="{d}" stroke="{WOOD}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    for i, ((x, y), (t, tm)) in enumerate(zip(pts, st)):
        col = RED if i in (0, 6) else INK
        o.append(f'<circle cx="{x}" cy="{y}" r="20" fill="#fff" stroke="{col}" stroke-width="3"/>')
        o.append(f'<text x="{x}" y="{y+7}" class="big" text-anchor="middle" fill="{col}">{i+1}</text>')
        o.append(f'<text x="{x+28}" y="{y-4}" class="lb">{t}</text>')
        o.append(f'<text x="{x+28}" y="{y+13}" class="sm" fill="{MUTE}">{tm}</text>')
    o.append('</svg>')
    return "".join(o)


def svg_montaggio():
    s = 1.25; cx = 230; base = 340
    P = pino_points()
    T = lambda p: (cx + p[0] * s, base + p[1] * s)
    o = [f'<svg viewBox="0 0 600 370" role="img" aria-label="Montaggio dei fili: bilancino appeso a un gancio, marionetta in piedi sul tavolo, fili legati in ordine dalla testa alle mani">']
    # supporto
    o.append(f'<rect x="20" y="{base}" width="440" height="10" fill="{WOOD}"/>')
    o.append(f'<rect x="40" y="18" width="8" height="{base-18}" fill="#8a5a2b"/><rect x="40" y="18" width="200" height="8" fill="#8a5a2b"/>')
    cy = 62
    o.append(f'<path d="M{cx} 26 V{cy-14}" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<path d="M{cx} {cy} V{cy-12} a8 8 0 1 1 8 -8" stroke="{RED}" stroke-width="3" fill="none"/>')
    o.append(f'<rect x="{cx-70}" y="{cy}" width="140" height="9" rx="4" fill="{WOOD}" stroke="{INK}"/>')
    o.append(f'<rect x="{cx-48}" y="{cy+18}" width="96" height="9" rx="4" fill="#b97a3c" stroke="{INK}"/>')
    o.append(f'<circle cx="{cx}" cy="{cy+42}" r="5" fill="none" stroke="{INK}" stroke-width="2"/><line x1="{cx}" y1="{cy+27}" x2="{cx}" y2="{cy+37}" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<g transform="translate({cx},{base}) scale({s})">{figure("pinocchio")}</g>')
    fili = [("1", (cx-45, cy+27), T(P["orecchio_sx"])), ("1", (cx+45, cy+27), T(P["orecchio_dx"])),
            ("3", (cx-67, cy+9), T(P["ginocchio_sx"])), ("3", (cx+67, cy+9), T(P["ginocchio_dx"])),
            ("4", (cx, cy+47), T(P["mano_sx"])), ("4", (cx, cy+47), T(P["mano_dx"]))]
    for n, a, b in fili:
        o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{TEAL}" stroke-width="1.4"/>')
    b = T(P["schiena"])
    o.append(f'<line x1="{cx}" y1="{cy+27}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{TEAL}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    # etichette ordine
    for n, (x, y) in (("1", (cx-82, 150)), ("2", (cx+58, 128)), ("3", (cx-110, 250)), ("4", (cx+72, 200))):
        o.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{RED}"/><text x="{x}" y="{y+4.5}" class="num">{n}</text>')
    # quota
    o.append(f'<defs><marker id="ar4" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>')
    o.append(f'<line x1="{cx+110}" y1="{cy+27}" x2="{cx+110}" y2="{T(P["orecchio_dx"])[1]:.1f}" stroke="{INK}" marker-start="url(#ar4)" marker-end="url(#ar4)"/>')
    o.append(f'<text x="{cx+118}" y="{(cy+27+T(P["orecchio_dx"])[1])/2+4:.1f}" class="sm">lunghezza di lavoro</text>')
    o.append(f'<text x="{cx+118}" y="{(cy+27+T(P["orecchio_dx"])[1])/2+19:.1f}" class="sm">(es. 60 cm, accorciata nel disegno)</text>')
    o.append(f'<text x="60" y="{base-6}" class="sm">piedi appoggiati al tavolo</text>')
    o.append(f'<text x="{cx+16}" y="40" class="sm" fill="{RED}">gancio del supporto</text>')
    o.append('</svg>')
    return "".join(o)

# ---------------------------------------------------------------- pagina
html = open("/home/claude/piano/template.html", encoding="utf-8").read()
for key, fn in {"COVER": svg_cover, "SNODO": svg_snodo, "TIPI": svg_snodi_tipi, "SCHEMA": svg_schema,
                "BILANCINO": svg_bilancino, "SCALA": svg_scala, "FASI": svg_fasi, "PERCORSO": svg_percorso, "MONTAGGIO": svg_montaggio}.items():
    html = html.replace("{{" + key + "}}", fn())
open("/home/claude/piano/piano.html", "w", encoding="utf-8").write(html)
print("ok")
