import sys, os, numpy as np, pickle, trimesh, time
import personaggi as P
from prep import color_pieces
from lib import to_trimesh
from render import render
from snodi import *
OUT = '/home/claude/out/anteprime/'; os.makedirs(OUT, exist_ok=True)
def hexc(h):
    h = {'#000000': '#2B2B2B', '#FFFFFF': '#EDEDE8'}.get(h.upper(), h)
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
DARK = np.array([0.35, 0.35, 0.38]); GREY = np.array([0.80, 0.80, 0.78])

def placements(d):
    F = d['fig']; L = []
    for p in d['parts']:
        n = p.name
        if hasattr(p, 'T'):
            L.append((p, p.T)); continue
        if F is None:
            L.append((p, lambda m: m)); continue
        if n in ('coscia', 'gamba_con_piede'):
            L += [(p, lambda m: m.translate((F.X_LEG, 0, 0))), (p, lambda m: m.translate((F.X_LEG, 0, 0)).mirror((1, 0, 0)))]
        elif n in ('braccio', 'avambraccio'):
            L += [(p, lambda m: m.translate((F.X_ARM, 0, 0))), (p, lambda m: m.translate((F.X_ARM, 0, 0)).mirror((1, 0, 0)))]
        elif n == 'mano_destra': L.append((p, lambda m: m.translate((F.X_ARM, 0, 0))))
        elif n == 'mano_sinistra': L.append((p, lambda m: m.translate((-F.X_ARM, 0, 0))))
        elif hasattr(p, 'placed'):
            if p.placed is None: continue
            # trasformazione = quella che porta geom in placed: usata solo per pezzi traslati o muso
            if n == 'muso':
                fig = F; pl = p.placed
                bb0 = p.geom.rotate((0, 0, 90)).rotate((-90, 0, 0)).bounding_box(); bb1 = pl.bounding_box()
                off = (bb1[0] - bb0[0], bb1[1] - bb0[1], bb1[2] - bb0[2])
                L.append((p, lambda m, off=off: m.rotate((0, 0, 90)).rotate((-90, 0, 0)).translate(off)))
            else:
                bb0 = p.geom.bounding_box(); bb1 = p.placed.bounding_box()
                off = (bb1[0] - bb0[0], bb1[1] - bb0[1], bb1[2] - bb0[2])
                L.append((p, lambda m, off=off: m.translate(off)))
        else:
            L.append((p, lambda m: m))
    pins = []
    if F is not None:
        for sx in (-1, 1):
            if F.legs:
                for z in (F.Z_HIP, F.Z_KNEE): pins.append(pin_at(sx * (F.X_LEG + FORK_W / 2 + PIN_HEAD_T), 6, z, -sx))
            pins.append(pin_at(sx * (F.X_ARM - FORK_W / 2 - PIN_HEAD_T), 5.5, F.Z_ELB, sx))
    return L, pins

def wires(F):
    """Anellini di filo (toro sottile) per l'anteprima."""
    rings = []
    def torus(R, r, axis):
        t = trimesh.creation.torus(R, r, major_sections=32, minor_sections=8)
        if axis == 'z': pass
        elif axis == 'x': t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        elif axis == 'y': t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        return t
    if F is None: return rings
    zn = F.Z_NECK
    t = torus(6.5, 0.5, 'y'); t.apply_translation([0, F.HY, zn + 4.5]); rings.append(t)        # collo: anello verticale (piano XZ)
    for sx in (-1, 1):
        t = torus(5.5, 0.5, 'z'); t.apply_translation([sx * (F.X_TF + 4.1), FIN_T / 2, F.Z_SHR]); rings.append(t)
        t = torus(5.5, 0.5, 'x'); t.apply_translation([sx * F.X_ARM, FIN_T / 2, F.Z_WRIST - 4.5]); rings.append(t)
    return rings

def figure_items(d, painted=True):
    slots = d['slots']; L, pins = placements(d); its = []
    for p, T in L:
        if painted:
            for s, m in color_pieces(p).items():
                its.append((to_trimesh(T(m)), hexc(slots[s - 1][1])))
        else:
            its.append((to_trimesh(T(p.geom)), GREY))
    for pn in pins: its.append((to_trimesh(pn), DARK))
    for w in wires(d['fig']): its.append((w, np.array([0.55, 0.55, 0.6])))
    return its

if __name__ == '__main__':
    names = sys.argv[1:] or list(P.ALL)
    for nm in names:
        t0 = time.time(); d = P.ALL[nm]()
        its = figure_items(d)
        render(its, az=150, el=12, size=900, fname=OUT + f'{nm}_colori_AMS.png', title=f"{d['nome']} {d['H']/10:.1f} cm".replace('.', ','))
        render(its, az=-25, el=12, size=700, fname=OUT + f'{nm}_retro.png', title=f"{d['nome']} - retro")
        pm = pickle.load(open(f'/home/claude/out/plate_{nm}.pkl', 'rb'))
        pi = [(t, hexc(d['slots'][s - 1][1])) for n, s, t in pm]
        bed = trimesh.creation.box([256, 256, 0.6]); bed.apply_translation([128, 128, -0.31])
        pi.append((bed, np.array([0.25, 0.25, 0.27])))
        render(pi, az=0, el=60, size=800, fname=OUT + f'piatto_{nm}.png', title=f"Piatto {d['nome']} (AMS, PLA)")
        print(nm, round(time.time() - t0, 1))
