"""Bobina traforata e freccia verso il cinema. Origine al centro del segno, a muro."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from insegna import Model, arrow, curve, export_static, mounts, plate


def circle(x, z, radius, sides):
    return [(x+radius*cos(a), z+radius*sin(a)) for a in (i*tau/sides for i in range(sides))]


def build(name):
    m = Model()
    x = -33
    angles = [pi/2+i*tau/5 for i in range(5)]
    holes = [circle(x, 0, 7.6, 24)]
    holes += [circle(x+34*cos(a), 34*sin(a), 14.8, 36) for a in angles]
    plate(m, circle(x, 0, 59, 88), holes)
    # I distanziatori rimangono dietro i raggi pieni. La coda della
    # pellicola si stacca dal disco e si incurva leggermente verso il basso.
    mounts(m, ((x+43*cos(a+pi/5), 43*sin(a+pi/5)) for a in angles))
    tail = [
        *curve((-3.2, -57.7), (8, -52.1), (21, -51.7), (35.4, -53.6)),
        (35.4, -53.6),
        *curve((35, -59), (21, -57.7), (9, -58.3), (-3.2, -59)),
        (-3.2, -59),
    ]
    plate(m, tail, bevel=.27)
    mounts(m, ((13, -56.2), (30, -55.6)))
    arrow(m, 1)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
