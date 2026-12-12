#!/usr/bin/env python3
"""Anteprima animata di una scena (GIF), senza hardware: vista dal pubblico e vista dall'alto.
Uso: python3 anteprima.py scene/esempio_gatto_volpe.txt [--fps 10] [--uscita anteprima.gif]"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont
from copione import Copione
from motore import Spettacolo

COLORI = ['#b3261e', '#1f6f8b', '#5a7d2a', '#8a4fb3', '#d98a1f', '#444444', '#c2477a', '#2a8a7a']

def font(n):
    try: return ImageFont.truetype('DejaVuSans.ttf', n)
    except OSError: return ImageFont.load_default()

def disegna(sp, t, W=960, H=640):
    im = Image.new('RGB', (W, H), '#fbf7f1'); d = ImageDraw.Draw(im); F = font(14); FB = font(18)
    _r = d.rectangle; _e = d.ellipse
    def ordina(b): (x0, y0), (x1, y1) = b; return [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]
    d.rectangle = lambda b, **kw: _r(ordina(b), **kw); d.ellipse = lambda b, **kw: _e(ordina(b), **kw)
    # ---- vista dal pubblico: x da -80 a 80 cm, z (cm) da 0 a 140 ----
    ox, oy, k = 40, 470, 4.3          # pixel per cm
    def P(x, z): return (ox + (x + 80) * k, oy - z * k)
    d.rectangle([P(-80, 0), P(80, -3)], fill='#c9a06a')
    d.rectangle([P(-80, 105), P(-50, 0)], fill='#e9dcc8'); d.rectangle([P(50, 105), P(80, 0)], fill='#e9dcc8')
    d.rectangle([P(-50, 105), P(50, 60)], fill='#e9dcc8')
    d.text(P(-78, 103), 'quinta', fill='#8a7a60', font=F); d.text(P(52, 103), 'quinta', fill='#8a7a60', font=F)
    ist = sp.istante(t)
    ordine = sorted(ist, key=lambda n: -sp.attori[n].p.corsia)     # i più lontani prima
    for n in ordine:
        s = ist[n]; a = sp.attori[n]; col = COLORI[(a.p.corsia - 1) * 2 % len(COLORI)] if False else COLORI[list(sp.attori).index(n) % len(COLORI)]
        h = a.tar.get('altezza_mm', 180) / 10; x, z = s['x'], s['z']
        sc = 1.0 - 0.12 * (a.p.corsia - 1)
        cx = x; car = (s['zm'] + 1300) / 10                          # quota del carrello in cm sul palco
        for (ux, uy, uz) in (sp.T['uscita_cavo_sx'], sp.T['uscita_cavo_dx']):
            d.line([P((ux - 800) / 10, 130 + uz / 10), P(cx + (-9 if ux < 800 else 9), car + 4)], fill='#999999', width=1)
        uc = sp.T['uscita_cavo_centrale']
        d.line([P((uc[0] - 800) / 10, 130 + uc[2] / 10), P(cx, car + 6)], fill='#bbbbbb' if s['modo_cavi'] != '3 cavi' else '#999999', width=1)
        d.rectangle([P(cx - 10, car + 5), P(cx + 10, car)], outline=col, width=2)
        for dx in (-4, 4): d.line([P(cx + dx, car), P(x + dx * 0.5, z + h)], fill='#cccccc', width=1)
        # burattino stilizzato
        f = s['fili']
        d.ellipse([P(x - h * 0.09, z + h), P(x + h * 0.09, z + h * 0.82)], fill=col)
        d.line([P(x, z + h * 0.82), P(x, z + h * 0.45)], fill=col, width=max(2, int(4 * sc)))
        for lato, fm in ((-1, 'mano_sx'), (1, 'mano_dx')):
            alza = f[fm]; d.line([P(x, z + h * 0.75), P(x + lato * h * 0.28, z + h * (0.45 + 0.5 * alza))], fill=col, width=2)
        for lato, fg in ((-1, 'ginocchio_sx'), (1, 'ginocchio_dx')):
            g = f[fg]; ginz = z + h * (0.22 + 0.12 * g)
            d.line([P(x, z + h * 0.45), P(x + lato * h * 0.08, ginz)], fill=col, width=2)
            d.line([P(x + lato * h * 0.08, ginz), P(x + lato * h * 0.06, z)], fill=col, width=2)
        d.text(P(x - 6, z - 2), n, fill=col, font=F)
    # ---- vista dall'alto: x orizzontale, y (profondità) verso l'alto ----
    tx, ty, kk = 40, 628, 2.6
    def Q(x, y): return (tx + (x + 80) * k, ty - y * kk)
    d.rectangle([Q(-50, 0), Q(50, 45)], outline='#8a6a40'); d.text(Q(-79, 46), 'vista dall\'alto (palco 45 cm)', fill='#555', font=F)
    for n in ordine:
        s = ist[n]; col = COLORI[list(sp.attori).index(n) % len(COLORI)]
        yp = s['y'] + 4
        d.line([Q(-80, yp), Q(80, yp)], fill=col, width=2)
        d.ellipse([Q(s['x'] - 2, s['y'] + 1.5), Q(s['x'] + 2, s['y'] - 1.5)], fill=col)
    d.text((W - 300, 12), '%s   t = %5.1f s' % (sp.c.nome, t), fill='#222', font=FB)
    y0 = 40
    for n in ist:
        s = ist[n]; col = COLORI[list(sp.attori).index(n) % len(COLORI)]
        d.text((W - 300, y0), '%-10s corsia %d  %s' % (n, sp.attori[n].p.corsia, s['modo_cavi']), fill=col, font=F); y0 += 18
    return im

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('scena'); ap.add_argument('--fps', type=float, default=10)
    ap.add_argument('--uscita'); ap.add_argument('--teatro', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teatro.json'))
    a = ap.parse_args()
    sp = Spettacolo(Copione.da_file(a.scena), a.teatro)
    prob = sp.verifica()
    for p in prob: print('ATTENZIONE:', p)
    fr = [disegna(sp, i / a.fps) for i in range(int(sp.c.fine * a.fps) + 1)]
    out = a.uscita or os.path.splitext(a.scena)[0] + '_anteprima.gif'
    fr[0].save(out, save_all=True, append_images=fr[1:], duration=int(1000 / a.fps), loop=0, optimize=True)
    print('scritta', out, len(fr), 'fotogrammi')
