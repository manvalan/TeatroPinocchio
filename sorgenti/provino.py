"""Provino di tolleranza S1 (coordinate di stampa, Z su).
Tre forcelle identiche (gola 4,6) + tre leve con linguetta 4,2 / 4,0 / 3,8 e foro 4,2 / 4,3 / 4,4
-> gioco laterale 0,2 / 0,3 / 0,4 per lato. Tacche: 1, 2, 3."""
from lib import *
from parts import FORK_W, FORK_GAP, CHEEK

R = 6.0
AX_Y, AX_Z = 19.0, 6.0
VARS = [(4.2, 4.2, 1), (4.0, 4.3, 2), (3.8, 4.4, 3)]
PITCH = 32.0           # spazio per infilare il perno anche nella forcella centrale

def fork_block():
    n = len(VARS)
    L = PITCH * n
    base = box(0, L, 0, AX_Y - R - 0.6 + 0.01, 0, 12)
    parts = [base]
    for i, (t, d, k) in enumerate(VARS):
        xc = PITCH * (i + 0.5)
        h = FORK_W / 2
        f = box(xc - h, xc + h, AX_Y - R - 1.5, AX_Y, 0, 12) + cylX(R, xc - h, xc + h, AX_Y, AX_Z)
        f = f - box(xc - FORK_GAP / 2, xc + FORK_GAP / 2, AX_Y - R - 0.6, 40, -1, 20)
        f = f - tearX(d / 2, xc - 8, xc + 8, AX_Y, AX_Z, up='z')
        parts.append(f)
    m = union(parts)
    for i, (t, d, k) in enumerate(VARS):
        xc = PITCH * (i + 0.5)
        for j in range(k):
            m = m - box(xc - 4 + j * 3, xc - 2.8 + j * 3, -1, 5, 10.8, 13)   # tacche sul dorso
    return m

def lever(i):
    t, d, k = VARS[i]
    m = hull(cylX(R, 0, t, 0, AX_Z), box(0, t, 26, 32, 0, 12))
    m = m - tearX(d / 2, -1, t + 1, 0, AX_Z, up='z')
    for j in range(k):
        m = m - box(-1, t + 1, 29.5 - j * 3, 30.5 - j * 3, 10.8, 13)
    return m
