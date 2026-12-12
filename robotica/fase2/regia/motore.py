"""Motore della regia: dal copione alle posizioni di ponti, cavi e fili, istante per istante.
Non parla con l'hardware: regia.py usa questo modulo e manda i comandi alla radio."""
import json, math, os
import animazioni as A
from cinematica import Corsia

PASSO = 0.02   # 50 Hz

def morbido(k):
    k = min(1.0, max(0.0, k)); return 0.5 - 0.5 * math.cos(math.pi * k)

class Attore:
    """Un personaggio del copione col suo ponte e la sua taratura."""
    def __init__(self, p, sp):
        self.p, self.sp = p, sp
        tf = p.taratura_file if os.path.isabs(p.taratura_file) else os.path.join(sp.cartella_regia, p.taratura_file)
        with open(tf, encoding='utf-8') as f:
            self.tar = json.load(f)
        T = sp.T
        self.id_ponte = T['ponti'][str(p.corsia)]['id']
        self.zero = T['zero_ponti_mm'][str(p.corsia)]
        h = self.tar.get('altezza_mm', 180)
        self.z_piedi = -(T['altezza_binari_sul_palco'] - T['lunghezza_fili']) + h
        cx, cdy, cz = sp.cor.culla(p.nome)
        self.culla_cm = ((cx - 800) / 10.0, None, (cz - self.z_piedi) / 10.0)   # carrello appoggiato nella culla

    def posizione(self, t):
        """(x, y, z) in cm del copione e modo di camminare al tempo t."""
        x, y, z = self.inizio()
        cur = {'x': x, 'y': y, 'z': z}; modo, kmossa, riga = None, 0, None
        for (t0, t1, part, dest, md, r) in self.p.mosse:
            if t < t0: break
            if part: cur.update(part)
            if 'salto' in dest:
                if t < t1:
                    k = (t - t0) / (t1 - t0)
                    return cur['x'], cur['y'], cur['z'] + dest['salto'] * math.sin(math.pi * k), 'salto', k, r
                continue
            if t < t1:
                k = (t - t0) / (t1 - t0); e = morbido(k)
                pos = {a: cur[a] + (dest.get(a, cur[a]) - cur[a]) * e for a in 'xyz'}
                passi = max(1.0, round(abs(dest.get('x', cur['x']) - cur['x']) / 12.0))   # un passo ogni 12 cm circa
                if md == 'camminando': pos['z'] += 0.6 * abs(math.sin(math.pi * passi * k))
                if md == 'saltellando': pos['z'] += 3.0 * abs(math.sin(math.pi * passi * k))
                return pos['x'], pos['y'], pos['z'], md, (t - t0), r
            cur.update({a: dest[a] for a in 'xyz' if a in dest})
        return cur['x'], cur['y'], cur['z'], None, 0, riga

    def inizio(self):
        x, y, z = self.p.inizio if self.p.inizio else self.culla_cm
        return x, (self.y_minima() if y is None else y), z

    def y_minima(self):
        T = self.sp.T
        return (T['offset_palco_mm'] + self.zero - 40) / 10.0

    def fili(self, t, modo=None, t_mossa=0.0):
        """Quanto è tirato ogni filo (0..1) al tempo t."""
        base = {f: 0.0 for f in A.FILI}; prima = dict(base); t_posa = -1
        for (tp, vals, r) in self.p.pose:
            if tp > t: break
            prima = dict(base); base = {f: vals.get(f, 0.0) for f in A.FILI}; t_posa = tp
        if t_posa >= 0 and t - t_posa < 0.4:
            k = morbido((t - t_posa) / 0.4); base = {f: prima[f] + (base[f] - prima[f]) * k for f in A.FILI}
        out = dict(base)
        attivi = []
        if modo in ('camminando', 'saltellando'):
            g = A.GESTI['cammina_sul_posto']; attivi.append(A.valuta(g, t_mossa % A.durata(g)))
        for (tg, nome, volte, r) in self.p.gesti:
            g = A.GESTI[nome]; d = A.durata(g) * volte
            if tg <= t < tg + d:
                attivi.append(A.valuta(g, (t - tg) % A.durata(g)))
        for v in attivi:
            for f in A.FILI: out[f] = max(out[f], v[f])
        return out

    def microsecondi(self, fili):
        us = [0] * 8
        for f, c in self.tar['canali'].items():
            us[c['canale']] = c['riposo'] + (c['tirato'] - c['riposo']) * fili.get(f, 0.0)
        return us

    def comando(self, t):
        """Tutto quello che serve a ponte e carrello al tempo t."""
        x, y, z, modo, tm, riga = self.posizione(t)
        cor = self.sp.cor
        xm = 800 + 10 * x; zm = self.z_piedi + 10 * z
        L, modo_cavi, dy = cor.comando(xm, zm)
        y_ponte = 10 * y - self.sp.T['offset_palco_mm'] - self.zero - dy
        f = self.fili(t, modo, tm)
        return dict(x=x, y=y, z=z, xm=xm, zm=zm, L=L, modo_cavi=modo_cavi, dy=dy, y_ponte=y_ponte,
                    y_assoluta=self.zero + y_ponte, fili=f, us=self.microsecondi(f), riga=riga)

