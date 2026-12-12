import numpy as np
from lib import to_trimesh
from render import render
import provino as Pv
from parts import *
from assembly import pin_at
fb=to_trimesh(Pv.fork_block())
its=[(fb,np.array([0.8,0.8,0.78]))]
for i in range(3):
    t=Pv.VARS[i][0]; xc=Pv.PITCH*(i+.5)
    lv=Pv.lever(i).translate((xc-t/2,Pv.AX_Y,0))
    a=[0,-45,-90][i]
    lv=lv.translate((0,-Pv.AX_Y,-Pv.AX_Z)).rotate((a,0,0)).translate((0,Pv.AX_Y,Pv.AX_Z))
    its.append((to_trimesh(lv),np.array([0.55,0.75,0.9])))
    its.append((to_trimesh(pin_at(xc-FORK_W/2-PIN_HEAD_T,Pv.AX_Y,Pv.AX_Z,+1)),np.array([0.95,0.62,0.2])))
render(its,az=215,el=35,size=900,fname='/mnt/project-files/modelli/anteprime/provino_montato.png',title='Provino: gioco 0,2 / 0,3 / 0,4 mm (1, 2, 3 tacche)')
