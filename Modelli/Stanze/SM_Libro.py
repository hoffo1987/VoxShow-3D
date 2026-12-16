"""Edizione rilegata di VOX, con fregio in lamina, nervature e segnalibro di seta."""

import sys
from math import cos, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


TEAL = "MI_Petrolio"
PAPER = "MI_Avorio"
BRASS = "MI_Ottone"
HONEY = "MI_Ocra"
INK = "MI_Schermo"


def build(name):
    m = Model()
    # I piatti avanzano di qualche millimetro sul taglio delle pagine.
    for z in (.154, 2.71):
        m.box(TEAL, (.21,0,z), (18.58,24,.264), .32,.061,5)
    for i in range(12):
        m.box(PAPER, (.09,.027*cos(3*i),.27+(i+.5)*.194),
              (17.96+.057*sin(i*1.41),22.25,.2), .11,.034,3)
    # Costa tonda, nervature in ottone ripiegate sui due lati e capitello.
    m.box(TEAL, (-8.91,0,1.43), (1.12,24,2.81), .53,.32,6)
    for y in (-10.12,-9.65,9.65,10.12):
        m.box(BRASS, (-8.91,y,1.439), (1.18,.216,2.86), .088,.06,3)
    for side in (-1,1):
        m.rod(HONEY, (-8.43,side*11.18,.33), (-8.43,side*11.18,2.55), .129,12)
        for k in range(8):
            m.collar(PAPER, (-8.43,side*11.18,.53+.26*k), (0,0,1), .15,.11,.075,12)
    # Titolo impresso a caldo sul dorso. Si legge anche a volume chiuso, da sinistra.
    for side in (-1, 1):
        m.box(BRASS, (-9.475,2.19+.28*side,1.44), (.048,.21,1.64),
              rotation=(-side*21,0,0))
        m.box(BRASS, (-9.475,-2.19,1.44), (.048,.21,1.81), rotation=(side*34,0,0))
        for bar in range(-2,3):
            m.box(BRASS, (-9.475,side*6.92+.32*bar,1.44), (.048,.154,1.54-.52*abs(bar)))
    m.collar(BRASS, (-9.475,0,1.44), (1,0,0), .842,.59,.049,32)
    m.box(HONEY, (5,-10.5,1.43), (1.18,3,.064))
    m.box(INK, (5,-11.71,1.432), (1.19,.14,.08))

    for z in (.02,2.85):
        m.box(INK, (-7.92,0,z), (.124,22.72,.059), .055)
        for y in (-10.45,10.45):
            m.box(BRASS, (.83,y,z), (15.16,.11,.04))
        for x in (-6.77,8.43):
            m.box(BRASS, (x,0,z), (.11,21,.04))
            for y in (-10.45,10.45):
                cx,cy = x+(.57 if x < 0 else -.57), y+(.57 if y < 0 else -.57)
                m.collar(BRASS, (cx,cy,z), (0,0,1), .61,.473,.048,16)
                m.rod(BRASS, (cx,cy,z-.024), (cx,cy,z+.024), .178,12)

    # Un'onda incisa nel disco di copertina. Il lato B riprende i solchi e il marchio.
    for sign, z in ((1,2.86), (-1,.027)):
        for k in range(5):
            r = 5.2+k*.42
            m.collar(BRASS, (.83,2.44,z), (0,0,1), r,r-.105,.047,64)
        m.rod(HONEY, (.83,2.44,z-.025), (.83,2.44,z+.025), 4.77,72)
        for i in range(-10,11):
            height = .54 + (1.-abs(i)/12.)*(4.8*cos(i*1.09)**2+1.35*sin(i*.88)**2)
            m.box(INK, (.83+i*.393,2.44,z+sign*.026), (.237,height,.052), .112,steps=4)
    for s in (-1,1):
        m.box(PAPER, (-5.06+s*.59,-7.16,2.86), (.57,3.54,.064), .09,
              rotation=(0,0,-s*21))
        m.box(PAPER, (2.43,-7.16,2.887+s*.015), (.57,3.94,.09), .09,
              rotation=(0,0,s*34))
    m.collar(PAPER, (-1.52,-7.16,2.86), (0,0,1), 1.77,1.18,.062,48)
    for j in range(5):
        m.box(BRASS, (6.34,-7.16+(j-2)*.73,2.86), (2.72,.13,.062), .06)
    for i in range(13):
        m.box(BRASS, (i*.67-3.18,-7,.016), (.36,.76+2.42*cos(i*.77)**2,.044), .16)
    # Cantonali sul taglio libero, con borchia in smalto.
    for side in (-1,1):
        outline = [(7.04,11.98),(9.05,9.97),(9.48,9.97),(9.48,11.65),
                   (9.17,11.98)]
        for z, sign in ((2.869,1),(.017,-1)):
            m.loft(BRASS, [[(x,y*side,h) for x,y in outline[::side]]
                           for h in (z-.029,z+.029)],False)
            m.rod(TEAL,(8.83,11.30*side,z),(8.83,11.30*side,z+sign*.042),.146,16)
    for v in m.vertices:
        v.z += .025
    m.collision((0,0,1.5), (19,24,3))
    return m.finish(name, 18500)


if __name__ == "__main__":
    export_static(__file__, build)
