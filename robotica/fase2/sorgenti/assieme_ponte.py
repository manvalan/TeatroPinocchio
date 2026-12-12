import math, numpy as np
import ponte as P
from lib import box, cylX, cylY, cylZ, union

def parti_testata_sx():
    """Testata sinistra con binario, cremagliera, pignone, ruote, tondino, listello, motore, rinvio."""
    t = P.testata(True)
    rail = box(-20, 20, -300, 300, -20, 0)
    rack = P.cremagliera().translate((P.X_RACK[0], -100, 0))
    # pignone: asse lungo X; il dente deve stare nel vano fra due denti della cremagliera
    pin = P.pignone().translate((0, 0, 0)).rotate((0, 90, 0))      # z->x? verifichiamo dai limiti
    b = pin.bounding_box()
    pin = pin.translate((3.5 - b[0], 0, P.Z_SHAFT))
    wheels = [cylX(11, -14.5, -7.5, y, 11) for y in (-P.Y_WHEEL, P.Y_WHEEL)]
    shaft = cylX(4, -50, 400, 0, P.Z_SHAFT)
    bar = box(29.5, 800, -20, 20, P.Z_BAR, P.Z_BAR + P.BAR_H)
    motor = box(-74.5 - 40, -74.5, -21, 21, P.Z_SHAFT - 21, P.Z_SHAFT + 21)
    coupler = cylX(9.5, -62, -37, 0, P.Z_SHAFT)
    pul = P.puleggia_rinvio().rotate((90, 0, 0)).translate((92, -30 + 3.3, 108))
    return dict(testata=t, binario=rail, cremagliera=rack, pignone=pin, ruota1=wheels[0], ruota2=wheels[1],
                tondino=shaft, listello=bar, motore=motor, giunto=coupler, rinvio=pul)

if __name__ == '__main__':
    d = parti_testata_sx()
    ks = list(d)
    attesi = {('testata', 'tondino'), ('pignone', 'tondino'), ('testata', 'ruota1'), ('testata', 'ruota2'),
              ('tondino', 'giunto'), ('motore', 'testata'), ('testata', 'motore'), ('cremagliera', 'binario'), ('binario', 'cremagliera')}
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            v = (d[ks[i]] ^ d[ks[j]]).volume()
            if v > 0.3: print('  interferenza', ks[i], ks[j], round(v, 1))
    print('pignone bbox', [round(x, 1) for x in d['pignone'].bounding_box()])
    # ingranamento: provo varie rotazioni del pignone, cerco quella senza interferenza
    best = None
    for k in range(40):
        a = k * 360 / 16 / 40
        pin = P.pignone().rotate((0, 0, a)).rotate((0, 90, 0))
        b = pin.bounding_box(); pin = pin.translate((3.5 - b[0], 0, P.Z_SHAFT))
        v = (pin ^ d['cremagliera']).volume()
        if best is None or v < best[1]: best = (a, v)
    print('miglior fase pignone', best)
