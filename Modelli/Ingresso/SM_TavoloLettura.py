"""Tavolo a calice del foyer. Programma di «Il traghetto», matita ed espresso di scena."""

import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin, tau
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
                      (hypot(u-x, v-y)+.16, .225, .047), rotation=(0, 0, angle))


def program(m):
    first = len(m.vertices)
    # Pagine a ventaglio, costa, due punti metallici e il tagliando rimasto fra le pagine.
    m.box(RUST, (0, 0, .051), (17.4, 23.6, .102), .18)
    for i in range(6):
        z = .126+i*.049 + (.049 if i >= 3 else 0)
        m.box(PAPER, (.04, .024*i, z), (17.05-.052*i, 23.2, .049),
              .12, rotation=(0, 0, -.45+i*.18))
    m.box(INK, (.03, 0, .494), (17.45, 23.6, .104), .19)
    m.box(RUST, (-8.49, 0, .288), (.61, 23.63, .576), .29, .21)
    for y in (-7.3, 7.3):
        m.rod(BRASS, (-8.57, y-.7, .577), (-8.57, y+.7, .577), .051, 7)
    # Il talloncino esce fra il terzo e il quarto foglio e si posa sul legno.
    bands = []
    for y, z in ((-14.69, .024), (-13.82, .045), (-12.97, .102),
                 (-12.35, .218), (-11.91, .273), (-6.77, .273)):
        bands.append([(x, y, z+h) for x, h in ((2.39, .024), (7.01, .024), (7.01, -.024), (2.39, -.024))])
    m.loft(RUST, bands)
    for i in range(9):
        m.box(PAPER, (2.71+i*.5, -12.22, .279), (.3, .083, .048), rotation=(7, 0, 0))
    for i in range(8):
        m.box(PAPER, (3.08+i*.455, -13.98, .086), (.13+.1*sin(i*1.7), .84, .04), rotation=(2.7, 0, 0))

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
    for j in range(3):
        # Le scie dei gabbiani occupano il lato in ombra della copertina.
        for side in (-1, 1):
            m.box(PAPER, (-5.85+j*1.27+.38*side, 5.86-j*.79, .571),
                  (.88, .154, .065), rotation=(0, 0, side*24))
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
    # Il disegno di smalto segue le pareti della tazza lungo due paralleli.
    for i in range(24):
        a = i*tau/24
        corners = [(a, 2.96, 4.3), (a+.105, 3.66, 4.47), (a, 4.36, 4.617), (a-.105, 3.66, 4.47)]
        m.loft(INK if i % 4 else RUST, [[(x+(r+d)*cos(t), y+(r+d)*sin(t), TOP+z)
                                         for t, z, r in corners] for d in (-.04, .038)], False)
    m.collar(BRASS, (x, y, TOP+5.56), (0, 0, 1), 4.723, 4.631, .078, 48)
    # Caffè con anello di crema, un cuore di schiuma e una goccia.
    turn(RUST, [(5.8, 4.29), (5.95, 4.29)])
    m.collar("MI_Miele", (x, y, TOP+5.947), (0, 0, 1), 4.29, 3.92, .102, 48)
    for side in (-1, 1):
        for j in range(3):
            m.tube(PAPER, [(x+side*(2.15+j*.37)*cos(a), y+(2.32+j*.29)*sin(a),
                            TOP+5.959, .036+.05*sin(i*pi/12)) for i, a in
                           enumerate(-1.22+k*.202 for k in range(13))], 5)
        for j in range(9):
            a = side*(.12+j*.316)
            radius = 3.77-.22*sin(4.2*j)**2
            u, v = x+radius*sin(a), y+radius*cos(a)
            m.rod("MI_Miele", (u, v, TOP+5.94), (u, v, TOP+5.982), .056+.076*cos(3*j)**2, 8)
    heart = [(x+1.85*sin(t)**3, y+.14*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)))
             for t in (tau*i/36 for i in reversed(range(36)))]
    m.loft(PAPER, [[(u, v, TOP+z) for u, v in heart] for z in (5.94, 6.02)], False)
    m.rod(PAPER, (x, y-2.91, TOP+5.94), (x, y-2.91, TOP+6), .189, 12)


