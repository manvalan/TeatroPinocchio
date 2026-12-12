import controller as C, provino as Pv
from parts import *
from lib import *
r=C.rod(); b=C.head_bar(); k=C.rocker(); h=C.hook(); cm=C.comb()
for n,m in dict(rod=r,bar=b,rocker=k,hook=h,comb=cm).items():
    print(n, m.status(), round(m.volume(),1), [round(v,1) for v in m.bounding_box()])
print('rod^bar',(r^b).volume(),'rod^rocker',(r^k).volume(),'rod^hook',(r^h).volume(),'bar^hook',(b^h).volume())
def rotx(m,xc,y,z,a): return m.translate((-xc,-y,-z)).rotate((a,0,0)).translate((xc,y,z))
print('rocker tilt',[(a,round((rotx(k,C.X_ROCK,0,C.PIVOT_H,a)^r).volume(),2)) for a in (10,20,25,28,30,32,35,40)])
print('hook tilt',[(a,round((rotx(h,C.X_HOOK,0,C.PIVOT_H,a)^r).volume(),2)) for a in (1,2,3,5)])
# provino: leve nelle forcelle
fb=Pv.fork_block()
print('fork',fb.status(),[round(v,1) for v in fb.bounding_box()])
for i in range(3):
    t=Pv.VARS[i][0]; xc=Pv.PITCH*(i+.5)
    lv=Pv.lever(i).translate((xc-t/2,Pv.AX_Y,0))
    print('lev',i,[(a,round((rotx(lv,0,Pv.AX_Y,Pv.AX_Z,a)^fb).volume(),2)) for a in (0,-60,-90,60,90)])
