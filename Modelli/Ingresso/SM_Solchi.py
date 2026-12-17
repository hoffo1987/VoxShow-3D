"""Sculture di parete. Un disco inciso e, al rientro, il disegno del portone.

Coordinate rispetto al centro del pavimento. Le frecce indicano l'ingresso
dalle due direzioni di arrivo. Le tacche distinguono i due lati.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

BRASS, INK, FELT = "MI_Ottone", "MI_Metallo", "MI_Tela"


def build(name):
    m = Model()
    # Disco di riferimento su un passaggio di feltro, con etichetta smaltata.
    cx,cz = -153,174
    def cut(slot, r,y,d,inner=0):
        if inner:
            m.collar(slot,(cx,y-d*.5,cz),(0,-1,0),r,inner,d,96)
        else:
            m.rod(slot,(cx,y,cz),(cx,y-d,cz),r,96)
    cut("MI_Noce",51,309.5,4)
    cut(BRASS,50,305.6,1)
    cut(FELT,48,304.8,1.3)
    cut(INK,43,303.7,2.4)
    cut(BRASS,43.2,302.8,2,41.85)
    for i,r in enumerate((16,18.3,25.6,26.8,29,33,37,39.4)):
        cut(BRASS if i in (0,3,7) else "MI_Noce",r,301.4,.51,r-.34)
    cut("MI_Argilla",14,301.4,.87)
    cut(BRASS,12.6,300.63,.32,11.7)
    cut("MI_Avorio",3.9,300.63,.46)
    cut(INK,1.6,300.2,.3)
    # Quattro gruppi di punti sull'etichetta e un pennello di riflessi sul disco.
    for i in range(13):
        t = i*.167+.58
        x,z = cx+8*math.cos(t),cz+8*math.sin(t)
        m.rod(BRASS,(x,300.6,z),(x,300,z),.42,8)
    for s in (-1,1):
        for j in range(6):
            a = .84+j*.053
            p = 18.2+1.6*abs(2-j)
            q = 40-1.6*abs(j-3)
            m.rod("MI_Ocra",(cx+p*s*math.cos(a),300.76,cz+p*s*math.sin(a)),
                  (cx+q*s*math.cos(a),300.76,cz+q*s*math.sin(a)),.3,8)

    # Pannelli sul retro dell'imbotte. I montanti e i due archi riprendono
    # i vetri del portone. Profili senza testo o marchi ripetuti.
    for s in (-1,1):
        def p(u,v,d=1):
            return 379+d,s*(455-u),161+v
        def stroke(slot,u,v,a,b,r):
            m.rod(slot,p(u,v),p(a,b),r,12)
        for z in (-65,65):
            stroke(BRASS,-99,z,99,z,.66)
        for d,r,inner,slot in ((.1,53,0,"MI_Noce"),(2,52,49,BRASS),(2.5,48.5,0,FELT)):
            if inner:
                m.collar(slot,p(-28,0,d),(1,0,0),r,inner,2.2,64)
            else:
                m.rod(slot,p(-28,0,d-1),p(-28,0,d+1.2),r,64)
        for k in (-1,1):
            u = -28+k*13.4
            # Montanti e traverse
            m.box(BRASS,p(u,0,4),(1.6,25.2,64),.65)
            m.box(INK,p(u,0,5),(1.1,22.4,61),.38)
            m.box("MI_Opale",p(u,3,6),(17.2,44,1.4),8.56,.45,6,(90,0,90))
            m.box(BRASS,p(u,-24,6),(1.6,18,4),.52)
            m.rod(BRASS,p(u-k*8,-11,7),p(u-k*8,9,7),1.46,12)
        stroke(BRASS,39,0,99,0,2.7)
        for k in (-1,1):
            stroke(BRASS,99,0,77,k*21,2.64)
        for i in range(4 if s==1 else 6):
            z = (i-1.5 if s==1 else i-2.5)*7.4
            stroke("MI_Ocra",-108,z,-89-abs(z)*.26,z,1.25)
    return m.finish(name,18000)


if __name__=="__main__":
    export_static(__file__,build)