def pencil(m):
    def point(t):
        return 10+.53*t, -11.75+.848*t, TOP+.4
    m.tube(RUST, [(*point(t), .4) for t in (-6.6, 6.1)], 6, smooth=False)
    m.tube(WOOD, [(*point(t), r) for t, r in ((6.1, .4), (7.62, .102))], 6, smooth=False)
    m.tube("MI_Metallo", [(*point(t), r) for t, r in ((7.62, .102), (8.04, .03))], 8)
    m.tube(BRASS, [(*point(t), r) for t, r in ((-7.5, .38), (-7.42, .4), (-7.33, .364), (-7.21, .4),
                                             (-7.11, .364), (-6.97, .4), (-6.62, .4), (-6.54, .36), (-6.42, .4))], 16)
    m.tube(PAPER, [(*point(t), r) for t, r in ((-8.22, .21), (-8.14, .341), (-7.48, .345))], 14)
    for i in range(5):
        x, y, z = point(-5.4+.24*i)
        m.box(BRASS, (x, y, z+.37), (.097, .08+.19*sin(i*.78), .047), rotation=(30, 0, 58))


def spoon(m):
    """Un cucchiaino di ottone. Il bordo sale dal piano e si raccorda al manico rastremato."""
    x, y = 22.92, 6.7
    contour = ((.12, 0), (.41, .087), (.7, .31), (.89, .61), (1, .98),
               (.98, 1.05), (.93, 1.05), (.8, .65), (.61, .38), (.34, .18), (.1, .14))
    m.loft(BRASS, [[(x+1.53*r*cos(a)*(1+.18*sin(a)), y+2.25*r*sin(a), TOP+z)
                    for a in (i*tau/36 for i in range(36))] for r, z in contour])
    sizes = [(-12.2, .11, .24), (-12.06, .44, .19), (-11.8, .64, .15), (-11.24, .71, .142*sin(tau/5)),
             (-10, .58, .22), (-7.8, .41, .35), (-4, .29, .73), (-3.05, .26, .95),
             (-2.65, .29, 1.03), (-2.16, .32, .95)]
    m.loft(BRASS, [[(x+r*cos(a), y+d, TOP+z-.142*sin(a)) for a in (tau*i/10 for i in range(10))]
                   for d, r, z in sizes])
    m.rod(INK, (x, y-11.31, TOP+.255), (x, y-11.31, TOP+.304), .334, 16)


def biscuit(m):
    """Un frollino a rosetta con una goccia di confettura sul tovagliolino piegato."""
    x, y = -1.65, 16.97
    for i in range(3):
        m.box(PAPER, (x, y, TOP+.0525+.105*i), (8.86, 8.44, .105), .27,
              rotation=(0, 0, -6+i*2))
    profile = [(.315, 2.65), (.46, 2.99), (.67, 3.21), (.99, 3.17),
               (1.22, 3.02), (1.46, 2.5), (1.53, 1.87), (1.43, 1.21), (1.09, .89)]
    rings = []
    for z, r in profile:
        ring = []
        for i in range(88):
            a = i*tau/88
            groove = cos(11*a+1.26*z)
            radius = r*(1+.114*groove+.016*sin(7*a))
            ring.append((x+radius*cos(a), y+radius*sin(a), TOP+z+.109*groove*max(z-.43, 0)))
        rings.append(ring)
    m.loft("MI_Miele", rings)
    lathe(m, RUST, [(TOP+1.08, .9), (TOP+1.39, .99), (TOP+1.56, .74), (TOP+1.62, .39)], 24, (x, y))
    for i in range(25):
        a = 2.4*i
        r = 1.7+.51*cos(i*4.4)
        m.box(PAPER, (x+r*cos(a), y+r*sin(a), TOP+1.53+.1*cos(11*a+1.9)),
              (.112, .085, .087), rotation=(i*35, i*17, i*65))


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
    for i in range(16):
        a = i*tau/16
        tips = [(t+a, radius) for t, radius in ((0, 27.36), (.048, 26.7), (0, 26.06), (-.048, 26.7))]
        m.loft(BRASS, [[(r*cos(t), r*sin(t), z) for t, r in tips] for z in (TOP, TOP+.088)], False)
    program(m)
    espresso(m)
    pencil(m)
    spoon(m)
    biscuit(m)
    # Tre volumi convessi lasciano libero il vano per i piedi sotto il piano.
    for i, profile in enumerate(([(43.3, 25), (45.8, 30), (47.98, 30)],
                                 [(5, 6.1), (43.3, 6.1)],
                                 [(0, 19.3), (2.15, 19.3), (5, 8.1)])):
        hull = Model()
        lathe(hull, WALNUT, profile, 20)
        hull.finish(f"UCX_{name}_{i:02}", 128).data.materials.clear()
    return m.finish(name, 28000)


if __name__ == "__main__":
    export_static(__file__, build)
