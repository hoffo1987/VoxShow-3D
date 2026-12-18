"""Morsetto sul piatto, montante fisso e primo perno della postazione."""

import sys
from math import cos, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from braccio import (BASE, BLACK, BRASS, ENAMEL, INK, RED, RUBBER, STEEL, UP,
                     box, cylinder, finish, guide, knurl, pivot, pivot_hull, socket)
from comune import Model
from microfonia import export_audio


def casting(m):
    """Ganasce rinforzate al tallone. Il dorso si ferma a X=27, esterno al piatto."""
    rings = []
    for x, width, height in ((25, 3.17, 2.7), (25.13, 3.4, 2.89), (25.32, 3.5, 2.96),
                             (26.86, 3.5, 2.96), (27.28, 3.5, 2.87), (29.81, 3.5, 1.52),
                             (30.4, 3.5, 1.36), (34.43, 3.5, 1.36),
                             (34.83, 3.34, 1.27), (35, 3.1, 1.06)):
        ring = []
        for i, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(6):
                a = (i+j/5)*tau/4
                ring.append((x, sy*(width-.31)+.31*cos(a),
                             .5*height+sz*(.5*height-.31)+.31*sin(a)))
        rings.append(ring)
    m.loft(BLACK, rings)
    m.box(BLACK, (26, 0, 5), (2, 6.99, 6.1), .43, .23, 6)
    m.box(BLACK, (30, 0, 8.623), (10, 7, 2.354), .865, .265, 6)
    # Le coste del pattino di gomma toccano il piano superiore a 72,8 mm.
    m.box(RUBBER, (31.08, 0, 7.409), (6.98, 6.43, .18), .52, .064, 5)
    for i in range(-5, 6):
        m.box(RUBBER, (31.08, i*.549, 7.329), (6.78, .422, .098), .18, .043, 3)
    for sign in (-1, 1):
        m.box(BLACK, (26, sign*3.47, 4.86), (1.41, 5.42, .199), .644, .085, 6, (90, 0, 0))
        m.box(ENAMEL, (26, sign*3.554, 4.86), (1.17, 5.04, .144), .53, .067, 6, (90, 0, 0))
        for h in (2.94, 6.78):
            socket(m, (26, sign*3.604, h), (0, sign, 0), .33, BRASS)
        m.box(ENAMEL, (30.4, sign*3.469, 8.624), (7.41, 1.24, .17), .58, .08, 6, (90, 0, 0))
        m.box(BRASS, (30.38, sign*3.541, 8.624), (6.22, .102, .066), .048, .02, 3, (90, 0, 0))
    # Coperchio del dorso. La placchetta smaltata porta il marchio a sette barre del leggio.
    m.rod(BRASS, (24.78, 0, 4.94), (25.1, 0, 4.94), 1.545, 48)
    m.rod(BLACK, (24.723, 0, 4.94), (24.9, 0, 4.94), 1.37, 48)
    for i, height in enumerate((.4, .81, 1.21, .71, 1.56, .89, .38)):
        m.box(INK, (24.725, (i-3)*.286, 4.94), (.14, height, .055), .067, .019, 3, (90, 0, 90))
    for y in (-2.47, 2.47):
        for h in (2.92, 6.96):
            socket(m, (25.003, y, h), (-1, 0, 0), .372)
    for x in (26.45, 33.55):
        for y in (-2.03, 2.03):
            m.collar(RUBBER, (x, y, 9.81), UP, .603, .37, .1, 32)
            socket(m, (x, y, 9.838), UP, .485)


