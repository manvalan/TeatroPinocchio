"""Primitive comuni (manifold3d). Unita': mm.
Convenzione "in piedi": X destra-sinistra, Y avanti(+), Z su.
Pezzi stampati "di schiena": il piano y=0 va sul piatto (rotX +90)."""
import numpy as np
from manifold3d import Manifold as M

SEG = 48

def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def cylZ(r, z0, z1, x=0, y=0, r2=None, seg=SEG):
    if z1 < z0: z0, z1 = z1, z0
    return M.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate((x, y, z0))

def cylX(r, x0, x1, y=0, z=0, r2=None, seg=SEG):
    if x1 < x0: x0, x1 = x1, x0
    # asse X: ruota cilindro Z di +90 attorno a Y (z->x)
    return M.cylinder(x1 - x0, r, r if r2 is None else r2, seg).rotate((0, 90, 0)).translate((x0, y, z))

def cylY(r, y0, y1, x=0, z=0, r2=None, seg=SEG):
    if y1 < y0: y0, y1 = y1, y0
    # asse Y: ruota di -90 attorno a X (z->y)
    return M.cylinder(y1 - y0, r, r if r2 is None else r2, seg).rotate((-90, 0, 0)).translate((x, y0, z))

def sphere(r, x=0, y=0, z=0, seg=SEG):
    return M.sphere(r, seg).translate((x, y, z))

def ellipsoid(rx, ry, rz, x=0, y=0, z=0, seg=SEG):
    return M.sphere(1, seg).scale((rx, ry, rz)).translate((x, y, z))

def hull(*ms):
    return M.batch_hull(list(ms))

def union(ms):
    ms = [m for m in ms if m is not None]
    return M.batch_boolean(ms, __import__('manifold3d').OpType.Add)

def tearX(r, x0, x1, y, z, up='y'):
    """Foro lungo X a goccia, punta verso +y (o +z)."""
    c = cylX(r, x0, x1, y, z)
    k = r * 1.414
    if up == 'y':
        t = cylX(0.01, x0, x1, y + k, z, seg=8)
    else:
        t = cylX(0.01, x0, x1, y, z + k, seg=8)
    return hull(c, t)

def tearY(r, y0, y1, x, z):
    """Foro lungo Y a goccia, punta verso +z (pezzi stampati in piedi)."""
    return hull(cylY(r, y0, y1, x, z), cylY(0.01, y0, y1, x, z + r * 1.414, seg=8))

def rbox_y(x0, x1, z0, z1, y0, y1, r=2.5, ch=1.0):
    """Blocco con spigoli lungo Y arrotondati (sagoma nel piano XZ) e smusso
    45 gradi sulla faccia superiore (y1). Stampabile di schiena."""
    r = min(r, (x1 - x0) / 2 - 0.01, (z1 - z0) / 2 - 0.01)
    def prof(ins, ya, yb):
        pts = []
        for (x, z) in ((x0 + r, z0 + r), (x1 - r, z0 + r), (x0 + r, z1 - r), (x1 - r, z1 - r)):
            pts.append(cylY(max(r - ins, 0.2), ya, yb, x, z, seg=24))
        return hull(*pts)
    if ch > 0:
        return hull(prof(0, y0, y1 - ch), prof(ch, y1 - ch, y1))
    return prof(0, y0, y1)

def to_print_back(m):
    """Da 'in piedi' a 'stampa di schiena': y -> z (rotX +90), poi appoggia a z=0."""
    p = m.rotate((90, 0, 0))
    return drop(p)

def drop(m, center=True):
    (x0, y0, z0, x1, y1, z1) = m.bounding_box()
    dx = -(x0 + x1) / 2 if center else -x0
    dy = -(y0 + y1) / 2 if center else -y0
    return m.translate((dx, dy, -z0))

def to_trimesh(m):
    import trimesh
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(v, f, process=True)
