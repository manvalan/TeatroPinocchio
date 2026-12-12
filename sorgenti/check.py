import math, time
from parts import *
import controller as C
t=time.time()
P = dict(thigh=thigh(), shin=shin(), upper_arm=upper_arm(), forearm=forearm(), hand=hand(), torso=torso(), head=head())
for k,m in P.items():
    print(k, m.status(), 'vol %.1f'%m.volume(), 'bb', [round(v,1) for v in m.bounding_box()], 'genus', m.genus())
print('t',time.time()-t)
def rot_about_x(m, y, z, ang):
    return m.translate((0,-y,-z)).rotate((ang,0,0)).translate((0,y,z))
def sweep(a, b, y, z, angs):
    out=[]
    for g in angs:
        v=(rot_about_x(a,y,z,g) ^ b).volume()
        out.append((g, round(v,2)))
    return out
angs=list(range(-130,131,10))+[-5,-3,3,5]
angs.sort()
print('KNEE (shin rotated vs thigh)', sweep(P['shin'], P['thigh'], 6, Z_KNEE, angs))
print('ELBOW (forearm vs upper)', sweep(P['forearm'], P['upper_arm'], 5.5, Z_ELB, angs))
th=P['thigh'].translate((X_LEG,0,0))
print('HIP (thigh vs torso)', sweep(th, P['torso'], 6, Z_HIP, angs))