def spindle(m):
    """Vite trapezia, piattello orientabile e manubrio scorrevole fra due fermi."""
    def turn(slot, sections, sides=36):
        m.tube(slot, [(32, 0, h, r) for h, r in sections], sides)

    turn(BLACK, [(-.595, 1.13), (-.54, 1.257), (-.415, 1.321), (.12, 1.321)])
    turn(BRASS, [(-.826, .939), (-.73, 1.09), (-.571, 1.09), (-.515, 1.)], 6)
    turn(BRASS, [(1.26, 1.054), (1.452, 1.054), (1.549, .93), (1.61, .857)])
    turn(STEEL, [(-4.42, .457), (2.13, .457), (2.34, .526), (2.53, .53)])
    # Passo di 1,6 mm, filetto continuo fino all'interno della chiocciola.
    for start, count in ((-4.219, 22), (1.485, 4)):
        rings = []
        for i in range(count*24+1):
            a = tau*i/24
            z = start+.16*i/24
            rings.append([(32+r*cos(a), r*sin(a), z+d)
                          for r, d in ((.444, -.063), (.444, .063), (.54, .021), (.54, -.021))])
        m.loft(STEEL, rings, False)
    # Il piattello snodato poggia sotto il piano a quota 32 mm.
    turn(BLACK, [(2.116, .632), (2.229, .755), (2.38, .755), (2.564, .919)])
    turn(STEEL, [(2.359, .803), (2.48, .945), (2.61, 1.472),
                 (2.74, 1.605), (2.876, 1.605), (2.942, 1.52)])
    turn(RUBBER, [(2.87, 1.501), (2.952, 1.601), (3.133, 1.601), (3.2, 1.54)])
    turn(BLACK, [(-5.726, .571), (-5.645, .753), (-5.51, .843), (-4.375, .843),
                 (-4.271, .809), (-4.116, .602)])
    knurl(m, (32, 0, -4.376), UP, .889, .371, 34, BRASS)
    socket(m, (32, 0, -5.69), (0, 0, -1), .405)
    # Barra trasversale decentrata con arresti in gomma alle estremità.
    def at(t):
        return 32+.8*t, .6*t, -5.079

    m.rod(STEEL, at(-2.01), at(4.416), .222, 24)
    for sign, t in ((-1, -1.874), (1, 4.28)):
        m.collar(BRASS, at(sign*.846), (.8, .6, 0), .387, .234, .227, 24)
        m.tube(RUBBER, [(*at(t+sign*d), r) for d, r in (
            (-.285, .301), (-.206, .419), (-.13, .464), (.242, .464), (.337, .392), (.39, .243))], 24)
        m.rod(ENAMEL, at(t), at(t+sign*.137), .474, 24)


def post(m):
    """Supporto rotante, anello di frizione, passacavi e attacco del primo perno."""
    def turn(slot, sections):
        m.tube(slot, [(30, 0, h, r) for h, r in sections], 56)

    turn(BLACK, [(9.62, 2.623), (9.825, 2.839), (10.13, 2.839), (10.25, 2.688),
                 (10.485, 2.53), (12.827, 2.53), (13.046, 2.45), (13.732, 1.691), (14.03, 1.532)])
    turn(STEEL, [(9.836, 2.841), (9.903, 2.884), (10.006, 2.884), (10.039, 2.841)])
    knurl(m, (30, 0, 10.891), UP, 2.686, .841, 84, BRASS)
    turn(ENAMEL, [(11.276, 2.521), (11.362, 2.557), (12.75, 2.557), (12.853, 2.515)])
    for i in range(-7, 8):
        a = i*tau/56
        x, y = 30+2.555*sin(a), -2.555*cos(a)
        m.rod(RED if i == 0 else INK, (x, y, 11.51), (x, y, 12.134 if i%3 == 0 else 11.83), .033, 8)
    m.box(RED, (30, -2.668, 10.976), (.186, .49, .113), .085, .036, 3, (90, 0, 0))
    # Boccola inclinata sulla prima curva del cavo, dietro il montante.
    m.collar(BLACK, (30, 2.493, 11.984), (0, .86, .51), .669, .434, .461, 32)
    m.collar(RUBBER, (30, 2.657, 12.08), (0, .86, .51), .571, .42, .201, 32)
    turn(BLACK, [(13.708, 1.494), (41.67, 1.494), (42.68, 1.05), (44.24, 1.05)])
    for h in (14.166, 41.45):
        turn(ENAMEL, [(h-.333, 1.47), (h-.24, 1.58), (h+.23, 1.58), (h+.328, 1.47)])
        turn(BRASS, [(h-.107, 1.579), (h-.067, 1.619), (h+.067, 1.619), (h+.107, 1.579)])
    for h in (14.798, 15.15, 15.502, 40.78):
        m.collar(STEEL, (30, 0, h), UP, 1.554, 1.483, .132, 48)
    for h in (18, 38.5):
        m.collar(BLACK, (30, 0, h), UP, 1.562, 1.463, 1.54, 48)
        guide(m, (30, 2, h), UP)
        for side in (-1, 1):
            m.collar(ENAMEL, (30, 0, h+side*.584), UP, 1.571, 1.532, .17, 48)
            socket(m, (30+side*1.548, 0, h), (side, 0, 0), .295, BRASS)
    turn(STEEL, [(42.267, 1.19), (42.38, 1.263), (42.735, 1.095), (42.938, 1.077)])
    pivot(m, BASE)


def build(name):
    m = Model()
    casting(m)
    spindle(m)
    post(m)
    jaws = [((30, 0, 1.5), (10, 7, 3)),
            ((30, 0, 8.555), (10, 7, 2.49)),
            ((26, 0, 5), (2, 7, 6))]
    hulls = [box(center, size) for center, size in jaws]
    hulls.extend((cylinder((30, 0, 9.8), (30, 0, 13.46), 2.57),
                  cylinder((30, 0, 13.46), (30, 0, 43.94), 1.56),
                  pivot_hull(BASE)))
    return finish(m, name, hulls)


if __name__ == "__main__":
    export_audio(__file__, build)
