import os, json, numpy as np, trimesh
from printset import print_parts
from lib import to_trimesh, drop
from parts import snap_pin
import provino as Pv
OUT='/mnt/project-files/modelli/'
S=print_parts()
meshes={}
info=[]
for k,(m,n,mat) in S.items():
    t=to_trimesh(m)
    assert t.is_watertight, k
    meshes[k]=t
    d=os.path.join(OUT,'stl',os.path.dirname(k)); os.makedirs(d,exist_ok=True)
    fn=os.path.join(OUT,'stl',k+(f'_x{n}' if n>1 else '')+'.stl')
    t.export(fn)
    ext=t.bounds[1]-t.bounds[0]
    info.append(dict(pezzo=k,quantita=n,materiale=mat,ingombro_mm=[round(float(e),1) for e in ext],volume_cm3=round(t.volume/1000,2),file=os.path.relpath(fn,OUT)))
# perno: STL singolo; nei 3MF in quantità
def pack(items, W=236, gap=6):
    """items: lista (nome, trimesh). Disposizione a righe; ritorna lista (nome, mesh traslata)."""
    items=sorted(items,key=lambda it:-(it[1].bounds[1][1]-it[1].bounds[0][1]))
    x=y=0; row=0; out=[]
    for nm,t in items:
        e=t.bounds[1]-t.bounds[0]
        if x+e[0]>W: x=0; y+=row+gap; row=0
        tt=t.copy(); tt.apply_translation([-t.bounds[0][0]+x, -t.bounds[0][1]+y, -t.bounds[0][2]])
        out.append((nm,tt)); x+=e[0]+gap; row=max(row,e[1])
    tot=np.vstack([t.vertices for _,t in out]); lo,hi=tot.min(0),tot.max(0)
    off=np.array([128-(lo[0]+hi[0])/2,128-(lo[1]+hi[1])/2,0])
    for _,t in out: t.apply_translation(off)
    assert (hi-lo)[0]<=250 and (hi-lo)[1]<=250, (hi-lo)
    return out, hi-lo
def plate(name, spec):
    items=[]
    for k,n in spec:
        base=k.split('/')[-1]
        for i in range(n): items.append((f'{base}_{i+1}' if n>1 else base, meshes[k]))
    out,ext=pack(items)
    sc=trimesh.Scene()
    for nm,t in out: sc.add_geometry(t,node_name=nm,geom_name=nm)
    fn=os.path.join(OUT,'3mf',name); os.makedirs(os.path.dirname(fn),exist_ok=True)
    sc.export(fn)
    print(name,'ingombro',ext.round(1),len(out),'pezzi')
    return out
P1=plate('1_provino_snodo.3mf',[('provino/provino_forcelle',1),('provino/provino_leva_gioco_02',1),('provino/provino_leva_gioco_03',1),('provino/provino_leva_gioco_04',1),('comuni/perno_a_scatto',4)])
P2=plate('2_pinocchio_corpo_PLA.3mf',[('pinocchio/testa',1),('pinocchio/busto',1),('pinocchio/coscia',2),('pinocchio/gamba_con_piede',2),('pinocchio/braccio',2),('pinocchio/avambraccio',2),('pinocchio/mano_destra',1),('pinocchio/mano_sinistra',1),('pinocchio/naso_corto',1),('pinocchio/naso_medio',1),('pinocchio/naso_lungo_con_foglia',1)])
P3=plate('3_bilancino_e_perni_PETG.3mf',[('bilancino/asta',1),('bilancino/barra_testa',1),('bilancino/bilanciere_ginocchia',1),('bilancino/gancio',1),('bilancino/pettine_fermafili',1),('comuni/perno_a_scatto',14)])
P4=plate('4_dima_anellini_filo.3mf',[('dima/dima_anellini_filo',1)])
json.dump(info,open('/home/claude/pin/info.json','w'),indent=1)
import pickle; pickle.dump(dict(P1=P1,P2=P2,P3=P3,P4=P4),open('/home/claude/pin/plates.pkl','wb'))
for i in info: print(i)
