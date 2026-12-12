from parts import *
import parts
def rot(m,y,z,a): return m.translate((0,-y,-z)).rotate((a,0,0)).translate((0,y,z))
for fl in (0.6,1.5,2.5):
    D=LEG_D;R=6
    zb = Z_KNEE - (R + fl + 1.5)
    f = fork_end(D, Z_KNEE, -1, zb, lip='front', lip_top=KNEE_NECK - 1.0, floor=fl)
    sh = f - pin_hole(D,Z_KNEE)
    th=thigh()
    print(fl,[(a,round((rot(sh,6,Z_KNEE,a)^th).volume(),1)) for a in (5,3,0,-90,-100,-105,-110,-115,-120,-125,-130)])
