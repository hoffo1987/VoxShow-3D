"""Partitura del banco. Due battute in tre quarti, origine sul muro al centro del pannello."""

import sys
from math import atan2, cos, degrees, hypot, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


CASE = "MI_Noce"
GOLD = "MI_Ottone"
FELT = "MI_Petrolio"
WOOD = "MI_Legno"
DARK = "MI_Metallo"
FRONT = (90, 0, 0)


def curve(a, b, c, d, n=8):
    """Tratto di Bézier nel piano XZ. La terza coordinata regola lo spessore del segno."""
    return [tuple((1-t)**3*u+3*t*(1-t)**2*v+3*t*t*(1-t)*w+t**3*q
                  for u, v, w, q in zip(a, b, c, d))
            for t in (i/n for i in range(n))]


def clef(m):
    # La spirale abbraccia la seconda riga (sol). Il terminale poggia
    # sopra il gambo, che assottiglia il tratto nel passaggio dell'occhiello.
    mark = [
        *curve((-4,-21,1.8), (-6,-26,1), (6,-29,.8), (4,-18,.72)),
        *curve((4,-18,.72), (1,-5,.74), (-7,18,.66), (1,25,1.08), 14),
        *curve((1,25,1.08), (4,28,1.3), (6.2,21,1.7), (4,16,1.68)),
        *curve((4,16,1.68), (.8,8,2.1), (-10,4,2.1), (-10,-4,1.68), 12),
        *curve((-10,-4,1.68), (-10,-19,.72), (9,-18,.96), (9,-7,1.44), 14),
        *curve((9,-7,1.44), (9,3,2.04), (-5,2,2.29), (-4,-6,1.52), 12),
        *curve((-4,-6,1.52), (-4,-8,.98), (-2,-9,.73), (-1,-9,.47), 5),
        (-1,-9,.32)]
    m.tube(GOLD, [(x-47,-8.04,z,r) for x,z,r in mark], 12)
    m.rod(GOLD, (-51,-6.11,-21), (-51,-9.93,-21), 2.45, 24)
    # Il tempo è inciso a mano come una coppia di numeri smaltati.
    three = [
        *curve((-3,10,.89), (0,15,1), (7,9,1), (0,7,.94)),
        *curve((0,7,.94), (7,6,1), (0,-1,1), (-3,4,.89)), (-3,4,.89)]
    m.tube(GOLD, [(x-30,-7.7,z,r) for x,z,r in three], 10)
    m.tube(GOLD, [(-29,-7.7,-2,.87), (-34,-7.7,-9,.87), (-26,-7.7,-9,.87)], 10)
    m.rod(GOLD, (-29,-7.7,-2), (-29,-7.7,-12.1), .87)


def note(m, x, z, end, hollow=False):
    """Testa ovale inclinata con bordo stondato. Il foro della minima attraversa il metallo."""
    def oval(y, a, b):
        return [(x+.94*u-.34*v, y, z+.34*u+.94*v)
                for t in (i*tau/28 for i in range(28)) for u,v in [(a*cos(t), b*sin(t))]]

    profile = [(-5.96,4.27,2.89), (-6.39,4.64,3.27), (-8.93,4.64,3.27), (-9.38,4.31,2.94)]
    if hollow:
        profile += [(-9.38,2.99,1.56), (-9.02,2.76,1.29), (-5.96,2.76,1.29)]
    m.loft(GOLD, [oval(*p) for p in profile], closed=hollow)
    stem = x+(3.89 if end>z else -3.89)
    m.rod(GOLD, (stem,-7.86,z), (stem,-7.86,end), .74, 12)
    return stem, end


def beam(m, a, b):
    dx, dz = b[0]-a[0], b[1]-a[1]
    m.box(GOLD, (a[0]+dx/2,-7.86,a[1]+dz/2), (hypot(dx,dz)+1.4,2.84,1.9),
          .57, .22, 2, (90,-degrees(atan2(dz,dx)),0))


def pipes(m, side):
    # Canne alle due estremità del campo. Ogni bocca attraversa tutto
    # il legno fino al feltro. Il bordo in ottone risvolta nel foro.
    for i in range(13):
        x, z = (i-6)*8.6, side*34
        relief = 6.1+1.79*(.5+.5*cos(.48*i-.7*side))
        sections = []
        for y, r in ((-4.01,0), (-relief,0), (-relief,1.64), (-4.01,1.64)):
            ring = []
            for j in range(12):
                u, v = cos(j*tau/12), sin(j*tau/12)
                k = max(abs(u),abs(v))
                ring.append((x+(r*u if r else 4.19*u/k), y, z+(r*v if r else 3.19*v/k)))
            sections.append(ring)
        m.loft(WOOD, sections, False, closed=True)
        m.collar(GOLD, (x,-relief,z), (0,1,0), 2.09, 1.49, .47, 12)

    # La canna sottile riprende la linea dell'ottone sul bordo del banco.
    m.box(WOOD, (0,-5.22,side*40.48), (111.6,3.61,2.61), 1.75, .41, 5, FRONT)
    m.rod(GOLD, (-53,-6.49,side*40.48), (53,-6.49,side*40.48), .49)
    for x in (-62.,62.):
        m.collar(GOLD, (x,-5.19,side*34), (0,1,0), 3.42, 2.4, 2.3, 24)
        m.rod(DARK, (x,-4,side*34), (x,-6.5,side*34), 1.97, 16)
        m.box(GOLD, (x,-6.53,side*34), (2.37,.36,.19), .16, steps=2, rotation=(90,side*34,0))


def build(name):
    m = Model()
    m.box(CASE, (0,-1.9,0), (144,96,3.8), 11.6, .77, 9, FRONT)
    m.box(GOLD, (0,-3.59,0), (140.6,92.6,1.31), 10., .33, 9, FRONT)
    m.box(FELT, (0,-4,0), (138.6,90.6,1.45), 9., .51, 9, FRONT)
    for s in (-1, 1):
        pipes(m,s)

    # Righi su distanziatori bruniti, con doppia barra finale.
    for i in range(-2,3):
        m.rod(GOLD, (-61,-5.84,i*7), (61,-5.84,i*7), .44)
        for s in (-1,1):
            m.rod(DARK, (s*61,-4.21,i*7), (s*61,-6.17,i*7), .82)
    for x, w in ((-61,.78), (14,.83), (56,.71), (60,2.16)):
        m.box(GOLD, (x,-6.16,0), (w,28.72,1.22), .32, .14, 2, FRONT)

    clef(m)
    # Sol-la, do tenuto. Si-re, ritorno sul sol.
    beam(m, note(m,-19,-7,13.5), note(m,-8,-3.5,17.))
    note(m,4,3.5,-18.,True)
    beam(m, note(m,24,0,-20.), note(m,35,7,-14.5))
    note(m,46,-7,16.,True)
    return m.finish(name, 15000)


if __name__ == "__main__":
    export_static(__file__, build)
