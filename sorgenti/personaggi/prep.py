"""Orientamento di stampa e suddivisione in zone colore."""
import numpy as np
from lib import *

def orient_rot(m, orient):
    if orient == 'back':   return m.rotate((90, 0, 0))      # dorso (y min) sul piatto
    if orient == 'flip':   return m.rotate((-90, 0, 0))     # faccia y max sul piatto
    if orient == 'flatx':  return m.rotate((0, 90, 0))
    return m                                               # 'up', 'flat'

def color_pieces(p):
    """dict slot -> Manifold (coordinate in piedi), zone disgiunte."""
    g = p.geom; out = {}; acc = None
    for slot, R in p.regions:
        piece = g ^ R
        if acc is not None: piece = piece - acc
        acc = R if acc is None else acc + R
        if piece.volume() > 0.5:
            out[slot] = out[slot] + piece if slot in out else piece
    base = g - acc if acc is not None else g
    if base.volume() > 0.01:
        out[p.base] = out[p.base] + base if p.base in out else base
    return out

def printable(p):
    """(intero orientato, {slot: pezzo orientato}) appoggiati a z=0 e centrati."""
    g = orient_rot(p.geom, p.orient)
    x0, y0, z0, x1, y1, z1 = g.bounding_box()
    t = (-(x0 + x1) / 2, -(y0 + y1) / 2, -z0)
    pcs = {s: orient_rot(m, p.orient).translate(t) for s, m in color_pieces(p).items()}
    return g.translate(t), pcs

def overhang(t, thr=-0.72):
    fn = t.face_normals; c = t.triangles_center; a = t.area_faces
    bad = (fn[:, 2] < thr) & (c[:, 2] > 0.3)
    return a[bad].sum(), c[bad], a[bad]
