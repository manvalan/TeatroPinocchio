# -*- coding: utf-8 -*-
import math
S=3.6
def P(x,y,z):
    return (60+ (x + y*1.3)*S, 670 - (z + y*0.75)*S)
out=[]
def L(a,b,c="#555",w=1.2,d=None,op=1):
    (x1,y1),(x2,y2)=P(*a),P(*b)
    da=f' stroke-dasharray="{d}"' if d else ''
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{da} opacity="{op}"/>')
def poly(pts,fill,stroke="none",op=1,w=1):
    s=" ".join(f"{P(*p)[0]:.1f},{P(*p)[1]:.1f}" for p in pts)
    out.append(f'<polygon points="{s}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" opacity="{op}"/>')
def box(x0,y0,z0,dx,dy,dz,fill,stroke="#6b3d14",op=1):
    x1,y1,z1=x0+dx,y0+dy,z0+dz
    poly([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],fill,stroke,op)   # top
    poly([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],fill,stroke,op)   # front
    poly([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],fill,stroke,op)   # side
def T(x,y,z,t,c="#1d1a17",s=11,anchor="start",b=False):
    px,py=P(x,y,z); fw=' font-weight="bold"' if b else ''
    out.append(f'<text x="{px:.1f}" y="{py:.1f}" fill="{c}" font-size="{s}" text-anchor="{anchor}"{fw}>{t}</text>')
def C(x,y,z,r,fill):
    px,py=P(x,y,z); out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{fill}"/>')

W,D=160,50; HR=110
# floor / stage
poly([(0,0,0),(W,0,0),(W,D,0),(0,D,0)],"#e9dcc8","#6b3d14")
poly([(30,0,0),(130,0,0),(130,45,0),(30,45,0)],"#d7c2a2","#6b3d14")
# backdrop
poly([(30,47,0),(130,47,0),(130,47,62),(30,47,62)],"#cfe3ea","#1f6f8b",0.6)
# posts
for x in (0,W):
    for y in (0,D):
        box(x-2,y-2,0,4,4,HR,"#c9a57a")
# side rails (cremagliere)
for x in (0,W):
    box(x-2.5,-2,HR,5,D+4,3,"#b08050")
    for i in range(0,D+1,3):
        L((x-2.5,i,HR+3),(x+2.5,i,HR+3),"#6b3d14",0.6)
# lanes
lanes=[(6,48,66,"#c8102e","Pinocchio"),(17,92,70,"#3fa7d6","Fata"),(28,66,66,"#6b4f2a","Geppetto"),(39,118,66,"#e07a2e","Volpe")]
for k,(y,xc,zc,col,name) in reversed(list(enumerate(lanes))):
    # bridge bar
    box(-3,y-2,HR+3,W+6,4,3,"#d9a066")
    # post centrale
    box(79,y+3,HR+6,2,2,22,"#d9a066")
    C(80,y+5,HR+28,3.5,"#1f6f8b")
    # winches (boxes) and motor ponte
    box(8,y-3,HR+6,6,6,5,"#3a3a3a"); box(146,y-3,HR+6,6,6,5,"#3a3a3a"); box(88,y-3,HR+6,6,6,5,"#3a3a3a")
    box(66,y-3,HR+6,8,6,3,"#1f6f8b")  # electronics
    box(40,y-3,HR+6,6,6,5,"#555")      # motore ponte
    # pulleys at ends
    C(1,y,HR+2,3,"#b3261e"); C(159,y,HR+2,3,"#b3261e")
    # cables
    L((1,y,HR+2),(xc-6,y+2,zc+3),"#b3261e",1.3)
    L((159,y,HR+2),(xc+6,y+2,zc+3),"#b3261e",1.3)
    L((80,y+5,HR+28),(xc,y+4,zc+3),"#1f6f8b",1.3)
    # carriage
    box(xc-8,y-1,zc,16,8,3,"#f1c27d","#6b3d14")
    # strings + puppet
    for dx in (-4,0,4):
        L((xc+dx,y+2,zc),(xc+dx*0.6,y+2,20),"#777",0.6)
    box(xc-2.5,y+1,14,5,2,7,col,"none")
    C(xc,y+2,23,4,"#e8b98a")
    box(xc-2.2,y+1,0,1.8,2,14,"#2e6fb5","none"); box(xc+0.4,y+1,0,1.8,2,14,"#2e6fb5","none")
    T(W+10,y,HR+3,f"Ponte {k+1}",s=10,b=True)
