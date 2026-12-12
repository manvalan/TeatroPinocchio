#!/usr/bin/env python3
"""Programma di prova della fase 2: un ponte corsia con il suo carrello.
Uso: python3 prova_ponte.py [--porta /dev/ttyACM0] [--ponte 1] [--taratura tarature/pinocchio.json] [--simula]
Procedura: 1) Accendi motori  2) Homing ponte  3) carrello nella culla, cavo centrale appena teso -> Azzera
4) muovi i cursori o lancia la passeggiata."""
import argparse, json, math, time, tkinter as tk
from tkinter import ttk
from protocollo import PonteRadio
from cinematica import Corsia
import animazioni as A

ap = argparse.ArgumentParser()
ap.add_argument('--porta', default='/dev/ttyACM0')
ap.add_argument('--ponte', default='1')
ap.add_argument('--teatro', default='teatro.json')
ap.add_argument('--taratura', default='tarature/pinocchio.json')
ap.add_argument('--simula', action='store_true')
args = ap.parse_args()

cor = Corsia(args.teatro); T = cor.t
ID = T['ponti'][args.ponte]['id']
tar = json.load(open(args.taratura)); IDC = tar['id_carrello']
import os; NOME = os.path.splitext(os.path.basename(args.taratura))[0]
radio = PonteRadio(args.porta, simula=args.simula)
VMAX = T['velocita_max_mm_s']

cx, cdy, cz = cor.culla(NOME)
stato = dict(x=cx, z=cz, yp=0.0, azzerato=False, demo=None, t0=0)
root = tk.Tk(); root.title('Prova ponte %s (id %d) – carrello %s' % (args.ponte, ID, tar['personaggio']))
vx = tk.DoubleVar(value=cx); vz = tk.DoubleVar(value=cz); vf = tk.DoubleVar(value=0.5); vy = tk.DoubleVar(value=0)
f = ttk.Frame(root, padding=10); f.pack(fill='both')
for r, (lab, var, a, b) in enumerate([('destra/sinistra x (mm)', vx, T['limiti']['x'][0], T['limiti']['x'][1]),
                                      ('altezza z (mm)', vz, T['limiti']['z'][0], T['limiti']['z'][1]),
                                      ('profondità nella corsia (0 davanti, 1 dietro)', vf, 0, 1),
                                      ('posizione del ponte (mm dal finecorsa)', vy, 0, T['corsa_ponte'])]):
    ttk.Label(f, text=lab).grid(row=r, column=0, sticky='w')
    tk.Scale(f, from_=a, to=b, orient='horizontal', length=480, variable=var, resolution=0.01 if b == 1 else 1).grid(row=r, column=1)
info = ttk.Label(root, text='', padding=6, font=('TkFixedFont', 10)); info.pack(fill='x')

def verso(attuale, obiettivo, vmax, dt):
    d = obiettivo - attuale; m = vmax * dt
    return obiettivo if abs(d) <= m else attuale + math.copysign(m, d)

def gesto_us(nome, t):
    v = A.valuta(A.GESTI[nome], t % A.durata(A.GESTI[nome]))
    us = [0] * 8
    for fl in A.FILI:
        c = tar['canali'][fl]; us[c['canale']] = c['riposo'] + (c['tirato'] - c['riposo']) * v[fl]
    return us

def ciclo():
    dt = 0.02
    if stato['demo']:
        t = time.time() - stato['t0']
        # passeggiata: da sinistra a destra e ritorno in 16 s, il ponte avanza e torna indietro
        vx.set(300 + 500 * (1 - math.cos(2 * math.pi * t / 16)))
        vy.set(T['corsa_ponte'] / 2 * (1 - math.cos(2 * math.pi * t / 16)) * 0.5)
        radio.posizioni(IDC, gesto_us('cammina_sul_posto', t))
        if t > 16: stato['demo'] = None; radio.posizioni(IDC, gesto_us('riposo', 0))
    stato['x'] = verso(stato['x'], vx.get(), VMAX, dt)
    stato['z'] = verso(stato['z'], vz.get(), VMAX, dt)
    stato['yp'] = verso(stato['yp'], vy.get(), VMAX / 2, dt)
    L, modo, dy = cor.comando(stato['x'], stato['z'], vf.get())
    Tn = cor.tensioni(stato['x'], dy, stato['z'])
    if stato['azzerato']:
        radio.ponte(ID, L[0], L[1], L[2], stato['yp'])
    st = radio.stato.get(ID)
    flag = st['flag'] if st and time.time() - st['t'] < 2 else None
    fl = 'ponte non risponde' if flag is None else ' '.join(n for b, n in ((4, 'EMERGENZA'), (8, 'azzerato'), (16, 'homing ok'), (32, 'INCEPPATO'), (64, 'motori accesi')) if flag & b)
    info.config(text='%s  dy=%.0f  cavi sx/dx/centr = %.0f / %.0f / %.0f mm  tensioni %s N\n%s' %
                (modo, dy, L[0], L[1], L[2], ' / '.join('%.2f' % t for t in Tn), fl if not args.simula else 'simulazione'))
    root.after(20, ciclo)

def azzera():
    x, dy, z = cor.culla(NOME)
    L, modo, dy = cor.comando(x, z)
    L[2] -= 20.0                     # in culla il cavo centrale e' stato teso a mano: lunghezza geometrica
    radio.azzera_ponte(ID, L[0], L[1], L[2], stato['yp'])
    stato.update(x=x, z=z, azzerato=True); vx.set(x); vz.set(z)

b = ttk.Frame(root, padding=8); b.pack(fill='x')
ttk.Button(b, text='Accendi motori', command=lambda: radio.abilita_ponte(ID, True)).pack(side='left')
ttk.Button(b, text='Spegni motori', command=lambda: radio.abilita_ponte(ID, False)).pack(side='left')
ttk.Button(b, text='Homing ponte', command=lambda: radio.homing_ponte(ID)).pack(side='left')
ttk.Button(b, text='Azzera (carrello nella culla)', command=azzera).pack(side='left')
ttk.Button(b, text='Passeggiata', command=lambda: stato.update(demo='passeggiata', t0=time.time())).pack(side='left')
ttk.Button(b, text='Torna alla culla', command=lambda: (vx.set(cx), vz.set(cz), vf.set(0.5))).pack(side='left')
root.after(200, ciclo)
root.mainloop()
