import personaggi as P
def rot(m,y,z,a): return m.translate((0,-y,-z)).rotate((a,0,0)).translate((0,y,z))
for nm in ['geppetto','gatto','volpe','fata','mangiafuoco']:
    F=P.ALL[nm]()['fig']
    out={}
    if F.legs:
        th=F.thigh(); sh=F.shin(); to=F.torso()
        out['ginocchio']=[a for a in range(-130,11,5) if (rot(sh,6,F.Z_KNEE,a)^th).volume()<0.01]
        out['anca']=[a for a in range(-120,121,10) if (rot(th.translate((F.X_LEG,0,0)),6,F.Z_HIP,a)^to).volume()<0.01]
    ua=F.upper_arm(); fa=F.forearm()
    out['gomito']=[a for a in range(-10,131,5) if (rot(fa,5.5,F.Z_ELB,a)^ua).volume()<0.01]
    print(nm,{k:(min(v),max(v),len(v)) for k,v in out.items()})
