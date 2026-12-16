"""Spia indipendente dalla luce d'ambiente. Lettere disegnate per la lente."""

import sys
from math import cos, pi, sin
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def glyph(m, x, outline, hole=(), split=1):
    """Estrude il glifo. Le due facce piane si dividono ai lati del foro."""
    slot = "MI_Avorio"
    x += 1.16  # Allineamento ottico del gruppo, compreso il piede della R.
    if not hole:
        m.loft(slot, [[(x+u, y, 8+v) for u, v in outline] for y in (-3.96, -4.15)], False)
        return
    edges = []
    for loop in (outline, hole):
        first = len(m.vertices)
        n = len(loop)
        for y in (-3.96, -4.15):
            m.vertices.extend(Vector((x+u, y, 8+v)) for u, v in loop)
        for i in range(n):
            a, b = first+i, first+(i+1) % n
            side = (a, b, b+n, a+n)
            m.face(side if loop is outline else reversed(side), slot)
        edges.append((list(range(first, first+n)), list(range(first+n, first+2*n))))
    for face in (0, 1):
        a, b = [pair[face] for pair in edges]
        for cap in (a[:split+1]+[b[1], b[0]], a[split:]+[a[0], b[0]]+b[:0:-1]):
            m.face(cap if face else reversed(cap), slot)


def oval(r):
    # La O ha fianchi dritti e spalle circolari, come le finestre della luce.
    ring = [(sx*.72+r*cos(a), sy*1.62+r*sin(a))
            for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1)))
            for a in ((i-1+j/4)*pi/2 for j in range(5))]
    return ring[-1:]+ring[:-1]


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, .65, 8), (49, 16, 6.7), 2.7, 1.3, 9, front)
    m.box("MI_Metallo", (0, -2.6, 8), (47.92, 14.92, 1.07), 2.24, .24, 9, front)
    m.box("MI_InOnda", (0, -2.95, 8), (46, 13, 2.1), 1.8, .6, 9, front)
    glyph(m, -16.83, oval(2.39), oval(.91))
    glyph(m, -9.04, [(-3, -3.92), (-1.52, -3.92), (-1.52, 1.39), (1.51, -3.92),
                     (3, -3.92), (3, 3.92), (1.52, 3.92), (1.52, -1.39),
                     (-1.51, 3.92), (-3, 3.92)])
    glyph(m, 2.15, [(-3.44, -3.92), (-1.84, -3.92), (-1.29, -2.17), (1.29, -2.17),
                    (1.84, -3.92), (3.44, -3.92), (.88, 3.92), (-.88, 3.92)],
          [(-.93, -.8), (.93, -.8), (0, 2.19)], split=5)
    glyph(m, 8, [(-.79, -3.92), (.79, -3.92), (.79, 3.92), (-.79, 3.92)])
    glyph(m, 14.28, [(-2.87, -3.92), (-1.36, -3.92), (-1.36, -.81), (-.12, -.81),
                      (1.57, -3.92), (3.33, -3.92), (1.41, -.58), (2.24, -.1),
                      (2.74, .6), (2.9, 1.48), (2.75, 2.43), (2.28, 3.19),
                      (1.51, 3.72), (.51, 3.92), (-2.87, 3.92)],
          [(-1.36, .55), (.48, .55), (1.08, .81), (1.36, 1.51),
           (1.11, 2.21), (.52, 2.5), (-1.36, 2.5)], split=6)
    # Doppia battuta con un profilo lucido attorno alla lente e un secondo
    # profilo sul corpo, indipendenti dalla tinta attiva della spia.
    m.box("MI_Ottone", (0, -3.08, 8), (47.71, 14.66, 1.12), 2.16, .34, 9, front)
    m.box("MI_Metallo", (0, -3.18, 8), (46.74, 13.82, 1.21), 1.93, .26, 9, front)
    m.box("MI_Ottone", (0, 1.8, 8), (49.1, 15.93, .29), 2.74, .11, 9, front)
    for sign in (-1, 1):
        # Due spie circolari incassate ai lati del testo: la stessa lente
        # dell'insegna affiora dal pozzetto di metallo.
        x = sign*21.02
        m.collar("MI_Metallo", (x,-3.96,8), (0,1,0), 1.32, .91, .27, 32)
        m.collar("MI_Ottone", (x,-4.06,8), (0,1,0), 1.11, .87, .12, 32)
        m.rod("MI_InOnda", (x,-3.93,8), (x,-4.11,8), .81, 32)
        for z in (4.4, 11.6):
            x = 23.26 * sign
            m.rod("MI_Ottone", (x, -3.55, z), (x, -3.88, z), .36, 18)
            m.rod("MI_Metallo", (x, -3.85, z), (x, -3.94, z), .18, 6)
        # La luce attraversa le feritoie anche vista di fianco.
        m.box("MI_InOnda", (24.43*sign, .13, 8), (8.47, 2.8, .36), .57, .13, 4, (0, 90, 0))
        for i in range(7):
            m.box("MI_Metallo", (24.58*sign, .13, 4.4+i*1.2), (.74, 3.08, .74), .26, .12, 2)
    # Due cerniere sotto la cassa trattengono il frontale apribile.
    for x in (-15, 15):
        m.box("MI_Metallo", (x, -2.35, .89), (6.28, 1.44, 1.36), .43, .23, 4)
        m.rod("MI_Ottone", (x-3.39, -2.72, .62), (x+3.39, -2.72, .62), .39, 20)
        for u, v in ((-3.14,-1.62),(-1.51,1.51),(1.62,3.14)):
            m.rod("MI_Metallo", (x+u, -2.72, .62), (x+v, -2.72, .62), .57, 20)
    return m.finish(name, 10500)


if __name__ == "__main__":
    export_static(__file__, build)
