"""Disegni quotati del telaio di legno (viste frontale, laterale, dall'alto) in SVG.
Coordinate in mm: x lungo la larghezza (0 = asse del binario sinistro), y in profondita'
(0 = faccia davanti dei montanti), z in alto (0 = piano del palco = faccia superiore della base)."""
P = 45      # montanti e longheroni 45x45
ZT = 1235   # testa dei montanti
ZL = ZT + 45  # faccia superiore longherone = 1280
ZR = ZL + 20  # faccia superiore binario = 1300
DEP = 760   # lunghezza longheroni / binari
COL = dict(legno='#e9cf9f', legno2='#d9b77a', pan='rgba(190,150,100,.18)', ponte='#1f6f8b', stampa='#b3261e', el='#5a7d2a')

class S:
    def __init__(s, x0, x1, y0, y1, scala):
        s.x0, s.x1, s.y0, s.y1, s.k = x0, x1, y0, y1, scala; s.o = []
    def P(s, x, y): return (x - s.x0, s.y1 - y)   # y verso l'alto
    def rect(s, a, b, c, d, fill='none', st='#333', w=1.2, dash=None, op=1):
        X0, Y0 = s.P(min(a, b), max(c, d))
        s.o.append(f'<rect x="{X0:.1f}" y="{Y0:.1f}" width="{abs(b-a):.1f}" height="{abs(d-c):.1f}" fill="{fill}" stroke="{st}" stroke-width="{w}"'
                   + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{op}"' if op != 1 else '') + '/>')
    def line(s, a, c, b, d, st='#333', w=1.2, dash=None):
        X0, Y0 = s.P(a, c); X1, Y1 = s.P(b, d)
        s.o.append(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X1:.1f}" y2="{Y1:.1f}" stroke="{st}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def text(s, x, y, t, size=22, anchor='middle', col='#222', rot=0, bold=False):
        size = size * 1.6
        X, Y = s.P(x, y)
        tr = f' transform="rotate({rot} {X:.1f} {Y:.1f})"' if rot else ''
        s.o.append(f'<text x="{X:.1f}" y="{Y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{col}"{tr}' + (' font-weight="bold"' if bold else '') + f'>{t}</text>')
    def qh(s, a, b, y, t=None, ext=None, size=22):   # quota orizzontale
        if ext is not None:
            s.line(a, ext, a, y - 8 if y < ext else y + 8, st='#888', w=.8); s.line(b, ext, b, y - 8 if y < ext else y + 8, st='#888', w=.8)
        s.line(a, y, b, y, st='#1f6f8b', w=1.2)
        for x, sg in ((a, 1), (b, -1)):
            X, Y = s.P(x, y); s.o.append(f'<path d="M{X:.1f},{Y:.1f} l{sg*16},-6 l0,12 z" fill="#1f6f8b"/>')
        s.text((a + b) / 2, y + 8, t or f'{abs(b-a):.0f}', size, col='#1f6f8b')
    def qv(s, x, a, b, t=None, ext=None, size=22):   # quota verticale
        if ext is not None:
            s.line(ext, a, x + (8 if x > ext else -8), a, st='#888', w=.8); s.line(ext, b, x + (8 if x > ext else -8), b, st='#888', w=.8)
        s.line(x, a, x, b, st='#1f6f8b', w=1.2)
        for y, sg in ((a, -1), (b, 1)):
            X, Y = s.P(x, y); s.o.append(f'<path d="M{X:.1f},{Y:.1f} l-6,{sg*16} l12,0 z" fill="#1f6f8b"/>')
        s.text(x - 8, (a + b) / 2, t or f'{abs(b-a):.0f}', size, col='#1f6f8b', rot=-90)
    def svg(s):
        W, H = s.x1 - s.x0, s.y1 - s.y0
        return (f'<svg viewBox="0 0 {W:.0f} {H:.0f}" style="width:{W*s.k:.1f}mm;height:{H*s.k:.1f}mm" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans">'
                + ''.join(s.o) + '</svg>')

def frontale(k):
    s = S(-260, 1900, -130, 1640, k)
    s.rect(-25, 1625, -18, 0, COL['legno2'])                                   # base
    for x in (0, 1600): s.rect(x - P/2, x + P/2, 0, ZT, COL['legno'])         # montanti
    for x in (0, 1600): s.rect(x - P/2, x + P/2, ZT, ZL, COL['legno2']); s.rect(x - 20, x + 20, ZL, ZR, '#c99a55')
    s.rect(P/2, 1600 - P/2, ZT, ZL, COL['legno'], dash='8 5')                 # traverso alto (dietro al pannello)
    # pannello boccascena con apertura
    s.o.append('<path d="M{a},{b} H{c} V{d} H{a} Z M{e},{f} V{g} H{h} V{f} Z" fill="{fill}" fill-rule="evenodd" stroke="#8a6a40" stroke-width="1.5"/>'.format(
        a=s.P(-25, 0)[0], b=s.P(0, 0)[1], c=s.P(1625, 0)[0], d=s.P(0, 1400)[1], e=s.P(300, 0)[0], f=s.P(0, 0)[1], g=s.P(0, 600)[1], h=s.P(1300, 0)[0], fill=COL['pan']))
    s.text(800, 1000, 'pannello boccascena (multistrato 9 mm)', 20, col='#8a6a40')
    # ponte (tratteggiato)
    s.rect(29.5, 1570.5, ZR + 34, ZR + 54, 'none', COL['ponte'], 1.5, '10 6')
    s.rect(800 - 8, 800 + 8, ZR + 30, ZR + 254, 'none', COL['ponte'], 1.5, '10 6')
    s.rect(-115, -70, ZR - 1, ZR + 41, 'none', COL['ponte'], 1.5, '10 6')
    s.text(800, ZR + 275, 'ponte: listello 40×20 e montante del rinvio centrale', 17, col=COL['ponte'])
    s.text(-92, ZR + 60, 'motore', 13, col=COL['ponte'])
    s.rect(1622.5, 1752.5, ZL - 20, ZL, COL['el'], op=.5)                    # mensola catene
    s.text(1760, ZL + 30, 'mensola', 14, 'start', COL['el']); s.text(1760, ZL - 30, 'catene', 14, 'start', COL['el'])
    # burattino
    s.rect(780, 820, 0, 180, 'none', '#999', 1, '4 4'); s.line(790, 180, 790, 780, '#bbb', .8, '3 5'); s.line(810, 180, 810, 780, '#bbb', .8, '3 5')
    s.text(800, 200, 'burattino', 16, col='#888')
    s.qh(0, 1600, -60, 'interasse binari 1600', ext=0)
    s.qh(-25, 1625, -110, 'base 1650', ext=-18)
    s.qh(300, 1300, 640, 'boccascena 1000', ext=600)
    s.qh(0, 300, 470, 'quinta 300'); s.qh(1300, 1600, 470, 'quinta 300')
    s.qv(-160, 0, ZR, 'binari 1300 sopra il palco', ext=-25)
    s.qv(240, 0, 600, '600', ext=300)
    s.qv(-230, 0, 1400, 'pannello 1400', ext=-25)
    return s.svg()

def laterale(k):
    s = S(-330, 1050, -130, 1640, k)
    s.rect(-10, 780, -18, 0, COL['legno2'])
    for y in (0, DEP - P): s.rect(y, y + P, 0, ZT, COL['legno'])
    s.rect(0, DEP, ZT, ZL, COL['legno2']); s.rect(0, DEP, ZL, ZR, '#c99a55')
    s.rect(30, 630, ZR, ZR + 10, '#f0c8c0', COL['stampa'], 1)                      # cremagliere
    for y in (30, 230, 430): s.line(y, ZR, y, ZR + 10, COL['stampa'], 1)
    for y in (22, 660): s.rect(y, y + 8, ZL - 5, ZR + 25, COL['stampa'])           # battute
    s.rect(-9, 0, 0, 1400, '#d8c3a0')                                              # pannello
    s.rect(495, 499, 0, 650, '#bba57f')                                            # fondale
    for i, yc in enumerate((140, 240, 340, 440)):
        s.rect(yc - 45, yc + 45, ZR - 14, ZR + 50, 'none', COL['ponte'], 1.3, '8 5'); s.text(yc, ZR + 62, f'{i+1}', 17, col=COL['ponte'])
    s.rect(DEP, DEP + 180, 700, 718, COL['el'], op=.6); s.text(DEP + 90, 745, 'mensola', 14, col=COL['el'])
    s.text(DEP + 90, 650, 'elettronica', 14, col=COL['el'])
    s.text(270, 320, 'palco', 18, col='#555'); s.line(45, 300, 495, 300, '#aaa', 1, '6 6')
    s.text(605, 420, 'retro-', 16, col='#555'); s.text(605, 380, 'scena', 16, col='#555')
    s.text(497, 700, 'fondale', 15, col='#7a6a4f')
    s.text(330, ZR + 120, 'ponti 1-4 · cremagliere 3 × 200 accostate', 15, col=COL['stampa'])
    s.text(-15, ZR + 40, 'battuta', 13, 'end', COL['stampa']); s.text(690, ZR + 40, 'battuta', 13, 'start', COL['stampa'])
    s.qh(0, DEP, -60, 'longherone e binario 760', ext=0)
    s.qh(45, 495, -110, 'palco 450', ext=0)
    s.qh(30, 630, ZR + 200, '600', ext=ZR + 10)
    s.qv(-60, 0, ZT, 'montante 1235', ext=-9)
    s.qv(-150, 0, ZR, '1300', ext=-9)
    s.qv(470, 0, 650, '650', ext=495)
    s.text(-20, 1050, '← pubblico', 18, 'end', '#555')
    return s.svg()

def pianta(k):
    s = S(-260, 1900, -120, 1000, k)
    s.rect(-25, 1625, -10, 780, COL['legno2'], op=.35)
    for x in (0, 1600):
        s.rect(x - P/2, x + P/2, 0, DEP, COL['legno'])
        s.rect(x - 20, x + 20, 0, DEP, '#c99a55')
        s.rect(x + (4 if x == 0 else -16), x + (16 if x == 0 else -4), 30, 630, '#f0c8c0', COL['stampa'], .8)
        for y in (22, 660): s.rect(x - 30, x - 22, y, y + 8, COL['stampa']) if x == 0 else s.rect(x + 22, x + 30, y, y + 8, COL['stampa'])
    for y in (0, DEP - P): s.rect(P/2, 1600 - P/2, y, y + P, COL['legno'])
    s.rect(-25, 1625, -9, 0, '#d8c3a0'); s.rect(P/2, 1600 - P/2, 495, 499, '#bba57f')
    s.rect(1622.5, 1752.5, 0, DEP, COL['el'], op=.35)
    for i in range(4): s.line(1640 + 28 * i, 40, 1640 + 28 * i, 720, COL['el'], 1, '6 4')
    # un ponte
    yc = 300
    s.rect(-24.5, 27, yc - 45, yc + 45, 'none', COL['ponte'], 1.5); s.rect(1600 - 27, 1624.5, yc - 45, yc + 45, 'none', COL['ponte'], 1.5)
    s.rect(29.5, 1570.5, yc - 20, yc + 20, 'none', COL['ponte'], 1.5, '10 6')
    s.rect(-115, -70, yc - 21, yc + 21, 'none', COL['ponte'], 1.5)
    s.line(-70, yc, 1615, yc, COL['ponte'], .8, '2 4')
    s.text(800, yc + 30, 'ponte: listello 1541, tondino Ø8 circa 1665', 15, col=COL['ponte'])
    s.text(-92, yc + 40, 'motore', 13, col=COL['ponte'])
    s.text(1688, 790, '4 catene', 12, col=COL['el']); s.text(800, 520, 'fondale', 18, col='#7a6a4f')
    s.text(800, 12, 'traverso davanti', 14, col='#7a5a30'); s.text(800, DEP - 33, 'traverso dietro', 14, col='#7a5a30')
    s.text(800, 140, 'palco', 26, col='#555'); s.text(800, -60, 'pubblico ↓', 20, col='#555')
    s.qh(P/2, 1600 - P/2, 900, 'traversi 1555', ext=DEP)
    s.qv(-180, 0, DEP, '760', ext=-25)
    s.qv(1830, 30, 630, 'cremagliere 600', ext=1625)
    return s.svg()