class Spettacolo:
    def __init__(self, copione, teatro='teatro.json'):
        self.cartella_regia = os.path.dirname(os.path.abspath(teatro))
        self.cor = Corsia(teatro); self.T = self.cor.t
        self.c = copione
        self.attori = {n: Attore(p, self) for n, p in copione.personaggi.items()}

    def istante(self, t):
        return {n: a.comando(t) for n, a in self.attori.items()}

    def verifica(self):
        """Prova a secco di tutta la scena a 50 Hz. Restituisce l'elenco dei problemi (vuoto = tutto ok)."""
        T = self.T; prob = {}; prec = None
        vmax_cavo = 0.9 * 400; vmax_ponte = 0.9 * 200
        n = int(self.c.fine / PASSO) + 1
        for i in range(n):
            t = i * PASSO; ist = self.istante(t)
            for nome, s in ist.items():
                a = self.attori[nome]; riga = s['riga'] or a.p.riga
                def segnala(chiave, testo):
                    prob.setdefault((nome, chiave), 't=%.2f s, riga %s: %s %s' % (t, riga, nome, testo))
                if not T['limiti']['x'][0] - 1 <= s['xm'] <= T['limiti']['x'][1] + 1:
                    segnala('x', 'esce dai lati (x=%.0f cm, limite ±%.0f)' % (s['x'], (T['limiti']['x'][1] - 800) / 10))
                if not T['limiti']['z'][0] - 1 <= s['zm'] <= T['limiti']['z'][1] + 1:
                    segnala('z', 'troppo in alto o in basso (z=%.0f cm)' % s['z'])
                if s['y_ponte'] < -1:
                    segnala('y0', 'troppo avanti per la corsia %d (y minima %.0f cm)' % (a.p.corsia, a.y_minima()))
                if s['y_assoluta'] > T['y_assoluta_max'] + 1:
                    segnala('y1', 'troppo indietro (oltre il fondale della corsia)')
                if prec:
                    q = prec[nome]
                    vc = max(abs(l1 - l0) for l0, l1 in zip(q['L'], s['L'])) / PASSO
                    vp = abs(s['y_ponte'] - q['y_ponte']) / PASSO
                    if vc > vmax_cavo: segnala('vc', 'troppo veloce: un cavo dovrebbe correre a %.0f mm/s (max %.0f)' % (vc, vmax_cavo))
                    if vp > vmax_ponte: segnala('vp', 'troppo veloce in profondità: il ponte dovrebbe correre a %.0f mm/s (max %.0f)' % (vp, vmax_ponte))
            per_corsia = sorted((self.attori[nm].p.corsia, s['y_assoluta'], nm) for nm, s in ist.items())
            for (c0, y0, n0), (c1, y1, n1) in zip(per_corsia, per_corsia[1:]):
                if y1 - y0 < T['distanza_minima_ponti'] - 0.5:
                    prob.setdefault(('ponti', n0, n1), 't=%.2f s: i ponti di %s (corsia %d) e %s (corsia %d) si avvicinano troppo (%.0f mm, minimo %d). Porta %s più avanti o %s più indietro.'
                                    % (t, n0, c0, n1, c1, y1 - y0, T['distanza_minima_ponti'], n0, n1))
            prec = ist
        return sorted(prob.values(), key=lambda s: float(s.split('s')[0][2:].replace(',', '.')) if s.startswith('t=') else 0)
