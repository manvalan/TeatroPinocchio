"""Gesti di base espressi come "quanto e' tirato" ogni filo: 0 = riposo, 1 = tirato al massimo.
Un gesto e' una lista di fotogrammi chiave (tempo_s, {filo: valore}); fra un fotogramma e l'altro
si interpola con una curva morbida."""
import math

FILI = ['testa_sx', 'testa_dx', 'mano_sx', 'mano_dx', 'schiena', 'ginocchio_sx', 'ginocchio_dx', 'riserva']

def _morbido(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)

def valuta(gesto, t):
    """Valori dei fili al tempo t (s) di un gesto."""
    out = {f: 0.0 for f in FILI}
    if t <= gesto[0][0]:
        out.update(gesto[0][1]); return out
    for (t0, a), (t1, b) in zip(gesto, gesto[1:]):
        if t0 <= t <= t1:
            k = _morbido((t - t0) / (t1 - t0)) if t1 > t0 else 1
            for f in FILI:
                out[f] = a.get(f, 0.0) + (b.get(f, 0.0) - a.get(f, 0.0)) * k
            return out
    out.update(gesto[-1][1]); return out

def durata(gesto):
    return gesto[-1][0]

GESTI = {
    'riposo': [(0, {}), (0.6, {})],
    'si': [(0, {}), (0.3, {'schiena': 0.5}), (0.6, {}), (0.9, {'schiena': 0.5}), (1.2, {})],
    'no': [(0, {}), (0.3, {'testa_sx': 0.6}), (0.6, {'testa_dx': 0.6}), (0.9, {'testa_sx': 0.6}), (1.2, {'testa_dx': 0.6}), (1.5, {})],
    'saluta': [(0, {}), (0.5, {'mano_dx': 1.0}), (0.8, {'mano_dx': 0.7}), (1.1, {'mano_dx': 1.0}), (1.4, {'mano_dx': 0.7}), (1.7, {'mano_dx': 1.0}), (2.3, {})],
    'cammina_sul_posto': [(0, {}), (0.35, {'ginocchio_sx': 0.8, 'mano_dx': 0.3}), (0.7, {}),
                          (1.05, {'ginocchio_dx': 0.8, 'mano_sx': 0.3}), (1.4, {}),
                          (1.75, {'ginocchio_sx': 0.8, 'mano_dx': 0.3}), (2.1, {}),
                          (2.45, {'ginocchio_dx': 0.8, 'mano_sx': 0.3}), (2.8, {})],
    'inchino': [(0, {}), (0.8, {'mano_sx': 0.4, 'mano_dx': 0.4}), (1.2, {'mano_sx': 0.4, 'mano_dx': 0.4}), (2.0, {})],
}
