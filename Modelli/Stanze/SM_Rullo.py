"""Bobina da 36 cm. Le finestre sono ritagliate direttamente nei due dischi."""

import sys
from math import cos, radians, sin
from mathutils import Vector
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def flange(m, y):
    """Ogni mezzo settore va dal centro della finestra al centro del raggio."""
    silver = "MI_Alluminio"
    profiles = []
    for z in (y - .44, y + .44):
        def point(radius, angle):
            a = radians(angle + 6)
            m.vertices.append(Vector((radius*cos(a), z, 18+radius*sin(a))))
            return len(m.vertices)-1

        outer = [point(18, i*12) for i in range(30)]
        inner = [point(4.8, i*30) for i in range(12)]
        # Aperture trilobate, strette alla radice e raccordate alla corona.
        arc = [(15.7, 0), (15.7, 21), (15.65, 40), (15, 47),
               (13.7, 49), (7.5, 40), (6.6, 28), (6.35, 0)]
        holes = []
        for k in range(3):
            loop = [point(r, 120*k+a) for r, a in arc]
            loop += [point(r, 120*k-a) for r, a in arc[-2:0:-1]]
            holes.append(loop)
            for sign in (-1, 1):
                cap = [outer[(10*k+i*sign) % 30] for i in range(6)]
                cap += [inner[(4*k+i*sign) % 12] for i in (2, 1, 0)]
                cap += [loop[(sign*i) % 14] for i in range(7, -1, -1)]
                m.face(cap if (z < y) == (sign > 0) else cap[::-1], silver)
        profiles.append([outer, inner[::-1]] + [h[::-1] for h in holes])
    for front, back in zip(*profiles):
        for i in range(len(front)):
            m.face((front[i-1], back[i-1], back[i], front[i]), silver, True)


def build(name):
    m = Model()
    for y in (-2.5, 2.5):
        flange(m, y)
    m.collar("MI_Metallo", (0, 0, 18), (0, 1, 0), 16.95, 4.6, 4.14, 24)
    # Mozzo in ottone con foro passante da 34 mm per il perno da 30 mm.
    m.collar("MI_Ottone", (0, 0, 18), (0, 1, 0), 4.94, 1.7, 6, 12)
    m.box("MI_Ottone", (-16.95, 0, 18), (.85, 4.08, 4.4))
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
