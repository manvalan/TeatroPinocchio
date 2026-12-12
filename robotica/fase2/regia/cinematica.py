"""Cinematica dei 3 cavi di un ponte corsia.
Posizione del carrello: x lungo il ponte, dy = scostamento in profondita' rispetto al piano del
ponte (negativo = verso il fondo), z = altezza (negativa = sotto i binari)."""
import json, math
import numpy as np

class Corsia:
    def __init__(self, teatro='teatro.json'):
        self.t = json.load(open(teatro)) if isinstance(teatro, str) else teatro
        t = self.t
        self.uscite = [np.array(t['uscita_cavo_sx'], float), np.array(t['uscita_cavo_dx'], float), np.array(t['uscita_cavo_centrale'], float)]
        self.agganci = [np.array(t['aggancio_sx'], float), np.array(t['aggancio_dx'], float), np.array(t['aggancio_centrale'], float)]
        self.peso = t['peso_carrello_g'] / 1000 * 9.81

    def vettori(self, x, dy, z, y_ponte=0.0):
        c = np.array([x, dy, z], float)
        out = []
        for a, p in zip(self.uscite, self.agganci):
            v = a - (c + p)          # dal punto di aggancio al punto di uscita del cavo
            out.append(v)
        return out

    def lunghezze(self, x, dy, z):
        """Lunghezze libere dei 3 cavi (mm). La parte fissa fino al tamburo si toglie con l'azzeramento."""
        return [float(np.linalg.norm(v)) for v in self.vettori(x, dy, z)]

    def tensioni(self, x, dy, z):
        """Tensioni (N) che tengono il carrello in equilibrio: tutte devono essere positive."""
        U = np.array([v / np.linalg.norm(v) for v in self.vettori(x, dy, z)]).T
        try:
            return list(np.linalg.solve(U, np.array([0, 0, self.peso])))
        except np.linalg.LinAlgError:
            return [float('nan')] * 3

    def controlla(self, x, dy, z):
        """Restituisce (ok, messaggio)."""
        L = self.t['limiti']
        if not (L['x'][0] <= x <= L['x'][1]): return False, 'x fuori dai limiti'
        if not (L['z'][0] <= z <= L['z'][1]): return False, 'altezza fuori dai limiti'
        T = self.tensioni(x, dy, z)
        tmin = self.t['tensione_minima_frazione'] * self.peso
        nomi = ['sx', 'dx', 'centrale']
        for n, v in zip(nomi, T):
            if not (v >= tmin): return False, 'cavo %s troppo lento (%.2f N)' % (n, v)
        return True, 'ok'

    def intervallo_dy(self, x, z, passo=1.0):
        """Profondita' raggiungibili (dy min, dy max) con tutti i cavi tesi, oppure None.
        Calcolo vettoriale su tutte le dy insieme (veloce: serve 50 volte al secondo per ogni corsia)."""
        tmin = self.t['tensione_minima_frazione'] * self.peso
        dys = np.arange(-90, 10, passo)
        C = np.stack([np.full_like(dys, x), dys, np.full_like(dys, z)], axis=1)          # (n, 3)
        V = np.stack([a[None, :] - (C + p[None, :]) for a, p in zip(self.uscite, self.agganci)], axis=2)   # (n, 3, 3) colonne = cavi
        V = V / np.linalg.norm(V, axis=1, keepdims=True)
        b = np.broadcast_to(np.array([0.0, 0.0, self.peso]), (len(dys), 3))[..., None]
        try:
            Tn = np.linalg.solve(V, b)[..., 0]
        except np.linalg.LinAlgError:
            return None
        ok = dys[np.all(Tn >= tmin, axis=1)]
        return (float(ok.min()), float(ok.max())) if len(ok) else None

    def dy_consigliato(self, x, z, frazione=0.5):
        """Profondita' dentro l'intervallo raggiungibile: 0 = piu' avanti possibile, 1 = piu' indietro."""
        r = self.intervallo_dy(x, z)
        if r is None: return None
        return r[1] + (r[0] - r[1]) * frazione

    def comando(self, x, z, frazione_dy=0.5, allentamento=20.0):
        """Lunghezze da mandare al ponte per portare il carrello in (x, z).
        In scena (3 cavi tesi) la profondita' e' scelta dentro l'intervallo raggiungibile con
        'frazione_dy' (0 = davanti, 1 = indietro). Nelle quinte, dove il cavo centrale non puo'
        restare teso, il carrello pende dai 2 cavi portanti (dy = piano dei cavi) e il cavo
        centrale viene lasciato appena lento. Fra le due zone (fascia 'x_3cavi' +- 'fascia_passaggio')
        si passa con gradualita', senza scatti dei cavi. Restituisce (lunghezze, modo, dy)."""
        dy_q = self.uscite[0][1] - self.agganci[0][1]
        a, b = self.t.get('x_3cavi', [250, 1350]); f = self.t.get('fascia_passaggio', 100)
        w = min(1.0, max(0.0, min((x - (a - f)) / f, ((b + f) - x) / f)))
        w = 0.5 - 0.5 * math.cos(math.pi * w)
        r = self.intervallo_dy(x, z) if w > 0 else None
        dy3 = r[1] + (r[0] - r[1]) * frazione_dy if r is not None else dy_q
        dy = dy_q + (dy3 - dy_q) * w
        L = self.lunghezze(x, dy, z)
        L[2] += allentamento * (1 - w)
        modo = '3 cavi' if w >= 1 and r is not None else ('2 cavi (quinta)' if w <= 0 else 'passaggio')
        return L, modo, float(dy)

    def lato_culla(self, nome=None):
        """'sinistra' per il primo personaggio del ponte, 'destra' per il secondo."""
        for c, nomi in self.t.get('personaggi_per_ponte', {}).items():
            if nome in nomi: return 'sinistra' if nomi.index(nome) == 0 else 'destra'
        return 'sinistra'

    def culla(self, nome=None):
        """Posizione (x, dy, z) della culla in cui parcheggia il personaggio 'nome'."""
        if 'culle' in self.t:
            c = self.t['culle'][self.lato_culla(nome)]
        else:
            c = self.t['culla']
        return c['x'], c['dy'], c['z']

def y_assolute(y_ponti, teatro='teatro.json'):
    """y di ogni ponte (dal proprio homing) -> distanza dalla battuta davanti."""
    with open(teatro) as f:
        z = json.load(f)['zero_ponti_mm']
    return {n: z[str(n)] + y for n, y in y_ponti.items()}

def distanze_ponti_ok(y_ponti, minima, teatro='teatro.json'):
    """I ponti (dict numero -> y dal proprio homing) devono restare in ordine 1,2,3,4
    e distanti almeno 'minima' mm fra un ponte e il successivo."""
    ya = y_assolute(y_ponti, teatro)
    nums = sorted(ya)
    return all(ya[b] - ya[a] >= minima for a, b in zip(nums, nums[1:]))

if __name__ == '__main__':
    c = Corsia()
    print('profondita raggiungibile (dy, mm) al variare di x, per due altezze:')
    for x in (150, 200, 400, 600, 800, 1000, 1200, 1400, 1450):
        print('x=%4d' % x, '  '.join('z=%d: %s' % (z, c.intervallo_dy(x, z)) for z in (-650, -450)))
    x, dy, z = c.culla(); print('culla', c.comando(x, z))
    for x in (160, 250, 300, 350, 800, 1300, 1440):
        L, modo, dy = c.comando(x, -550); print(x, modo, round(dy, 1), [round(l) for l in L])