# valance (cielo) front
poly([(30,0,60),(130,0,60),(130,0,74),(30,0,74)],"#8e1b1b","#5a0f0f",0.9)
T(80,0,65,"cielo (nasconde i carrelli)",c="#fff",s=10,anchor="middle")
for x in (30,130):
    box(x-2,-1,0,4,2,74,"#8e1b1b","#5a0f0f",0.9)
# labels
T(W+8,D,HR-14,"cremagliera laterale",c="#6b3d14",s=10)
T(80,40,HR+38,"rinvio centrale (terzo cavo)",c="#1f6f8b",s=10,anchor="middle")
T(80,-14,-60,"boccascena 100 × 60 cm · palco 45 cm · larghezza 160 cm · altezza ~1,3 m sopra il palco",c="#6b625a",s=11,anchor="middle")
iso='<svg width="790" height="564" viewBox="0 0 980 700" font-family="DejaVu Sans">'+"\n".join(out)+'</svg>'

# ---------- Ponte: vista dall'alto e sezione
def ponte_top():
    s=4.6; ox=50; oy=110
    o=[]
    X=lambda x: ox+x*s
    o.append(f'<text x="{ox}" y="20" font-weight="bold" font-size="13">Ponte corsia – vista dall\'alto (misure in cm)</text>')
    # rails
    for x in (0,160):
        o.append(f'<rect x="{X(x)-10}" y="{oy-50}" width="20" height="160" fill="#b08050" opacity="0.5"/>')
    o.append(f'<text x="{X(0)}" y="{oy+125}" text-anchor="middle" font-size="9.5" fill="#6b3d14">cremagliera sx</text><text x="{X(160)}" y="{oy+125}" text-anchor="middle" font-size="9.5" fill="#6b3d14">cremagliera dx</text>')
    # bar
    o.append(f'<rect x="{X(-3)}" y="{oy}" width="{166*s}" height="{4*s}" fill="#d9a066" stroke="#6b3d14"/>')
    # shaft
    o.append(f'<line x1="{X(-1)}" y1="{oy+4*s+8}" x2="{X(161)}" y2="{oy+4*s+8}" stroke="#777" stroke-width="3"/>')
    o.append(f'<text x="{X(100)}" y="{oy+4*s+40}" font-size="9.5" fill="#555">tondino Ø 8 mm (sincronizza i due lati)</text>')
    for x in (0,160):
        o.append(f'<rect x="{X(x)-7}" y="{oy+4*s}" width="14" height="16" fill="#6b3d14"/>')
        o.append(f'<circle cx="{X(x)}" cy="{oy-8}" r="6" fill="#444"/><circle cx="{X(x)}" cy="{oy+4*s+30}" r="6" fill="#444"/>')
    o.append(f'<text x="{X(3)}" y="{oy+4*s+46}" font-size="9.5">pignone + rotelle 608</text>')
    # winches
    for x,lab in ((11,"argano sx"),(149,"argano dx"),(91,"argano centrale")):
        o.append(f'<rect x="{X(x)-14}" y="{oy-30}" width="28" height="28" fill="#3a3a3a"/><circle cx="{X(x)}" cy="{oy-16}" r="9" fill="#d9a066"/>')
        o.append(f'<text x="{X(x)}" y="{oy-36}" text-anchor="middle" font-size="9.5">{lab}</text>')
    # end pulleys + cable along
    for x in (1,159):
        o.append(f'<circle cx="{X(x)}" cy="{oy+2*s}" r="5" fill="#b3261e"/>')
    o.append(f'<line x1="{X(11)}" y1="{oy-16}" x2="{X(1)}" y2="{oy+2*s}" stroke="#b3261e" stroke-width="1.5"/>')
    o.append(f'<line x1="{X(149)}" y1="{oy-16}" x2="{X(159)}" y2="{oy+2*s}" stroke="#b3261e" stroke-width="1.5"/>')
    # motor ponte + belt
    o.append(f'<rect x="{X(43)-14}" y="{oy-30}" width="28" height="28" fill="#555"/><text x="{X(43)}" y="{oy-36}" text-anchor="middle" font-size="9.5">motore ponte</text>')
    o.append(f'<line x1="{X(43)}" y1="{oy-2}" x2="{X(43)}" y2="{oy+4*s+8}" stroke="#1d1a17" stroke-width="4" stroke-dasharray="2,2"/>')
    o.append(f'<text x="{X(45)}" y="{oy+4*s+-2}" font-size="9" fill="#333">cinghia GT2</text>')
    # electronics + post
    o.append(f'<rect x="{X(70)-22}" y="{oy-34}" width="44" height="32" fill="#1f6f8b"/><text x="{X(70)}" y="{oy-20}" fill="#fff" text-anchor="middle" font-size="9">scheda</text><text x="{X(70)}" y="{oy-9}" fill="#fff" text-anchor="middle" font-size="9">ponte</text>')
    o.append(f'<rect x="{X(79)}" y="{oy+4*s}" width="{2*s}" height="{5*s}" fill="#d9a066" stroke="#6b3d14"/><circle cx="{X(80)}" cy="{oy+4*s+5*s}" r="5" fill="#1f6f8b"/>')
    o.append(f'<text x="{X(77)}" y="{oy+4*s+5*s+4}" text-anchor="end" font-size="9.5" fill="#1f6f8b">montante + rinvio centrale (5 cm verso il fondo)</text>')
    # drag chain
    o.append(f'<path d="M{X(30)},{oy} q 0,-40 -60,-45" stroke="#888" stroke-width="5" fill="none" stroke-dasharray="4,2"/><text x="{X(18)}" y="{oy-62}" font-size="9" fill="#666">catena portacavi (24 V)</text>')
    # dims
    o.append(f'<line x1="{X(0)}" y1="{oy+160}" x2="{X(160)}" y2="{oy+160}" stroke="#333" marker-start="url(#a)" marker-end="url(#a)"/><text x="{X(80)}" y="{oy+174}" text-anchor="middle" font-size="10">160 cm (boccascena 100 + quinte 2 × 30)</text>')
    o.append(f'<text x="{X(80)}" y="{oy+190}" text-anchor="middle" font-size="9.5" fill="#6b625a">↑ pubblico (davanti) — il ponte scorre avanti/indietro, perpendicolare al foglio dell\'altra vista ↓ fondo</text>')
    return '<svg width="840" height="320" viewBox="0 0 840 320" font-family="DejaVu Sans"><defs><marker id="a" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,4 L8,0 L8,8z" fill="#333"/></marker></defs>'+"".join(o)+'</svg>'

