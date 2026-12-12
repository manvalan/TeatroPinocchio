import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from render import render
from lib import to_trimesh
from assembly import puppet, pin_at
from parts import *
import controller as C
H = 181 + 70.0           # bilancino disegnato 7 cm sopra il cappello (in realta' ~60 cm)
def c2p(p):  # coordinate bilancino -> marionetta
    x, y, z = p
    return np.array([-y, x - C.X_BAR + 8.5, z + H])
def ctrl_mesh(m):
    t = to_trimesh(m); v = t.vertices.copy()
    t.vertices = np.stack([-v[:,1], v[:,0] - C.X_BAR + 8.5, v[:,2] + H], 1); return t
P = puppet(22)
SK=np.array([232,185,138])/255; RED=np.array([200,16,46])/255; BLUE=np.array([46,111,181])/255; BR=np.array([110,70,40])/255
def col(k):
    if k=='testa': return lambda c: np.where((c[:,2]>160.2)[:,None], RED, SK)
    if k=='busto': return lambda c: np.where((c[:,2]>124)[:,None], np.array([.95,.95,.93]), np.where((c[:,2]<88)[:,None], BLUE, RED))
    if k.startswith('coscia'): return BLUE
    if k.startswith('gamba'): return lambda c: np.where((c[:,2]<10.5)[:,None], BR, SK)
    if k.startswith(('braccio','avambraccio')): return RED
    if k.startswith(('perno','anellino')): return np.array([.3,.3,.33])
    return SK
items=[(to_trimesh(m), col(k)) for k,m in P.items()]
PET=np.array([0.95,0.62,0.20])
for m in (C.rod(), C.head_bar(), C.rocker(), C.hook()):
    items.append((ctrl_mesh(m), PET))
RE = C.ROCK_L/2 - 7
S = [  # (n, punto marionetta, punto bilancino, colore, nome)
 (1, (-15.6, 6, 158), c2p((C.X_BAR, 56, C.ROD_H)), '#d62728'),
 (2, (15.6, 6, 158), c2p((C.X_BAR, -56, C.ROD_H)), '#ff7f0e'),
 (3, (25, 4.5, 48.5), c2p((C.X_RING, 0, 0)), '#2ca02c'),
 (3, (-25, 4.5, 48.5), c2p((C.X_RING, 0, 0)), '#2ca02c'),
 (4, (3.6, 2.5, 127), c2p((C.X_TAIL, 0, C.ROD_H)), '#9467bd'),
 (5, (-9.5, 12, 56), c2p((C.X_ROCK, RE, C.PIVOT_H - 3)), '#1f77b4'),
 (6, (9.5, 12, 56), c2p((C.X_ROCK, -RE, C.PIVOT_H - 3)), '#17becf'),
]
def draw(az, el, fname, title, size=1100):
    img, pr = render(items, az=az, el=el, size=size, pad=0.12)
    R, c, sp = pr['R'], pr['center'], pr['span']
    def pj(p):
        q = np.asarray(p) @ R.T
        return (q[0]-c[0])/sp*size + size/2, size/2 - (q[1]-c[1])/sp*size
    fig = plt.figure(figsize=(size/100, size/100), dpi=100); ax = fig.add_axes([0,0,1,1]); ax.imshow(img); ax.axis('off')
    done=set()
    for n,a,b,cl in S:
        (x0,y0),(x1,y1) = pj(a), pj(b)
        ax.plot([x0,x1],[y0,y1], color=cl, lw=2.2, ls='--' if n==4 else '-')
        for (x,y,key) in ((x0,y0,('p',n,a)),(x1,y1,('c',n,tuple(np.round(b,1))))):
            if key in done: continue
            done.add(key)
            ax.add_patch(plt.Circle((x,y), 15, color=cl, zorder=5)); ax.text(x,y,str(n),color='white',fontsize=13,fontweight='bold',ha='center',va='center',zorder=6)
    ax.text(size*0.03, size*0.04, title, fontsize=17, color='#222', va='top')
    ax.text(size*0.03, size*0.075, 'I numeri sono quelli della tabella dei fili. Distanza bilancino-marionetta accorciata nel disegno (in realtà circa 60 cm).', fontsize=10.5, color='#555', va='top')
    fig.savefig(fname, dpi=100); plt.close(fig)
OUT='/mnt/project-files/modelli/anteprime/'
draw(150, 18, OUT+'schema_fili.png', 'Schema dei fili: da dove partono e dove arrivano')
draw(115, 8, OUT+'schema_fili_fianco.png', 'Schema dei fili visto di fianco')
# pianta del bilancino con i numeri
items_c=[(to_trimesh(m), PET) for m in (C.rod(), C.head_bar(), C.rocker(), C.hook())]
size=1100
img, pr = render(items_c, az=0, el=89.9, size=size, pad=0.16)
R,c,sp=pr['R'],pr['center'],pr['span']
def pj(p):
    q=np.asarray(p)@R.T; return (q[0]-c[0])/sp*size+size/2, size/2-(q[1]-c[1])/sp*size
fig=plt.figure(figsize=(11,11),dpi=100); ax=fig.add_axes([0,0,1,1]); ax.imshow(img); ax.axis('off')
L=[(1,(C.X_BAR,56,C.ROD_H),'#d62728','testa, lato sinistro'),(2,(C.X_BAR,-56,C.ROD_H),'#ff7f0e','testa, lato destro'),(3,(C.X_RING,0,C.ROD_H),'#2ca02c','mani'),(4,(C.X_TAIL,0,C.ROD_H),'#9467bd','schiena'),(5,(C.X_ROCK,RE,C.PIVOT_H),'#1f77b4','ginocchio sinistro'),(6,(C.X_ROCK,-RE,C.PIVOT_H),'#17becf','ginocchio destro')]
for n,p,cl,lab in L:
    x,y=pj(p); ax.add_patch(plt.Circle((x,y),17,color=cl,zorder=5,alpha=.9)); ax.text(x,y,str(n),color='white',fontsize=14,fontweight='bold',ha='center',va='center',zorder=6)
    ax.text(x+24,y-22,lab,fontsize=12,color=cl,fontweight='bold',zorder=6)
for txt,p in (('gancio',(C.X_HOOK,-14,30)),('impugnatura (la mano)',(50,-14,5)),('davanti (verso il pubblico) →',(150,-75,5))):
    x,y=pj(p); ax.text(x,y,txt,fontsize=12,color='#333',ha='center')
ax.text(size*0.03,size*0.04,'Il bilancino visto dall\'alto: dove si lega ogni filo',fontsize=17,color='#222',va='top')
ax.text(size*0.03,size*0.08,'Sinistra e destra sono quelle di Pinocchio (e di chi lo manovra da dietro). Il 3 passa libero nel foro: un solo filo da mano a mano.',fontsize=10.5,color='#555',va='top')
fig.savefig(OUT+'schema_fili_bilancino_pianta.png',dpi=100); plt.close(fig)
