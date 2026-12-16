"""Montatura in ottone ripiegata sul piano della regia."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


BRASS = "MI_Ottone"
DARK = "MI_Noce"
PAPER = "MI_Avorio"
INK = "MI_Metallo"


def build(name):
    """Cerchi in ottone con ponte nasale e stanghette ripiegate."""
    m = Model()
    for s in (-1, 1):
        m.collar(DARK, (s*3.23, 0, .93), (0, 0, 1), 2.5, 2.19, .38, 72)
        m.collar(BRASS, (s*3.23, 0, 1.07), (0, 0, 1), 2.51, 2.39, .14, 72)
        m.collar(BRASS, (s*3.23, 0, .93), (0, 0, 1), 2.23, 2.13, .28, 72)
        m.box(DARK, (5.94*s, .36, .88), (1.12, .62, .68), .18, .12, 4)
        m.box(BRASS, (6.24*s, .36, .61), (.39, .57, .81), .15, .09, 4)
        m.rod(BRASS, (6.05*s, .36, 1.17), (6.05*s, .36, 1.31), .179, 16)
        m.box(INK, (6.05*s,.36,1.32), (.27,.055,.05), rotation=(0,0,s*34))
        # Le due aste passano una sopra all'altra. Le punte tornano sul piano.
        z = .36+s*.189
        m.tube(INK, [(s*x,y,h,.109) for x,y,h in (
            (6.24,.36,.35), (5.93,.36,z), (5.35,.27,z), (4.8,.14,z), (-3.05,-.65,z))], 12)
        m.tube(DARK, [(s*x,y,h,r) for x,y,h,r in (
            (-2.62,-.60,z,.15), (-3.31,-.76,z,.15), (-3.81,-.93,.28,.16),
            (-4.19,-1.28,.19,.19), (-4.47,-1.81,.18,.18), (-4.65,-2.16,.19,.15),
            (-4.69,-2.27,.20,.09))], 12)
        m.box(PAPER, (s*.89,-.39,.68), (.35,.97,.45), .159,.13,4, (0,s*22,s*19))
    for y,z,r in ((.8,.95,.135), (.36,.94,.085)):
        m.tube(BRASS, [(x,y+dy,z,r) for x,dy in (
            (-1.09,-.08), (-.6,.04), (-.29,.16), (0,.18), (.29,.16), (.6,.04), (1.09,-.08))], 12)

    m.collision((0,0,.7), (13,5,1.4))
    return m.finish(name, 10000)


if __name__ == "__main__":
    export_static(__file__, build)