def ponte_sez():
    o=['<text x="10" y="18" font-weight="bold" font-size="13">Sezione laterale (estremità del ponte)</text>']
    # rail + rack
    o.append('<rect x="20" y="150" width="340" height="26" fill="#b08050"/><text x="190" y="196" text-anchor="middle" font-size="9.5" fill="#6b3d14">listello laterale con cremagliera stampata (spezzoni da 20 cm)</text>')
    for i in range(24): o.append(f'<rect x="{24+i*14}" y="142" width="7" height="8" fill="#6b3d14"/>')
    # pinion and wheels
    o.append('<circle cx="160" cy="128" r="16" fill="none" stroke="#444" stroke-width="5"/><circle cx="160" cy="128" r="4" fill="#777"/><text x="232" y="138" font-size="9.5">← pignone sul tondino Ø 8</text>')
    o.append('<circle cx="110" cy="140" r="9" fill="#444"/><circle cx="210" cy="140" r="9" fill="#444"/><text x="40" y="132" font-size="9.5">rotelle 608</text>')
    # bridge end block
    o.append('<rect x="95" y="80" width="130" height="34" fill="#d9a066" stroke="#6b3d14"/><text x="160" y="101" text-anchor="middle" font-size="9.5">testata del ponte (PETG)</text>')
    o.append('<circle cx="250" cy="110" r="8" fill="#b3261e"/><line x1="250" y1="118" x2="250" y2="230" stroke="#b3261e" stroke-width="1.5"/><text x="242" y="232" text-anchor="end" font-size="9.5" fill="#b3261e">cavo portante verso il carrello</text>')
    o.append('<text x="262" y="108" font-size="9.5" fill="#b3261e">rinvio 623ZZ</text>')
    return '<svg width="380" height="250" viewBox="0 0 380 250" font-family="DejaVu Sans">'+"".join(o)+'</svg>'

