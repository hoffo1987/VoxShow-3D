"""Poltrona del cinema. Guscio curvo, imbottiture sagomate e portabicchieri incassati."""

import sys
from math import copysign, cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def backrest(m, slot, rear, profile):
    """Sezioni orizzontali della scocca e dei cuscini, con fianchi avvolgenti."""
    rings = []
    for z, half_width, thickness, padding in profile:
        ring = []
        for i in range(32):
            a = tau*i/32
            u, v = cos(a), sin(a)
            x = half_width*copysign(abs(u)**.46, u)
            y = rear + .176*(z-68) - .0058*x*x
            y += thickness*copysign(abs(v)**.65, v)
            if v < 0:
                y -= padding*(-v)**.45
            ring.append((x, y, z))
        rings.append(ring)
    m.loft(slot, rings)


def build(name):
    m = Model()
    dark, teal, wood, gold = "MI_Metallo", "MI_Petrolio", "MI_Legno", "MI_Ottone"
    m.box(dark, (0, 4, 2), (54, 51, 4), 5, 1, 1)
    start = len(m.vertices)
    m.box(dark, (0, 6, 19), (31, 24, 34), 5, 2)
    for v in m.vertices[start:]:
        v.x *= 1 + .26*((v.z-19)/17)**2
        v.y -= .17*(v.z-19)
    backrest(m, dark, 23, [
        (27, 19, 2, 0), (30, 25, 4, 0), (38, 27, 5, 0), (74, 28, 5, 0),
        (96, 27.5, 5, 0), (103, 26, 4, 0), (108, 21, 3, 0), (109, 16, 2, 0)])
    backrest(m, teal, 15, [
        (38, 18, 3, 0), (41, 24, 5, 1), (48, 26, 6, 2), (56, 26, 6, 3),
        (64, 26, 6, 1.5), (79, 27, 6, .2), (90, 27, 6, 0), (100, 26, 6, 0),
        (105, 23, 5, 0), (108, 19, 4, 0), (109, 15, 2, 0)])
    backrest(m, teal, 9.5, [
        (85, 15, 1.5, 0), (86, 20, 2.4, 0), (90, 23, 4, 0), (96, 24, 5, .5),
        (101, 23, 5, 0), (105, 21, 4, 0), (107, 17, 2.6, 0), (107.5, 13, 1, 0)])

    # Seduta a cascata, con il centro leggermente più basso dei fianchetti.
    m.box(dark, (0, -9, 35), (51, 51, 7), 7, 2)
    start = len(m.vertices)
    m.box(teal, (0, -9, 42), (53, 53, 12), 10, 5.7, 5)
    for v in m.vertices[start:]:
        v.z -= .052*(v.y+9)
    for side in (-1, 1):
        m.box(teal, (side*21, -8, 46), (11, 46, 7), 5.4, 3.4, 3)
        x = side*32
        # Il sostegno si stringe alla cerniera e risale dietro il gomito.
        start = len(m.vertices)
        m.box(dark, (x, 0, 39), (10, 48, 45), 4, 3, 3)
        for v in m.vertices[start:]:
            t = (v.z-16.5)/45
            v.y = 7*(1-t) + v.y*(.55+.45*t)
            if v.y < -15:
                v.z -= .8*(-15-v.y)
        m.box(wood, (x, 2.65, 62), (11, 44.7, 4.5), 5, 2, 4)
        m.rod(dark, (x, 7, 37), (side*38, 7, 37), 6.6, 24)
        m.tube(gold, [(side*37.9, 7, 37, 4.1), (side*38.38, 7, 37, 4.1),
                      (side*38.65, 7, 37, 3.7)], 20)
        m.box(dark, (side*38.64, 7, 37), (4.1, .63, .22),
              .3, steps=2, rotation=(90, 0, 90))
        m.collar(dark, (x, -23.6, 59), (0, 0, 1), 5.1, 4, 9.75, 20)
        m.collar(gold, (x, -23.6, 63.83), (0, 0, 1), 5.24, 3.95, .65, 20)
        m.rod(dark, (x, -23.6, 54), (x, -23.6, 54.45), 5, 20)
        m.collision((x, 0, 55), (10, 50, 15))
    m.collision((0, -5, 23.5), (72, 59, 47))
    m.collision((0, 19, 78), (55, 23, 62))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
