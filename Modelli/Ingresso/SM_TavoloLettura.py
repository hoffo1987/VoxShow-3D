"""Tavolo a calice del foyer. Programma di «Il traghetto», matita ed espresso di scena."""

import sys
from math import atan2, cos, degrees, hypot, radians, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD, WALNUT, BRASS = "MI_Legno", "MI_Noce", "MI_Ottone"
PAPER, INK, RUST = "MI_Avorio", "MI_Smalto", "MI_Argilla"
TOP = 47.5


def lathe(m, slot, profile, sides=48, at=(0, 0)):
    m.loft(slot, [[(at[0]+r*cos(a), at[1]+r*sin(a), z)
                   for a in (i*tau/sides for i in range(sides))] for z, r in profile])


def title(m, z):
    """Lettere disegnate per la fascia alta del programma."""
    letters = {
        "I": [[(.45, 0), (.45, 1.65)]],
        "L": [[(.1, 1.65), (.1, 0), (.87, 0)]],
        "T": [[(.03, 1.65), (.91, 1.65)], [(.47, 1.65), (.47, 0)]],
        "R": [[(.09, 0), (.09, 1.65), (.64, 1.65), (.85, 1.43), (.85, 1),
               (.62, .8), (.1, .8)], [(.46, .8), (.9, 0)]],
        "A": [[(.03, 0), (.46, 1.65), (.9, 0)], [(.19, .56), (.74, .56)]],
        "G": [[(.84, 1.52), (.6, 1.65), (.31, 1.65), (.09, 1.43), (.09, .2),
               (.3, 0), (.84, 0), (.84, .71), (.5, .71)]],
        "H": [[(.09, 0), (.09, 1.65)], [(.84, 0), (.84, 1.65)], [(.09, .81), (.84, .81)]],
        "E": [[(.85, 1.65), (.1, 1.65), (.1, 0), (.85, 0)], [(.1, .82), (.69, .82)]],
        "O": [[(.09, .24), (.09, 1.41), (.3, 1.65), (.6, 1.65), (.84, 1.41),
               (.84, .24), (.6, 0), (.3, 0), (.09, .24)]],
    }
    for i, letter in enumerate("IL TRAGHETTO"):
        for stroke in letters.get(letter, ()):
            for (x, y), (u, v) in zip(stroke, stroke[1:]):
                angle = degrees(atan2(v-y, u-x))
                m.box(PAPER, (-7.36+1.25*i+(x+u)/2, 8.82+(y+v)/2, z),
                      (hypot(u-x, v-y)+.13, .179, .032), rotation=(0, 0, angle))


def program(m):
    first = len(m.vertices)
    # Pagine a ventaglio, costa, due punti metallici e il tagliando rimasto fra le pagine.
    m.box(RUST, (0, 0, .051), (17.4, 23.6, .102), .18)
    for i in range(3):
        m.box(PAPER, (.04, .035*i, .16+i*.117), (17.05-.08*i, 23.2, .12),
              .12, rotation=(0, 0, -.45+i*.35))
    m.box(INK, (.03, 0, .494), (17.45, 23.6, .104), .19)
    m.box(RUST, (-8.49, 0, .288), (.61, 23.63, .576), .29, .21)
    for y in (-7.3, 7.3):
        m.rod(BRASS, (-8.57, y-.7, .577), (-8.57, y+.7, .577), .051, 7)
    m.box(RUST, (4.7, -10.73, .247), (4.62, 7.9, .063), .18)
    for x in range(6):
        m.box(PAPER, (3.4+x*.52, -13.1, .286), (.24, 1.42, .036))

    # Copertina in tre inchiostri. Il traghetto passa davanti al sole radente.
    title(m, .554)
    m.box(PAPER, (0, 7.66, .552), (14.63, .074, .036))
    m.rod(RUST, (1.33, 1.35, .543), (1.33, 1.35, .581), 4.93, 52)
    for j in range(4):
        m.box(INK, (1.33, 1.9-j*.98, .584), (10.02, .17+j*.087, .035))
    m.box(PAPER, (.46, -.09, .6), (7.7, 1.45, .05))
    m.box(PAPER, (-.44, 1.06, .6), (3.14, 1, .05))
    m.box(PAPER, (-1.36, 2.4, .6), (.75, 2, .05))
    for j in range(6):
        m.box(INK, (-2.46+j*1.14, -.03, .634), (.78, .68, .029))
    m.loft(PAPER, [[(x, y, z) for x, y in ((-4.1, -3.1), (3.45, -3.1), (6.6, -1.02), (-5.85, -1.02))]
                   for z in (.592, .648)], False)
    for j in range(6):
        m.box(PAPER if j % 2 else RUST, (1.2*sin(2*j), -3.77-.92*j, .558),
              (11.26-1.42*j, .35, .042), .15)
    for j, h in enumerate((.33, .77, 1.51, 1.03, .39)):
        m.box(PAPER, ((j-2)*.49, -10.21, .562), (.224, h, .04), .092)
    a = radians(-11)
    for i in range(first, len(m.vertices)):
        x, y, z = m.vertices[i]
        m.vertices[i] = Vector((-8.45+x*cos(a)-y*sin(a), -2+x*sin(a)+y*cos(a), TOP+z))