def argano():
    o=['<text x="10" y="18" font-weight="bold" font-size="13">Argano (uno per cavo)</text>']
    o.append('<rect x="30" y="60" width="80" height="80" fill="#3a3a3a"/><text x="70" y="104" fill="#fff" text-anchor="middle" font-size="10">NEMA17</text>')
    o.append('<rect x="110" y="88" width="20" height="24" fill="#999"/>')
    o.append('<rect x="130" y="70" width="90" height="60" rx="4" fill="#d9a066" stroke="#6b3d14"/>')
    for i in range(10): o.append(f'<line x1="{136+i*8}" y1="70" x2="{140+i*8}" y2="130" stroke="#6b3d14" stroke-width="1"/>')
    o.append('<text x="175" y="150" text-anchor="middle" font-size="9.5">tamburo Ø 30 mm, gola elicoidale</text>')
    o.append('<line x1="200" y1="70" x2="260" y2="40" stroke="#b3261e" stroke-width="1.5"/><text x="262" y="38" font-size="9.5" fill="#b3261e">filo PE 0,3 mm</text>')
    o.append('<rect x="225" y="60" width="10" height="80" fill="#c9a57a" stroke="#6b3d14"/><text x="240" y="125" font-size="9.5">supporto con cuscinetto</text>')
    o.append('<text x="20" y="180" font-size="9.5" fill="#6b625a">94 mm di filo per giro · 0,03 mm per micropasso</text>')
    return '<svg width="380" height="200" viewBox="0 0 380 200" font-family="DejaVu Sans">'+"".join(o)+'</svg>'

def carrello():
    o=['<text x="10" y="18" font-weight="bold" font-size="13">Carrello – vista di fronte (misure in mm, scala circa 1:1,5)</text>']
    s=2.4; ox=60; oy=150
    o.append(f'<rect x="{ox}" y="{oy}" width="{160*s}" height="{14*s}" rx="6" fill="#f1e6d6" stroke="#6b3d14" stroke-width="2"/>')
    # servos side view with pulleys
    for i,x in enumerate((15,40,65,95,120,145)):
        o.append(f'<rect x="{ox+(x-6)*s}" y="{oy+14*s}" width="{12*s}" height="{22*s}" fill="#3a6ea5"/>')
        o.append(f'<circle cx="{ox+x*s}" cy="{oy+14*s+22*s+8}" r="{10*s/1.4}" fill="none" stroke="#d9a066" stroke-width="4"/>')
        o.append(f'<line x1="{ox+(x+7)*s}" y1="{oy+14*s+22*s+8}" x2="{ox+(x+7)*s}" y2="{oy+170}" stroke="#555"/>')
    # pettine
    o.append(f'<rect x="{ox}" y="{oy+150}" width="{160*s}" height="8" fill="#6b625a"/><text x="{ox+160*s+8}" y="{oy+157}" font-size="9.5">pettine guidafili</text>')
    o.append(f'<text x="{ox+160*s/2}" y="{oy+190}" text-anchor="middle" font-size="9.5" fill="#555">ai fili della marionetta (testa, mani, schiena, ginocchia)</text>')
    # pile + scheda on top
    o.append(f'<rect x="{ox+55*s}" y="{oy-26}" width="{50*s}" height="26" fill="#5b8c3a"/><text x="{ox+80*s}" y="{oy-9}" text-anchor="middle" fill="#fff" font-size="9.5">4 × AAA NiMH</text>')
    o.append(f'<rect x="{ox+110*s}" y="{oy-12}" width="{35*s}" height="12" fill="#1f6f8b"/><text x="{ox+127*s}" y="{oy-16}" text-anchor="middle" font-size="9" fill="#1f6f8b">scheda C6</text>')
    # hooks
    for x,c,lab in ((0,"#b3261e","gancio cavo sx"),(160,"#b3261e","gancio cavo dx"),(80,"#1f6f8b","gancio cavo centrale")):
        hx=ox+x*s
        o.append(f'<circle cx="{hx}" cy="{oy-(36 if x==80 else 4)}" r="6" fill="none" stroke="{c}" stroke-width="3"/>')
        if x==80:
            o.append(f'<line x1="{hx}" y1="{oy-42}" x2="{hx+10}" y2="{oy-90}" stroke="{c}" stroke-width="1.5"/><rect x="{hx-4}" y="{oy-30}" width="8" height="30" fill="#c9a57a"/>')
        else:
            dx=-60 if x==0 else 60
            o.append(f'<line x1="{hx}" y1="{oy-10}" x2="{hx+dx}" y2="{oy-80}" stroke="{c}" stroke-width="1.5"/>')
        o.append(f'<text x="{hx}" y="{oy-(100 if x==80 else 86)}" text-anchor="middle" font-size="9.5" fill="{c}">{lab}</text>')
    o.append(f'<line x1="{ox}" y1="{oy+215}" x2="{ox+160*s}" y2="{oy+215}" stroke="#333" marker-start="url(#b)" marker-end="url(#b)"/><text x="{ox+80*s}" y="{oy+230}" text-anchor="middle" font-size="10">circa 160 mm</text>')
    o.append(f'<text x="{ox+160*s+8}" y="{oy+60}" font-size="9.5">servo MG90S con</text><text x="{ox+160*s+8}" y="{oy+73}" font-size="9.5">puleggia stampata</text><text x="{ox+160*s+8}" y="{oy+86}" font-size="9.5">(7° servo dietro)</text>')
    return '<svg width="560" height="400" viewBox="0 0 560 400" font-family="DejaVu Sans"><defs><marker id="b" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,4 L8,0 L8,8z" fill="#333"/></marker></defs>'+"".join(o)+'</svg>'

