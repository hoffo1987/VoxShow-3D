"""Applique a canne opaline, raggiera di ottone e smalto in rilievo su pannello fonoassorbente."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    # Il bordo arrotondato lascia una fuga nel rivestimento della parete.
    front = (90,0,0)
    for mat, w, h, y, r in [(wood,297,246,0,24), (gold,289,238,-5,21),
                            ("MI_Parete",286,235,-8,20)]:
        m.box(mat,(0,y,125),(w,h,7),r,1.6,6,front)
    for s in (-1,1):
        for i in range(3):
            m.tube(gold, [(s*x,-12,z,1.23 if i == 0 else .58)
                          for x,z in [(36,12+6*i),(109-6*i,12+6*i),(130-6*i,33+6*i),
                                      (130-6*i,214-6*i),(115-6*i,229-6*i),(0,229-6*i)]], 7)
    for i in range(-8,9):
        a = i*pi/21
        length = 94+42*cos(a)**2-13*(i%2)
        def edge(r,t,d):
            return sin(t)*r,d,75+cos(t)*r
        # Faccette sfalsate tra un raggio e l'altro.
        p = [edge(26,a,-14),edge(length-15,a+.071,-14),edge(length,a,-14),edge(length-15,a-.071,-14)]
        m.loft("MI_Smalto" if i%2 else wood, [p, [(x,-17,z) for x,y,z in p]],False)
        m.rod(gold,edge(24,a,-17),edge(length,a,-17),1.3,8)
        m.rod(gold,edge(length+7,a,-12),edge(length+7,a,-16),2.3,8)
    for r in (38,55,72):
        m.tube(gold, [(sin(i*.068)*r,-18,75+cos(i*.068)*r,1.2) for i in range(-18,19)], 8)
    for i in range(-3,4):
        x = i*7.7
        z = 162-14*abs(i)
        m.rod(gold,(x,-26,72),(x,-26,z+1),4.15,12)
        m.tube(lamp, [(x,-29,h,r) for h,r in [(76,4),(z-4,4),(z-1,3.3),(z,1)]], 14)
    for z, r in [(42,5),(48,10),(56,13),(69,29),(73,32),(78,32),(81,30)]:
        m.rod(gold,(0,-24,z),(0,-24,z+4),r,28)
    m.tube(black, [(0,-24,45,6),(0,-24,61,17),(0,-24,72,30)],32)
    for j in range(3):
        m.box(gold,(0,-17,41-7*j),(12-3*j,12-3*j,4),2,.7,3,front)
    m.collision((0,-6,125),(297,18,246))
    return m.finish(name, 17000)


if __name__ == "__main__":
    export_static(__file__, build)
