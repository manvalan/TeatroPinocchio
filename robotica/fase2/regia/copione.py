"""Lettura del copione di una scena (file di testo leggibile anche da chi non programma).

Unità del copione, pensate per chi guarda il teatrino dal pubblico:
  x = cm dal centro della boccascena (negativo = sinistra del pubblico; ±50 = bordi, ±65 = in quinta)
  y = cm di profondità dal bordo del palco (0 = davanti, 45 = fondale)
  z = cm dei piedi sopra il palco (0 = piedi a terra, 20 = salto)

Esempio di righe:
  personaggio pinocchio          (usa il suo ponte, da teatro.json)
  personaggio fata corsia=3      (in questa scena va sul ponte 3)
  0.0  pinocchio  va x=-20 y=10 z=0 in 3 s camminando
  3.0  pinocchio  gesto saluta
  3.0  pinocchio  gesto no volte=2
  4.5  pinocchio  salta alto=15
  5.0  pinocchio  fili mano_dx=0.5 testa_sx=0.3      (posa: resta così)
  6.0  audio buongiorno.mp3
  9.0  pinocchio  esce a destra in 3 s
  12   fine
Tutto quello che segue # è un commento."""
import json, math, os, re
import animazioni as A

class ErroreCopione(Exception):
    pass

def _kv(parole):
    d, resto = {}, []
    for p in parole:
        if '=' in p:
            k, v = p.split('=', 1); d[k.lower()] = v
        else:
            resto.append(p.lower())
    return d, resto

def _num(s, riga, cosa):
    try:
        return float(s.replace(',', '.'))
    except ValueError:
        raise ErroreCopione('riga %d: %s non è un numero: %r' % (riga, cosa, s))

class Personaggio:
    def __init__(self, nome, corsia, taratura, riga):
        self.nome, self.corsia, self.riga = nome, corsia, riga
        self.taratura_file = taratura
        self.mosse = []        # (t0, t1, partenza, arrivo, modo, riga)  partenza None = dalla posizione attuale
        self.gesti = []        # (t0, nome, volte, riga)
        self.pose = []         # (t, {filo: valore}, riga)
        self.inizio = None     # posizione iniziale (x, y, z) in cm; None = culla

