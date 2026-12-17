"""Conchiglie acustiche trasversali del cinema. Sezioni in cm, asse lungo Y."""
from math import cos, sin, tau
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

alloy, shadow, trim = "MI_Ottone", "MI_Tela", "MI_Metallo"
opal, cloth, edge = "MI_Opale", "MI_Petrolio", "MI_Noce"


def build(name):
    m = Model()
    # Due superfici trasversali per campata. La sezione si apre verso il
    # pubblico, l'intradosso scende ai lati e lascia libera la gola luminosa.
    for bay in (-209.75,209.75):
        def surface(u, y):
            k = (y/852)**2
            return bay + u - 53 + 120*k, -19 - 38*k - 32*(u/420+.5)**2

        def section(mat, start, end, lower, upper, radius, left=-846, right=846, steps=56):
            rings = []
            for j in range(steps+1):
                y = left+(right-left)*j/steps
                path = []
                for a,b,da,db in [(start,upper,1,-1),(end,upper,-1,-1),
                                    (end,lower,-1,1),(start,lower,1,1)]:
                    a1=(a+da*radius,b)
                    a2=(a+da*radius*.3,b+db*radius*.3)
                    a3=(a,b+db*radius)
                    for u,z in ((a1,a2,a3) if da*db>0 else (a3,a2,a1)):
                        x,h=surface(u,y)
                        path.append((x,y,h+z))
                rings.append(path)
            # Percorri la sezione dall'alto al basso sul lato posteriore.
            # Il primo punto di ogni raccordo segue il segmento in arrivo.
            m.loft(mat, rings)
        section(trim,-196,197,1,13,3)
        section(edge,-198,199,-1.7,4.7,2.1)
        section(shadow,-201,202,-3.6,.6,1.4)
        section(alloy,193,201,-4.7,-2.5,.75)
        # Rivestimento teso in teli da 1,70 m su centine sagomate.
        for i in range(-5,5):
            section(cloth,-191,162,-7.2,-2.9,1.72,169*i+.46,169*(i+1)-.46,10)
        section(alloy,-194,-192,-6.8,-1.1,.65)
        section(trim,164,188,-5.7,-2.6,.82)
        section(opal,168,181,-6.35,-4.2,.72,-836,836)
        section(alloy,184,190,-7.45,-1.3,1.15)
        section(edge,190,195,-5.31,1.6,1.2)
        for side in (-1,1):
            # Coppie di faretti con anello orientabile, lente arretrata e flangia.
            for k in (3,4):
                y = (k+.5)*169*side
                x,h = surface(52, y)
                z = h-11
                m.rod(trim,(x,y,z),(x,y,z+10),21,32)
                m.collar(alloy,(x,y,z-1),(0,0,1),20.4,16.9,2.8,40)
                m.rod(shadow,(x,y,z-.74),(x,y,z+.25),17.6,32)
                m.collar(trim,(x,y,z-1),(0,0,1),14.7,10.8,3.8,32)
                m.rod(opal,(x,y,z-1.6),(x,y,z-.65),10.4,32)
                for j in range(6):
                    a=tau*j/6
                    u,v=x+18.45*cos(a), y+18.45*sin(a)
                    m.rod(shadow,(u,v,z-2.61),(u,v,z-2),.61,6)
            # Mandata d'aria presso le pareti, con un labbro inclinato.
            m.box(shadow,(bay,side*880,-67),(417,61,17),2,.8)
            for i in range(7):
                m.box(trim,(bay,side*(855+i*8),-76),(410,3.2,6),1,.6,2,(19*side,0,0))
            for i in (-1,1):
                m.box(alloy,(bay+202*i,side*879,-77),(4,57,6),1.2,.45)
    m.collision((0,0,-38),(827,1640,22))
    return m.finish(name,63000)


if __name__ == "__main__":
    export_static(__file__,build)
