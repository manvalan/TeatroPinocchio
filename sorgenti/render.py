"""Renderer z-buffer ortografico minimale (numpy) -> PNG."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def view_matrix(az, el):
    az, el = np.radians(az), np.radians(el)
    # camera guarda verso il centro; az attorno a Z, el sopra l'orizzonte
    d = np.array([np.cos(el) * np.sin(az), -np.cos(el) * np.cos(az), np.sin(el)])  # dir verso camera
    up = np.array([0, 0, 1.0])
    r = np.cross(up, d); r /= np.linalg.norm(r)
    u = np.cross(d, r)
    return np.stack([r, u, d])

def render(items, az=30, el=20, size=1000, pad=0.06, bg=(1, 1, 1), lines=None, fname=None, title=None, scale=None, center=None):
    """items: lista di (trimesh, colore RGB o funzione(centri)->Nx3)."""
    R = view_matrix(az, el)
    allv = np.vstack([t.vertices for t, _ in items])
    pv = allv @ R.T
    lo, hi = pv.min(0), pv.max(0)
    if center is None:
        center = (lo + hi) / 2
    span = max(hi[0] - lo[0], hi[1] - lo[1]) * (1 + 2 * pad)
    if scale is not None:
        span = scale
    SS = 2
    N = size * SS
    W = N; H = N
    zb = np.full((H, W), -np.inf)
    img = np.ones((H, W, 3)) * np.array(bg)
    light = np.array([0.35, 0.5, 0.8]); light /= np.linalg.norm(light)
    light2 = np.array([-0.6, 0.2, 0.3]); light2 /= np.linalg.norm(light2)
    for t, col in items:
        v = t.vertices @ R.T
        f = t.faces
        n = t.face_normals @ R.T
        keep = n[:, 2] > 0
        f = f[keep]; n = n[keep]
        if callable(col):
            cols = col(t.triangles_center[keep])
        else:
            cols = np.tile(np.array(col, float), (len(f), 1))
        sh = 0.30 + 0.55 * np.clip(n @ light, 0, 1) + 0.18 * np.clip(n @ light2, 0, 1)
        shade = np.clip(cols * sh[:, None] + 0.10 * (n[:, 2:3] ** 8), 0, 1)
        px = (v[:, 0] - center[0]) / span * W + W / 2
        py = H / 2 - (v[:, 1] - center[1]) / span * H
        pz = v[:, 2]
        tri = np.stack([px[f], py[f], pz[f]], axis=-1)   # (F,3,3)
        for k in range(len(f)):
            T = tri[k]
            x0, x1 = int(max(np.floor(T[:, 0].min()), 0)), int(min(np.ceil(T[:, 0].max()), W - 1))
            y0, y1 = int(max(np.floor(T[:, 1].min()), 0)), int(min(np.ceil(T[:, 1].max()), H - 1))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, ay, az_), (bx, by, bz), (cx, cy, cz) = T
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12:
                continue
            w1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            w3 = 1 - w1 - w2
            ins = (w1 >= -1e-6) & (w2 >= -1e-6) & (w3 >= -1e-6)
            if not ins.any():
                continue
            z = w1 * az_ + w2 * bz + w3 * cz
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = ins & (z > sub)
            sub[upd] = z[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = shade[k]
    # contorni leggeri (bordo silhouette)
    mask = np.isfinite(zb)
    edge = mask ^ (np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    img[edge & mask] *= 0.55
    # depth-edge
    dz = np.zeros_like(zb); zz = np.where(mask, zb, np.nan)
    with np.errstate(invalid='ignore'):
        g = np.nanmax(np.stack([np.abs(zz - np.roll(zz, 1, 0)), np.abs(zz - np.roll(zz, 1, 1))]), axis=0)
    de = np.nan_to_num(g) > span / W * 6
    img[de & mask] *= 0.6
    img = img.reshape(H // SS, SS, W // SS, SS, 3).mean((1, 3))
    proj = dict(R=R, center=center, span=span, size=size)
    if lines or title or fname:
        fig = plt.figure(figsize=(size / 100, size / 100), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(img); ax.axis('off')
        if lines:
            for (p, q, c, ls) in lines:
                P = (np.array([p, q]) @ R.T)
                xs = (P[:, 0] - center[0]) / span * size + size / 2
                ys = size / 2 - (P[:, 1] - center[1]) / span * size
                ax.plot(xs, ys, color=c, lw=1.2, ls=ls)
        if title:
            ax.text(size * 0.03, size * 0.05, title, fontsize=16, color='#333', va='top', family='DejaVu Sans')
        fig.savefig(fname, dpi=100)
        plt.close(fig)
    return img, proj
