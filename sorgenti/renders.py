import numpy as np, pickle, time, os
from lib import to_trimesh
from render import render
from assembly import puppet
from parts import *
import controller as C
OUT='/mnt/project-files/modelli/anteprime/'; os.makedirs(OUT,exist_ok=True)
SKIN=np.array([232,185,138])/255; RED=np.array([200,16,46])/255; BLUE=np.array([46,111,181])/255
BROWN=np.array([110,70,40])/255; GREY=np.array([0.80,0.80,0.78]); DARK=np.array([0.35,0.35,0.38]); WHITE=np.array([0.95,0.95,0.93])
PETG=np.array([0.95,0.62,0.20])
t0=time.time()
P=puppet(22)
def colfor(k):
    if k=='testa':
        return lambda c: np.where((c[:,2]>160.2)[:,None], RED, SKIN)
    if k=='busto':
        return lambda c: np.where((c[:,2]>124)[:,None], WHITE, np.where((c[:,2]<88)[:,None], BLUE, RED))
    if k.startswith('coscia'): return BLUE*0.95+0.02
    if k.startswith('gamba'): return lambda c: np.where((c[:,2]<10.5)[:,None], BROWN, SKIN)
    if k.startswith('braccio') or k.startswith('avambraccio'): return RED
    if k.startswith('mano') or k=='naso': return SKIN
    if k.startswith('perno'): return DARK
    if k.startswith('anellino'): return np.array([0.6,0.6,0.62])
    return GREY
TM={k:to_trimesh(m) for k,m in P.items()}
items=[(TM[k],colfor(k)) for k in TM]
render(items,az=150,el=12,size=900,fname=OUT+'pinocchio_dipinto.png',title='Pinocchio 18 cm - idea di colorazione')
render([(t,DARK if k.startswith(('perno','anellino')) else GREY) for k,t in TM.items()],az=150,el=12,size=900,fname=OUT+'pinocchio_appena_stampato.png',title='Pinocchio appena stampato (monocolore)')
render([(t,DARK if k.startswith(('perno','anellino')) else GREY) for k,t in TM.items()],az=-25,el=12,size=900,fname=OUT+'pinocchio_retro.png',title='Retro: sedi dei nodi e filo schiena')
print('puppet',time.time()-t0)
# nasi
ns=[to_trimesh(nose_assembled(L,b).translate((0,-NOSE_P,-Z_NOSE))) for L,b in ((10,False),(22,False),(36,True))]
hd=to_trimesh(head().translate((0,-NOSE_P,-Z_NOSE)))
its=[]
for i,(n) in enumerate(ns):
    off=np.array([-i*40.0,0,0])
    h=hd.copy(); h.apply_translation(off); nn=n.copy(); nn.apply_translation(off)
    its+= [(h,lambda c: np.where((c[:,2]>6.5)[:,None], RED, SKIN)),(nn,SKIN*0.92)]
render(its,az=120,el=10,size=900,fname=OUT+'nasi_intercambiabili.png',title='Tre nasi a baionetta: corto, medio, lungo con foglia')
# bilancino
ctrl=[to_trimesh(C.rod()),to_trimesh(C.head_bar()),to_trimesh(C.rocker()),to_trimesh(C.hook())]
from assembly import pin_at
pins=[]
for xc in (C.X_ROCK,C.X_HOOK):
    pins.append(to_trimesh(pin_at(xc-FORK_W/2-PIN_HEAD_T,0,C.PIVOT_H,+1)))
pv=snap_pin().translate((0,0,-PIN_FLAT)).rotate((0,90,0))  # asse x->-z? 
pv=to_trimesh(pv); pv.apply_translation([C.X_BAR-0,0,0]); 
z0=pv.bounds[0][2]; zt=pv.bounds[1][2]
pv.apply_translation([0,0,(C.ROD_H+PIN_HEAD_T)-zt]) if False else None
items=[(t,PETG) for t in ctrl]+[(p,DARK) for p in pins]
lines=[]
render(items,az=-35,el=35,size=900,fname=OUT+'bilancino.png',title='Bilancino a una mano (PETG)')
print('ctrl',time.time()-t0)
# piatti
pl=pickle.load(open('plates.pkl','rb'))
names={'P1':'piatto_1_provino_snodo.png','P2':'piatto_2_pinocchio_PLA.png','P3':'piatto_3_bilancino_perni_PETG.png','P4':'piatto_4_dima_anellini.png'}
for key,fn in names.items():
    its=[(t, PETG if key=='P3' or 'perno' in nm else GREY) for nm,t in pl[key]]
    import trimesh
    bed=trimesh.creation.box([256,256,0.6]); bed.apply_translation([128,128,-0.31])
    its.append((bed,np.array([0.25,0.25,0.27])))
    render(its,az=0,el=60,size=900,fname=OUT+fn,title={'P1':'Piatto 1 - provino dello snodo','P2':'Piatto 2 - Pinocchio (PLA)','P3':'Piatto 3 - bilancino e perni (PETG)','P4':'Piatto 4 - dima per gli anellini di filo'}[key])
print('plates',time.time()-t0)
# dettaglio graffette
sel={k:t for k,t in TM.items() if k in ('testa','busto','braccio_dx','braccio_sx','anellino_collo','anellino_spalla_dx','anellino_spalla_sx','avambraccio_dx','avambraccio_sx','mano_dx','mano_sx','anellino_polso_dx','anellino_polso_sx')}
render([(t,colfor(k) if not k.startswith('anellino') else np.array([0.25,0.25,0.28])) for k,t in sel.items()],az=-150,el=25,size=900,fname=OUT+'graffette_collo_spalle.png',title='Anellini di filo saldati: collo, spalle e polsi (vista da dietro)')
import dima as Dm
d=to_trimesh(Dm.dima())
render([(d,np.array([0.55,0.75,0.9]))],az=-20,el=45,size=900,fname=OUT+'dima_anellini.png',title='Dima: misura, taglio e piegatura del filo')