def gancio():
    o=['<text x="10" y="18" font-weight="bold" font-size="13">Gancio a sgancio rapido</text>']
    o.append('<line x1="80" y1="30" x2="80" y2="80" stroke="#b3261e" stroke-width="1.5"/><circle cx="80" cy="88" r="9" fill="#b3261e"/><text x="96" y="92" font-size="9.5">pallina stampata sul cavo</text>')
    o.append('<rect x="40" y="110" width="80" height="40" fill="#f1e6d6" stroke="#6b3d14"/><path d="M70,110 L70,128 a10,10 0 1 0 20,0 L90,110" fill="#fff" stroke="#6b3d14"/><text x="128" y="134" font-size="9.5">asola a buco di serratura</text><text x="128" y="148" font-size="9.5">sul carrello + clip di sicurezza</text>')
    o.append('<text x="10" y="180" font-size="9.5" fill="#6b625a">In quinta: il carrello si appoggia sulla culla,</text><text x="10" y="194" font-size="9.5" fill="#6b625a">si infilano le 3 palline e si chiude la clip.</text>')
    return '<svg width="300" height="210" viewBox="0 0 300 210" font-family="DejaVu Sans">'+"".join(o)+'</svg>'

html=f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>Disegno di massima carrello / ponte</title>
<style>@page{{size:A4 landscape;margin:10mm}}body{{font-family:"DejaVu Sans",Arial;color:#1d1a17;font-size:9.5pt}}
h1{{color:#b3261e;font-size:17pt;margin:0}}.sub{{color:#6b625a;margin:1mm 0 2mm}}.pg{{page-break-after:always}}.row{{display:flex;gap:6mm;align-items:flex-start}}
.leg span{{display:inline-block;margin-right:5mm}}.sw{{display:inline-block;width:10px;height:10px;margin-right:2px;vertical-align:middle}}</style></head><body>
<div class="pg"><h1>Marionette robotiche – disegno di massima</h1><div class="sub">Vista d'insieme: 4 ponti corsia mobili, 4 personaggi in scena · non in scala esatta · 12/12/2026</div>
<div style="text-align:center">{iso}</div>
<div style="color:#6b625a;font-size:9pt">Boccascena 100 × 60 cm · palco profondo 45 cm (profondità disegnata allungata per chiarezza) · larghezza 160 cm · altezza ~1,3 m sopra il palco</div><div class="leg"><span><i class="sw" style="background:#b3261e"></i>cavi portanti (sx/dx)</span><span><i class="sw" style="background:#1f6f8b"></i>terzo cavo (rinvio centrale)</span><span><i class="sw" style="background:#d9a066"></i>ponte in legno</span><span><i class="sw" style="background:#3a3a3a"></i>argani NEMA17</span><span><i class="sw" style="background:#f1c27d"></i>carrello</span></div></div>
<div class="pg"><h1>Ponte corsia</h1><div class="sub">Listello di legno 160 cm con 3 argani, motore di traslazione, scheda ponte; scorre su due cremagliere laterali comuni a tutti i ponti</div>
{ponte_top()}<div class="row">{ponte_sez()}{argano()}</div></div>
<div><h1>Carrello-bilancino</h1><div class="sub">Uno per personaggio, stampato in PETG · 7 servo (Fata 5, Grillo 3) · si aggancia ai 3 cavi del ponte con ganci rapidi</div>
<div class="row">{carrello()}{gancio()}</div>
<p style="font-size:9pt;color:#6b625a">Disegno di massima per discutere l'idea: le misure definitive arrivano con i modelli 3D della fase 1 (carrello) e 2 (ponte).</p></div>
</body></html>'''
open('/mnt/project-files/animatronica/disegno_massima.html','w').write(html)
