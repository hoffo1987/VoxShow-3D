"""Passatoia antracite con bordo a coste e segnapasso schermati."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, black, lamp = "MI_Ottone", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"


def build(name):
    m = Model()
    m.box(velvet, (0, 0, -1.45), (176, 77, 2.9))

    # Soglia incassata con tre file di inserti in gomma a dorso bombato.
    m.box(black, (0, -30, .015), (157.4, 4.65, .15), .64, .06, 3)
    for row in (-1, 0, 1):
        for j in range(-6, 7):
            x = j*12.05
            y = -30+row*1.35
            m.loft(black, [[(x+u, y+v*scale, .072+h*scale)
                            for v, h in [(-.44, 0), (.44, 0), (.385, .133),
                                         (.22, .21), (0, .234), (-.22, .21), (-.385, .133)]]
                           for u, scale in [(-5.83, .4), (-5.58, 1), (5.58, 1), (5.83, .4)]])
    # Rilievi continui sul paragradino fra i due diffusori.
    for y in (-36.4, -35.6, -34.8):
        m.rod(black, (-58, y, .025), (58, y, .025), .145, 8)
    for side in (-1, 1):
        # Bordatura in nastro ribattuto, cuciture longitudinali e risvolto a coste.
        m.box(black, (side*86, 0, .05), (3, 77, .23), .6, .1)
        m.box(piping, (side*81.5, 3, .04), (5.4, 70.7, .145), .57, .06, 3)
        for x in (79.08, 83.91):
            m.rod(piping, (side*x, -32.1, .12), (side*x, 38, .12), .17, 7)
        for j in range(40):
            y = -31.8+j*1.75
            for x in (79.61, 83.38):
                m.rod(velvet, (side*x, y, .12), (side*x, y+.96, .12), .093, 4)
        for x in (80.89, 81.5, 82.11):
            m.rod(piping, (side*x, -32, .109), (side*x, 38, .109), .117, 6)
        x = side*74
        m.box(black, (x, -35, .22), (27, 5, .43), 2, .15, 2)
        m.box(lamp, (x, -35, .48), (20, 2, .21), .8, .08, 2)
        for d in (-1, 1):
            m.box(gold, (x, -35+d*1.35, .47), (21.5, .39, .14))
            m.rod(gold, (x+11.7*d, -35, .39), (x+11.7*d, -35, .55), .51, 8)
            m.box(black, (x+d*6.6, -35, .55), (.35, 2.42, .24))
    m.box(gold, (0, -38, -1.6), (176, 1.3, 2.8), .48, .31, 2)
    m.collision((0, 0, -1.5), (176, 77, 3))
    return m.finish(name, 6500)


if __name__ == "__main__":
    export_static(__file__, build)
