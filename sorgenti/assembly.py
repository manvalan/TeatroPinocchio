from parts import *
import math
def pin_at(x_head_side, y, z, direction=+1):
    """perno montato: asse X; testa a x_head_side, verso direction."""
    p = snap_pin().translate((0,0,-PIN_FLAT))  # asse a z=0
    if direction < 0: p = p.mirror((1,0,0))
    return p.translate((x_head_side, y, z))
def ring(R):
    from manifold3d import CrossSection
    return M.revolve(CrossSection.circle(WIRE_D / 2, 16).translate((R, 0)), 48)
def puppet(nose_L=22, branch=False, with_pins=True, rings=True):
    P = {}
    if rings:
        P['anellino_collo'] = ring(5.0).rotate((90, 0, 0)).translate((0, 8.5, 132.5))
        for sx, nm in ((1, 'dx'), (-1, 'sx')):
            xa, xb = 18.6, X_ARM + 1.8
            P['anellino_spalla_' + nm] = ring((xb - xa) / 2).translate((sx * (xa + xb) / 2, FIN_T / 2, 119))
            P['anellino_polso_' + nm] = ring((Z_WRIST - Z_HAND_EYE) / 2).rotate((0, 90, 0)).translate((sx * X_ARM, FIN_T / 2, (Z_WRIST + Z_HAND_EYE) / 2))
    P['testa'] = head()
    P['naso'] = nose_assembled(nose_L, branch)
    P['busto'] = torso()
    for sx, nm in ((1,'dx'),(-1,'sx')):
        mir = (lambda m: m) if sx>0 else (lambda m: m.mirror((1,0,0)))
        P['coscia_'+nm] = mir(thigh().translate((X_LEG,0,0)))
        P['gamba_'+nm] = mir(shin().translate((X_LEG,0,0)))
        P['braccio_'+nm] = mir(upper_arm().translate((X_ARM,0,0)))
        P['avambraccio_'+nm] = mir(forearm().translate((X_ARM,0,0)))
        P['mano_'+nm] = hand(+1).translate((X_ARM,0,0)) if sx>0 else hand(-1).translate((-X_ARM,0,0))
        if with_pins:
            for (xc, z, yc) in ((X_LEG, Z_HIP, 6), (X_LEG, Z_KNEE, 6)):
                # gambe: perno infilato dall'esterno, alette fra le gambe
                P['perno_%s_%d'%(nm,int(z))] = pin_at(sx*(xc + FORK_W/2 + PIN_HEAD_T), yc, z, -sx)
            # gomito: testa verso il corpo
            P['perno_%s_%d'%(nm,int(Z_ELB))] = pin_at(sx*(X_ARM - FORK_W/2 - PIN_HEAD_T), 5.5, Z_ELB, sx)
    return P
if __name__=='__main__':
    P=puppet()
    ks=list(P)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            v=(P[ks[i]]^P[ks[j]]).volume()
            if v>0.001: print('OVERLAP',ks[i],ks[j],round(v,3))
    bb=[min(P[k].bounding_box()[2] for k in ks), max(P[k].bounding_box()[5] for k in ks)]
    print('altezza', bb, bb[1]-bb[0])
