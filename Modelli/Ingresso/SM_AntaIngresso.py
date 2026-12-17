"""Battente del portone largo 102 cm. Origine a piombo del cardine, anta verso +X."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from math import cos, pi, sin, tau

from SM_Portone import (BRASS, BRONZE, FRONT, HINGE, INK, STATIONS, WOOD,
                        Model, export_static, fan, finish, glazing, reverse, screw, sparkle, tambour)


def pull(m):
    """Maniglione tornito, anima passante e impugnatura affusolata in noce."""
    x = 92.
    # Placca a capsula. Gli attacchi della barra sporgono da due rosette a gradini.
    m.box(BRASS, (x, -3.32, 111), (12, 118, 1.22), 5.94, .31, 5, FRONT)
    m.box(INK, (x, -3.97, 111), (9.9, 115.9, .16), 4.9, steps=5, rotation=FRONT)
    # Cerchiatura a filo, rondelle lavorate e vite a taglio per lato.
    for side in (-1,1):
        m.rod(BRASS,(x+side*4.11,-4.05,73),(x+side*4.11,-4.05,149),.135,8)
    for s in (-1, 1):
        z = 111.+s*43.
        screw(m,x,-4.05,111.+s*54.,26*s,.72)
        for u in (-2.96,2.96):
            for d in (-4.2,4.2):
                screw(m,x+u,-4.05,z+d,32*d,.525)
        m.collar(BRASS,(x,-4.14,z),(0,1,0),4.77,4.38,.29,32)
        m.tube(BRASS, [(x, y, z, r) for y, r in (
            (-4., 4.17), (-4.65, 4.17), (-4.95, 3.94), (-5.06, 3.21),
            (-5.47, 3.21), (-5.81, 2.92), (-6.14, 1.56), (-12.35, 1.56))], 16)
        # Terminale tornito e due anelli bruniti sul collo del raccordo.
        m.tube(BRASS, [(x, -12.35, 111+s*d, r) for d, r in (
            (35., 1.91), (35.2, 2.2), (36.2, 2.2), (36.46, 1.96),
            (41., 1.96), (41.45, 2.38), (44.7, 2.38), (45.7, 2.04),
            (46.36, 1.19), (46.57, .33))], 16)
        for d in (37.42, 38.61):
            m.rod(BRONZE, (x, -12.35, 111+s*(d-.18)), (x, -12.35, 111+s*(d+.18)), 2.02, 14)
        # Fini filetti bruniti sul collo del terminale.
        for k in range(4):
            h = 33.25+k*.64
            m.collar(BRASS,(x,-12.35,111+s*h),(0,0,1),2.205,1.88,.34,24)
    m.tube(WOOD, [(x, -12.35, 111+d, r) for d, r in (
        (-35.32, 1.86), (-34.8, 2.02), (-33, 2.16), (-29, 2.18),
        (-17, 1.93), (0, 1.82), (17, 1.93), (29, 2.18),
        (33, 2.16), (34.8, 2.02), (35.32, 1.86))], 16)


def timber_frame(m):
    """I quattro elementi di noce circondano una luce passante.
    I traversi seguono l'arco su entrambe le facce e terminano nei montanti.
    """
    for x,w in ((4.75,9.5),(92.25,19.5)):
        m.box(WOOD,(x,0,110.9),(w,5.6,220.5),.44,.14,4)
    for upper,r,cz in ((False,7.,57.),(True,33.,178.5)):
        rings=[]
        # Campionare sull'angolo mantiene la tangente al raccordo verticale.
        for s in (-1,1):
            for i in range(25):
                a = pi/2*(i/24 if s<0 else 1-i/24)
                x = 46+s*(36.5-r+r*cos(a))
                bottom,top = (cz+r*sin(a),221.15) if upper else (.65,cz-r*sin(a))
                rings.append([(x,y,z) for y,z in ((-2.8,bottom),(2.8,bottom),(2.8,top),(-2.8,top))])
        m.loft(WOOD,rings,False)
    # Scarpa di battuta. Il bordo libero è rifilato sul raggio di
    # rotazione, altrimenti i due spigoli si incrociano nei primi 5°.
    for v in m.vertices:
        if v.x>101.5:
            v.x -= max(0.,((HINGE-v.y)**2-12.)/202.)
    m.collision((50.815,-HINGE,110.9),(101.63,5.6,220.5))


def molding(m):
    # Il listello sagomato è incassato in una sottile battuta in bronzo.
    for x in (4.38,99.87):
        m.box(BRONZE,(x,-2.81,116),(2.14,.36,201.6),.165,steps=2)
        m.box(BRASS,(x,-3.02,116),(.82,.43,201),.19,steps=2)
        for z in (18.,216.):
            screw(m,x,-3.23,z,x+z,.48)
    for x in (14.5,77.5):
        sparkle(m,x,205,2.78,3.54,5.62)
    for z,h in ((108.,.55),(111.,1.62),(114.,.55)):
        m.box(BRASS,(46,-4.23,z),(73.4,.74,h),.145,steps=2)
    fan(m,46.,178.5,30.54,4.17,10)
    # Coppie di montanti a scalare, fino al piede del vetro.
    for side in (-1,1):
        for dx,z in ((29.6,178.5),(26.3,154.)):
            u = 46.+side*dx
            m.rod(BRASS,(u,-4.06,54.1),(u,-4.06,z),.38,10)
            m.rod(BRASS,(u,-4.06,53.35),(u,-4.06,57.4),.84,12)
            if dx<29:
                m.rod(BRASS,(u,-4.06,153.4),(u,-4.06,155.),.79,12)
                m.rod(BRASS,(u,-4.06,154.),(46.+side*29.6,-4.06,161.),.38,10)
    tambour(m,51,18.5,46,91.,23,2.8)
    m.box(BRASS,(51,-3.14,7.5),(100.5,13.,.86),1.31,.23,3,FRONT)
    m.box(BRONZE,(51,-3.09,15.12),(100.5,.76,1.02))
    for x in (4.,28.,51.,74.,98.):
        for z in (3.41,11.59):
            screw(m,x,-3.57,z,x-z)


def hinges(m):
    # L'asse coincide con l'origine XY dell'oggetto dopo la traslazione.
    # Fra la parte rotante e ciascuna boccola si lasciano 1,3 mm.
    for z in STATIONS:
        m.box(BRONZE,(3.7,3.14,z),(6.88,.75,15.32),.25,steps=2)
        m.box(BRASS,(2.27,4.76,z),(2.86,2.66,7.84),.59,steps=3)
        m.collar(BRASS,(0,HINGE,z),(0,0,1),1.32,.642,8.5,24)
        for dz in (-3.38,3.38):
            m.collar(BRONZE,(0,HINGE,z+dz),(0,0,1),1.37,1.3,.28,24)
        for dz in (-5.85,0,5.85):
            m.rod(BRASS,(5.34,3.5,z+dz),(5.34,3.74,z+dz),.69,14)
            m.box(INK,(5.34,3.756,z+dz),(.86,.06,.142),rotation=(0,35,0))


def build(name):
    m = Model()
    timber_frame(m)
    glazing(m,46,50,211.5,73,33,7,23,2.8,True)
    molding(m)
    reverse(m,lambda:molding(m))
    pull(m)
    reverse(m,lambda:pull(m))
    hinges(m)
    # Tutta la geometria visibile ruota con il foro dei cardini. Il volume
    # UCX è già stato costruito con la stessa eccentricità.
    for vertex in m.vertices:
        vertex.y -= HINGE
    return finish(m,name)


if __name__ == "__main__":
    export_static(__file__, build)
