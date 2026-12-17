"""Maschera fonoassorbente e guide perimetrali. Pivot al centro dei 1120 × 630 cm utili."""

from math import cos, sin, tau
from pathlib import Path
import sys

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


wood, black, rubber = "MI_Noce", "MI_Tela", "MI_Metallo"
steel = "MI_Ottone"  # La finitura della sala assegna acciaio satinato a questo slot.
front = (90, 0, 0)


def moulding(m, slot, section, gap=.06):
    """Le quattro barre si incontrano a 45°. Il bordo interno resta nel piano del video."""
    for side in (-1, 1):
        horizontal = section if side > 0 else section[::-1]
        vertical = horizontal[::-1]
        m.loft(slot, [[(end*(560+r-gap), y, side*(315+r)) for r, y in horizontal]
                      for end in (-1, 1)], False)
        m.loft(slot, [[(side*(560+r), y, end*(315+r-gap)) for r, y in vertical]
                      for end in (-1, 1)], False)


def grille(m, x, z):
    """Presa d'aria del carter. Fori passanti da 5 mm con invito smussato."""
    cols, rows = 16, 3
    border = {}
    square = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]

    def edge(u, v, depth):
        key = u, v, depth
        if key not in border:
            border[key] = len(m.vertices)
            m.vertices.append(Vector((x+(u-cols)*.5, depth, z+(v-rows)*.5)))
        return border[key]

    for col in range(cols):
        for row in range(rows):
            u, v = col*2+1, row*2+1
            top, bottom = [[edge(u+a, v+b, depth) for a, b in square] for depth in (-9.72, -9.18)]
            rings = [top]
            for depth, radius in [(-9.72, .319), (-9.63, .25), (-9.18, .25)]:
                rings.append(list(range(len(m.vertices), len(m.vertices)+8)))
                for i in range(8):
                    a = tau*i/8
                    m.vertices.append(Vector((x+(u-cols)*.5+radius*cos(a), depth,
                                              z+(v-rows)*.5+radius*sin(a))))
            rings.append(bottom)
            for outside, inside in zip(rings, rings[1:]):
                for i in range(8):
                    j = (i+1)%8
                    m.face((outside[i], outside[j], inside[j], inside[i]), rubber)
            for i, (a, b) in enumerate(square):
                j = (i+1)%8
                c, d = square[j]
                if (a == c and u+a in (0, 2*cols)) or (b == d and v+b in (0, 2*rows)):
                    m.face((top[i], bottom[i], bottom[j], top[j]), rubber)


def socket(m, x, z):
    # Rondella incassata, testa bombata e impronta esagonale scura.
    m.collar(steel, (x, -8.97, z), (0, 1, 0), .86, .57, .51, 14)
    m.tube(rubber, [(x, -8.56, z, .55), (x, -9.22, z, .61), (x, -9.5, z, .46)], 14)
    m.rod(black, (x, -9.44, z), (x, -9.57, z), .256, 6)


def build(name):
    m = Model()
    # Telaio portante arretrato, bordo assorbente inclinato e guarnizione.
    moulding(m, wood, [(0, 12), (23.3, 12), (24, 11.3), (24, -2.2),
                       (23.4, -2.8), (3, -2.8), (0, .15)], 0)
    moulding(m, black, [(0, .35), (23.9, .35), (23.9, -6.9), (23.6, -7.2),
                        (6.2, -7.2), (4.2, -6.54), (1.2, -1.86), (0, 0)])
    moulding(m, rubber, [(4.6, -6.6), (7.2, -6.6), (7.2, -7.7),
                         (6.88, -7.95), (5.4, -7.95), (4.6, -7.42)])
    # Le gole ai lati delle guide lasciano spazio agli elementi di tensionamento.
    for offset in (13.7, 21.3):
        moulding(m, rubber, [(offset, -7), (offset+1.6, -7), (offset+1.6, -9.21),
                             (offset+1.34, -9.48), (offset+.34, -9.48), (offset, -9.14)])
    moulding(m, steel, [(21.42, -9.18), (21.92, -9.18), (21.92, -9.59), (21.42, -9.59)])
    for side in (-1, 1):
        for i in range(-4, 5):
            x, z = 124*i, side*333.26
            m.box(rubber, (x, -7.95, z), (123.64, 5.52, 1.81), .84, .32, 3, front)
            for u in (-56.7, 56.7):
                socket(m, x+u, z)
            if abs(i) == 4:
                for u in (-8.19, 8.19):
                    m.box(black, (x+u, -8.96, z), (.48, 3.36, .86), rotation=front)
                grille(m, x, z)
        for i in range(-2, 3):
            x, z = side*578.26, 125*i
            m.box(rubber, (x, -7.95, z), (5.52, 124.62, 1.81), .84, .32, 3, front)
            for v in (-57.2, 57.2):
                socket(m, x, z+v)
    m.collision((0, 3, -325), (1168, 10, 18))
    return m.finish(name, 42000)


if __name__ == "__main__":
    export_static(__file__, build)
