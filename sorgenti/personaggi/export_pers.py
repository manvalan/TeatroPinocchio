import os, sys, json, numpy as np, trimesh, pickle
import personaggi as P
from prep import printable
from lib import to_trimesh
import bambu3mf
OUT = '/home/claude/out/'
ORD = ['pinocchio', 'geppetto', 'grillo', 'gatto', 'volpe', 'fata', 'mangiafuoco', 'lucignolo']
NUM = {k: i + 4 for i, k in enumerate(ORD)}
NUM['pinocchio'] = '2b'

def pack(items, W=205, H=205, gap=7):
    """items: lista (nome, bounds_ext). Ritorna lista di centri (x,y) sul piatto 256x256 (zona libera per la torre di spurgo in alto a destra)."""
    order = sorted(range(len(items)), key=lambda i: -items[i][1][1])
    x = y = 0; row = 0; pos = {}
    for i in order:
        e = items[i][1]
        if x + e[0] > W: x = 0; y += row + gap; row = 0
        pos[i] = (x + e[0] / 2, y + e[1] / 2); x += e[0] + gap; row = max(row, e[1])
    tot_y = y + row
    assert tot_y <= H, ('piatto pieno', tot_y)
    return [(pos[i][0] + 14, pos[i][1] + 14) for i in range(len(items))], tot_y

def mesh_arrays(m):
    t = to_trimesh(m)
    return t, np.asarray(t.vertices), np.asarray(t.faces)

def export(nm):
    d = P.ALL[nm]()
    slots = d['slots']
    info = dict(nome=d['nome'], H=d['H'], fili=d['fili'], slots=slots, pezzi=[])
    objs = []; items = []; wholes = {}
    plate_meshes = []
    for p in d['parts']:
        whole, pcs = printable(p)
        tw = to_trimesh(whole); assert tw.is_watertight, (nm, p.name)
        sd = os.path.join(OUT, 'stl', nm); os.makedirs(sd, exist_ok=True)
        fn = os.path.join(sd, p.name + (f'_x{p.qty}' if p.qty > 1 else '') + '.stl'); tw.export(fn)
        cd = os.path.join(OUT, 'stl_colori', nm, p.name); os.makedirs(cd, exist_ok=True)
        parts = []
        for slot, m in sorted(pcs.items()):
            t, V, F = mesh_arrays(m)
            cname = slots[slot - 1][0].replace(' ', '_') + '_' + P.PALETTE[slots[slot - 1][0]][0]
            t.export(os.path.join(cd, f'{p.name}__AMS{slot}_{cname}.stl'))
            parts.append((f'{p.name} - {slots[slot-1][0]} {P.PALETTE[slots[slot-1][0]][0]}', slot, V, F, t))
        ext = tw.bounds[1] - tw.bounds[0]
        info['pezzi'].append(dict(pezzo=p.name, quantita=p.qty, colori=[slots[s - 1][0] for s in sorted(pcs)],
                                  ingombro_mm=[round(float(e), 1) for e in ext], volume_cm3=round(tw.volume / 1000, 2)))
        for i in range(p.qty):
            items.append((p.name + (f'_{i+1}' if p.qty > 1 else ''), ext, parts)); wholes[p.name + (f'_{i+1}' if p.qty > 1 else '')] = tw
    pos, used = pack([(n, e) for n, e, _ in items])
    for (n, e, parts), (x, y) in zip(items, pos):
        objs.append(dict(name=n, pos=(x, y), parts=[(pn, s, V, F) for pn, s, V, F, _ in parts]))
        for pn, s, V, F, t in parts:
            tt = t.copy(); tt.apply_translation([x, y, 0]); plate_meshes.append((n, s, tt))
    os.makedirs(OUT + '3mf', exist_ok=True)
    fn3 = OUT + (f'3mf/{NUM[nm]}_{nm}_multicolore_PLA.3mf' if nm != 'pinocchio' else '3mf/2b_pinocchio_multicolore_PLA.3mf')
    bambu3mf.write(fn3, objs, slots, plate_name=d['nome'])
    info['3mf'] = os.path.basename(fn3); info['piatto_y_mm'] = round(used, 1)
    # versione monocolore da dipingere (stesso piatto, pezzi interi, un solo filamento)
    if nm != 'pinocchio':
        mono = []
        for (n, e, parts), (x, y) in zip(items, pos):
            whole = wholes[n]
            mono.append(dict(name=n, pos=(x, y), parts=[(n + ' - Jade White 10100', 1, np.asarray(whole.vertices), np.asarray(whole.faces))]))
        fnm = OUT + f'3mf/{NUM[nm]}w_{nm}_bianco_da_dipingere_PLA.3mf'
        bambu3mf.write(fnm, mono, [('Jade White', '#FFFFFF')], plate_name=d['nome'] + ' da dipingere')
        info['3mf_bianco'] = os.path.basename(fnm)
    if 'stecca' in d:
        p = d['stecca']; whole, pcs = printable(p); t, V, F = mesh_arrays(whole)
        t.export(os.path.join(OUT, 'stl', nm, 'stecca_comando.stl'))
        bambu3mf.write(OUT + f'3mf/{NUM[nm]}b_{nm}_stecca_PETG.3mf', [dict(name='stecca_comando', pos=(128, 128), parts=[('stecca', 1, V, F)])], [('PETG', '#F29E33')], plate_name='Stecca grillo')
        info['stecca'] = [round(float(v), 1) for v in t.bounds[1] - t.bounds[0]]
    pickle.dump(plate_meshes, open(f'/home/claude/out/plate_{nm}.pkl', 'wb'))
    print(nm, len(objs), 'oggetti, piatto usato y', round(used, 1))
    return info

if __name__ == '__main__':
    names = sys.argv[1:] or ORD
    allinfo = {}
    if os.path.exists(OUT + 'info.json'): allinfo = json.load(open(OUT + 'info.json'))
    for nm in names: allinfo[nm] = export(nm)
    json.dump(allinfo, open(OUT + 'info.json', 'w'), indent=1, ensure_ascii=False)
