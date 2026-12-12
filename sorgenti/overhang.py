import numpy as np
from printset import print_parts
from lib import to_trimesh
S=print_parts()
for k,(m,n,mat) in S.items():
    t=to_trimesh(m)
    fn=t.face_normals; c=t.triangles_center; a=t.area_faces
    bad=(fn[:,2]< -0.72)&(c[:,2]>0.25)
    hz=(fn[:,2]< -0.99)&(c[:,2]>0.25)
    bb=t.bounds
    print(f"{k:42s} {bb[1]-bb[0]} overh>46deg {a[bad].sum():7.1f} mm2 (orizz {a[hz].sum():6.1f}) wt={t.is_watertight}")
    if a[bad].sum()>5:
        cc=c[bad]; aa=a[bad]
        # raggruppa grossolanamente
        keys=np.round(cc/3)*3
        u,inv=np.unique(keys,axis=0,return_inverse=True)
        sums=np.bincount(inv.ravel(),aa)
        for i in np.argsort(-sums)[:6]: print('     ',u[i],round(sums[i],1))
