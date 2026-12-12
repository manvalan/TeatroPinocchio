import sys, numpy as np, personaggi as P
from prep import *
from lib import to_trimesh
from snodi import *
names = sys.argv[1:] or list(P.ALL)
for nm in names:
    d = P.ALL[nm]()
    print('=====', nm)
    for p in d['parts'] + ([d['stecca']] if 'stecca' in d else []):
        g, pcs = printable(p)
        t = to_trimesh(g)
        ov, cc, aa = overhang(t)
        e = t.bounds[1] - t.bounds[0]
        vol = sum(m.volume() for m in pcs.values())
        print(f"{p.name:22s} {np.round(e,1)} wt={t.is_watertight} vol={t.volume/1000:.1f}cm3 colori={sorted(pcs)} dvol={vol-g.volume():.2f} sbalzo={ov:.1f}mm2")
        if ov > 4:
            keys = np.round(cc / 3) * 3
            u, inv = np.unique(keys, axis=0, return_inverse=True)
            sums = np.bincount(inv.ravel(), aa)
            for i in np.argsort(-sums)[:4]: print('      ', u[i], round(sums[i], 1))
    if d['fig']:
        F = d['fig']
        A = F.assembled({p.name: p for p in d['parts']})
        ks = list(A)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                v = (A[ks[i]][0] ^ A[ks[j]][0]).volume()
                if v > 0.01: print('  SOVRAPPOSIZIONE', ks[i], ks[j], round(v, 2))
        zz = [A[k][0].bounding_box() for k in ks]
        print('  altezza', round(min(b[2] for b in zz), 1), round(max(b[5] for b in zz), 1))
