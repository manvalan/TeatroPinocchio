from parts import *
from lib import *
import controller as C, provino as Pv, dima as Dm
def flat_x(m):  # pezzo sottile in X -> spessore in verticale
    return drop(m.rotate((0,90,0)))
def print_parts():
    S = {}
    S['pinocchio/testa'] = (drop(head()),1,'PLA')
    S['pinocchio/busto'] = (to_print_back(torso()),1,'PLA')
    S['pinocchio/coscia'] = (to_print_back(thigh()),2,'PLA')
    S['pinocchio/gamba_con_piede'] = (to_print_back(shin()),2,'PLA')
    S['pinocchio/braccio'] = (to_print_back(upper_arm()),2,'PLA')
    S['pinocchio/avambraccio'] = (to_print_back(forearm()),2,'PLA')
    S['pinocchio/mano_destra'] = (to_print_back(hand(+1)),1,'PLA')
    S['pinocchio/mano_sinistra'] = (to_print_back(hand(-1)),1,'PLA')
    S['pinocchio/naso_corto'] = (drop(nose(10)),1,'PLA')
    S['pinocchio/naso_medio'] = (drop(nose(22)),1,'PLA')
    S['pinocchio/naso_lungo_con_foglia'] = (drop(nose(36,True)),1,'PLA')
    S['comuni/perno_a_scatto'] = (drop(snap_pin()),1,'PETG')
    S['bilancino/asta'] = (drop(C.rod()),1,'PETG')
    S['bilancino/barra_testa'] = (drop(C.head_bar()),1,'PETG')
    S['bilancino/bilanciere_ginocchia'] = (flat_x(C.rocker()),1,'PETG')
    S['bilancino/gancio'] = (flat_x(C.hook()),1,'PETG')
    S['bilancino/pettine_fermafili'] = (drop(C.comb()),1,'PETG')
    S['dima/dima_anellini_filo'] = (drop(Dm.dima()),1,'PLA o PETG')
    S['provino/provino_forcelle'] = (drop(Pv.fork_block()),1,'PLA o PETG')
    for i in range(3):
        S['provino/provino_leva_gioco_0%d'%(i+2)] = (drop(Pv.lever(i)),1,'PLA o PETG')
    return S