def espresso(m):
    at = (12.8, 8.5)
    x, y = at

    def turn(slot, profile):
        lathe(m, slot, [(TOP+z, r) for z, r in profile], 44, at)

    turn(INK, [(0, 4), (.12, 4.36), (.29, 4.48), (.46, 6.46), (.98, 8.23),
               (1.12, 8.35), (1.25, 8.29), (1.34, 8.04), (1.12, 7.4), (.62, 5.34), (.57, 4.97)])
    m.collar(BRASS, (x, y, TOP+1.287), (0, 0, 1), 8.24, 8.03, .134, 48)
    turn("MI_Ceramica", [(.57, 2.35), (.82, 2.47), (1.04, 2.41), (1.23, 2.99),
                         (1.88, 3.78), (2.79, 4.25), (4.22, 4.59), (6.55, 4.73),
                         (6.72, 4.67), (6.77, 4.52), (6.68, 4.35), (5.9, 4.28), (5.69, 4.24)])
    m.tube("MI_Ceramica", [(x+dx, y, TOP+z, r) for dx, z, r in (
        (4.3, 5.51, .65), (5.2, 5.62, .56), (6.14, 5.52, .51), (6.79, 5.11, .51),
        (7.06, 4.48, .54), (6.92, 3.79, .53), (6.29, 3.08, .55), (5.4, 2.52, .56),
        (4.05, 2.39, .62))], 12)
    m.collar(INK, (x, y, TOP+5.95), (0, 0, 1), 4.748, 4.63, .29, 48)
    # Caffè con anello di crema, un cuore di schiuma e una goccia.
    turn(WALNUT, [(5.8, 4.32), (5.95, 4.32)])
    m.collar(WOOD, (x, y, TOP+5.947), (0, 0, 1), 4.29, 3.78, .102, 48)
    heart = [(x+1.85*sin(t)**3, y+.14*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)))
             for t in (tau*i/36 for i in reversed(range(36)))]
    m.loft(PAPER, [[(u, v, TOP+z) for u, v in heart] for z in (5.94, 6.02)], False)
    m.rod(PAPER, (x, y-2.91, TOP+5.94), (x, y-2.91, TOP+6), .189, 12)


def pencil(m):
    def point(t):
        return 10+.53*t, -11.75+.848*t, TOP+.4
    m.tube(RUST, [(*point(t), .4) for t in (-6.6, 6.1)], 6, smooth=False)
    m.tube(WOOD, [(*point(t), r) for t, r in ((6.1, .4), (7.62, .102))], 6, smooth=False)
    m.tube(WALNUT, [(*point(t), r) for t, r in ((7.62, .102), (8.04, .03))], 8)
    m.tube(BRASS, [(*point(t), r) for t, r in ((-7.5, .38), (-7.4, .4), (-6.51, .4), (-6.42, .385))], 14)
    m.tube(PAPER, [(*point(t), r) for t, r in ((-8.22, .21), (-8.14, .341), (-7.48, .345))], 14)


def build(name):
    m = Model()
    # Campana bassa e colonna a calice. I profili concentrici riprendono il piattino.
    lathe(m, WALNUT, [(0, 18), (.23, 18.59), (.74, 19.23), (1.45, 19.4), (1.76, 19.24),
                      (2.25, 18.31), (2.74, 15.62), (3.36, 11.74), (4.41, 8.64),
                      (6, 6.5), (7.6, 5.72), (10, 5.15), (16, 4.04), (27, 3.75),
                      (34.5, 4.83), (39, 6.32), (41, 8.6), (43, 14), (44, 15.2)])
    for z, r, h in ((1.24, 19.48, .49), (7.6, 5.94, .64), (9.1, 5.52, .22), (39, 6.55, .4)):
        m.collar(BRASS, (0, 0, z), (0, 0, 1), r, r-.55, h, 48)
    lathe(m, WOOD, [(43.3, 24.9), (43.46, 25.76), (44.82, 29.09), (45.55, 29.8),
                    (46, 30), (47.16, 30), (47.78, 29.72), (47.98, 29.23), (47.98, 28.83),
                    (47.64, 28.22), (TOP, 27.81)], 88)
    m.collar(BRASS, (0, 0, 46.32), (0, 0, 1), 30.06, 29.85, .44, 88)
    m.collar(WALNUT, (0, 0, TOP-.04), (0, 0, 1), 27.48, 25.9, .16, 88)
    m.collar(BRASS, (0, 0, TOP-.01), (0, 0, 1), 26.82, 26.58, .176, 88)
    program(m)
    espresso(m)
    pencil(m)
    # Tre volumi convessi lasciano libero il vano per i piedi sotto il piano.
    for i, profile in enumerate(([(43.3, 25), (45.8, 30), (47.98, 30)],
                                 [(5, 6.1), (43.3, 6.1)],
                                 [(0, 19.3), (2.15, 19.3), (5, 8.1)])):
        hull = Model()
        lathe(hull, WALNUT, profile, 20)
        hull.finish(f"UCX_{name}_{i:02}", 128).data.materials.clear()
    return m.finish(name, 15000)


if __name__ == "__main__":
    export_static(__file__, build)