class Copione:
    def __init__(self, testo, nome='scena', cartella='.', teatro=None):
        self.nome, self.cartella = nome, cartella
        if teatro is None:
            teatro = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teatro.json')
        with open(teatro, encoding='utf-8') as f:
            self.ponte_di = {n: int(c) for c, nomi in json.load(f).get('personaggi_per_ponte', {}).items() for n in nomi}
        self.personaggi, self.audio, self.fine = {}, [], None
        for n, r in enumerate(testo.splitlines(), 1):
            r = r.split('#', 1)[0]
            r = re.sub(r'\(.*?\)', ' ', r).strip()
            if r:
                self._riga(n, r.split())
        if not self.personaggi:
            raise ErroreCopione('nessun personaggio dichiarato')
        per_corsia = {}
        for p in self.personaggi.values():
            per_corsia.setdefault(p.corsia, []).append(p.nome)
        for c, nomi in per_corsia.items():
            if len(nomi) > 1:
                liberi = [str(k) for k in range(1, 5) if k not in per_corsia]
                raise ErroreCopione('%s sono tutti e due sul ponte %d, ma in scena ne va uno per ponte. Sposta %s su un ponte libero scrivendo corsia=%s nella riga "personaggio".'
                                    % (' e '.join(nomi), c, nomi[-1], '/'.join(liberi) if liberi else '?'))
        for p in self.personaggi.values():
            p.mosse.sort(key=lambda m: m[0]); p.gesti.sort(key=lambda g: g[0]); p.pose.sort(key=lambda q: q[0])
            for a, b in zip(p.mosse, p.mosse[1:]):
                if b[0] < a[1] - 1e-6:
                    raise ErroreCopione('riga %d: %s inizia un movimento prima di finire quello della riga %d' % (b[5], p.nome, a[5]))
        ultimo = max([m[1] for p in self.personaggi.values() for m in p.mosse] +
                     [g[0] + g[2] * A.durata(A.GESTI[g[1]]) for p in self.personaggi.values() for g in p.gesti] + [0])
        if self.fine is None:
            self.fine = ultimo + 1.0

    @classmethod
    def da_file(cls, percorso, teatro=None):
        with open(percorso, encoding='utf-8') as f:
            return cls(f.read(), os.path.splitext(os.path.basename(percorso))[0], os.path.dirname(os.path.abspath(percorso)), teatro)

    def _riga(self, n, w):
        if w[0].lower() == 'personaggio':
            kv, resto = _kv(w[2:])
            nome = w[1].lower()
            if 'corsia' in kv:
                c = int(kv['corsia'])
            elif nome in self.ponte_di:
                c = self.ponte_di[nome]          # il suo ponte (teatro.json, personaggi_per_ponte)
            else:
                raise ErroreCopione('riga %d: %s non ha un ponte assegnato: scrivi corsia=1..4' % (n, nome))
            if not 1 <= c <= 4:
                raise ErroreCopione('riga %d: la corsia va da 1 a 4' % n)
            self.personaggi[nome] = Personaggio(nome, c, kv.get('taratura', 'tarature/%s.json' % nome), n)
            if 'x' in kv or 'y' in kv or 'z' in kv:
                self.personaggi[nome].inizio = (_num(kv.get('x', '-65'), n, 'x'), _num(kv.get('y', '0'), n, 'y'), _num(kv.get('z', '0'), n, 'z'))
            return
        t = _num(w[0], n, 'il tempo')
        if len(w) < 2:
            raise ErroreCopione('riga %d: dopo il tempo manca il comando' % n)
        if w[1].lower() == 'fine':
            self.fine = t; return
        if w[1].lower() == 'audio':
            if len(w) < 3: raise ErroreCopione('riga %d: audio senza nome del file' % n)
            self.audio.append((t, ' '.join(w[2:]).strip('"'), n)); return
        nome = w[1].lower()
        if nome not in self.personaggi:
            raise ErroreCopione('riga %d: %s non è dichiarato (manca la riga "personaggio %s corsia=...")' % (n, nome, nome))
        p = self.personaggi[nome]
        if len(w) < 3:
            raise ErroreCopione('riga %d: cosa deve fare %s?' % (n, nome))
        cmd = w[2].lower(); kv, resto = _kv(w[3:])
        durata = 0.0
        if 'in' in resto:
            i = resto.index('in')
            if i + 1 < len(resto): durata = _num(resto[i + 1], n, 'la durata')
        modo = 'camminando' if 'camminando' in resto else ('saltellando' if 'saltellando' in resto else 'scivolando')
        if cmd == 'va':
            if not kv: raise ErroreCopione('riga %d: "va" vuole almeno una di x=, y=, z=' % n)
            dest = {k: _num(v, n, k) for k, v in kv.items() if k in ('x', 'y', 'z')}
            p.mosse.append((t, t + max(durata, 0.05), None, dest, modo, n))
        elif cmd in ('entra', 'esce'):
            lato = 'sinistra' if 'sinistra' in resto else ('destra' if 'destra' in resto else None)
            if not lato: raise ErroreCopione('riga %d: %s da sinistra o da destra?' % (n, cmd))
            xq = -65.0 if lato == 'sinistra' else 65.0
            if cmd == 'entra':
                if p.inizio is None and not p.mosse:
                    p.inizio = (xq, None, 0.0)        # parte già nella quinta da cui entra
                xa = _num(kv['x'], n, 'x') if 'x' in kv else xq * 0.45
                p.mosse.append((t, t + (durata or 3.0), {'x': xq}, {'x': xa, 'z': 0.0}, 'camminando' if modo == 'scivolando' else modo, n))
            else:
                p.mosse.append((t, t + (durata or 3.0), None, {'x': xq, 'z': 0.0}, 'camminando' if modo == 'scivolando' else modo, n))
        elif cmd == 'salta':
            alto = _num(kv.get('alto', '15'), n, 'alto')
            p.mosse.append((t, t + (durata or max(0.8, alto * 10 * math.pi / 330.0)), None, {'salto': alto}, 'salto', n))   # durata minima per non superare i 330 mm/s dei cavi
        elif cmd == 'gesto':
            if not resto or resto[0] not in A.GESTI:
                raise ErroreCopione('riga %d: gesto sconosciuto. Gesti: %s' % (n, ', '.join(sorted(A.GESTI))))
            p.gesti.append((t, resto[0], int(_num(kv.get('volte', '1'), n, 'volte')), n))
        elif cmd == 'fili':
            vals = {}
            for k, v in kv.items():
                if k not in A.FILI: raise ErroreCopione('riga %d: filo sconosciuto %r. Fili: %s' % (n, k, ', '.join(A.FILI)))
                vals[k] = min(1.0, max(0.0, _num(v, n, k)))
            p.pose.append((t, vals, n))
        elif cmd == 'riposo':
            p.pose.append((t, {}, n))
        else:
            raise ErroreCopione('riga %d: comando sconosciuto %r (va, entra, esce, salta, gesto, fili, riposo)' % (n, cmd))
