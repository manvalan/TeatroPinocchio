#!/usr/bin/env python3
"""Programma di prova e taratura del carrello (fase 1).
Uso:  python3 prova_carrello.py [--porta /dev/ttyACM0] [--taratura tarature/pinocchio.json] [--simula]
Cursori: muovono un filo alla volta. Pulsanti: gesti di prova, salvataggio della taratura."""
import argparse, json, time, tkinter as tk
from tkinter import ttk
from protocollo import PonteRadio
import animazioni as A

ap = argparse.ArgumentParser()
ap.add_argument('--porta', default='/dev/ttyACM0')
ap.add_argument('--taratura', default='tarature/pinocchio.json')
ap.add_argument('--simula', action='store_true', help='senza ponte radio: stampa i comandi')
args = ap.parse_args()

tar = json.load(open(args.taratura))
ID = tar['id_carrello']
radio = PonteRadio(args.porta, simula=args.simula)

root = tk.Tk(); root.title('Prova carrello – %s (id %d)' % (tar['personaggio'], ID))
vals = {}           # filo -> IntVar (microsecondi)
for f in A.FILI:
    vals[f] = tk.IntVar(value=tar['canali'][f]['riposo'])

def us_attuali():
    us = [0] * 8
    for f in A.FILI:
        us[tar['canali'][f]['canale']] = vals[f].get()
    return us

def frazione_a_us(f, x):
    c = tar['canali'][f]; return c['riposo'] + (c['tirato'] - c['riposo']) * max(0.0, min(1.0, x))

gesto = {'nome': None, 't0': 0}
def invia():
    if gesto['nome']:
        g = A.GESTI[gesto['nome']]; t = time.time() - gesto['t0']
        v = A.valuta(g, t)
        for f in A.FILI: vals[f].set(int(frazione_a_us(f, v[f])))
        if t > A.durata(g): gesto['nome'] = None
    radio.posizioni(ID, us_attuali())
    st = radio.stato.get(ID)
    if st and time.time() - st['t'] < 2:
        stato_lbl.config(text='pile %.2f V · segnale %d dBm%s' % (st['pile_mv'] / 1000, st['rssi'], ' · PILE SCARICHE' if st['flag'] & 2 else ''))
    else:
        stato_lbl.config(text='carrello non risponde' if not args.simula else 'simulazione')
    root.after(20, invia)          # 50 volte al secondo

frm = ttk.Frame(root, padding=10); frm.pack(fill='both', expand=True)
for r, f in enumerate(A.FILI):
    ttk.Label(frm, text=f, width=14).grid(row=r, column=0, sticky='w')
    tk.Scale(frm, from_=500, to=2500, orient='horizontal', length=420, variable=vals[f], resolution=5).grid(row=r, column=1)
    ttk.Button(frm, text='= riposo', command=lambda f=f: (tar['canali'][f].__setitem__('riposo', vals[f].get()))).grid(row=r, column=2)
    ttk.Button(frm, text='= tirato', command=lambda f=f: (tar['canali'][f].__setitem__('tirato', vals[f].get()))).grid(row=r, column=3)

bar = ttk.Frame(root, padding=10); bar.pack(fill='x')
for nome in A.GESTI:
    ttk.Button(bar, text=nome.replace('_', ' '), command=lambda n=nome: gesto.update(nome=n, t0=time.time())).pack(side='left', padx=2)

def salva():
    json.dump(tar, open(args.taratura, 'w'), indent=2, ensure_ascii=False)
    for f in A.FILI:
        c = tar['canali'][f]
        lo, hi = sorted((c['riposo'], c['tirato']))
        radio.limiti(ID, c['canale'], max(500, lo - 50), min(2500, hi + 50), c['riposo'])
        time.sleep(0.02)
    radio.salva(ID)
    stato_lbl.config(text='taratura salvata nel file e sul carrello')
ttk.Button(bar, text='Salva taratura', command=salva).pack(side='right')
stato_lbl = ttk.Label(root, text='', padding=8); stato_lbl.pack(fill='x')
root.after(200, invia)
root.mainloop()
