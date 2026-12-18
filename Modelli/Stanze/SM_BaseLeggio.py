"""Piede zavorrato, tubo esterno e serraggio del leggio. Misure in centimetri."""

import sys
from math import atan, cos, pi, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from leggio import cylinder, export_lectern, finish, rect


IRON, BRASS, STEEL = "MI_Ghisa", "MI_Tornito", "MI_Cromo"
RUBBER, ENAMEL, RED = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame"
UP = (0, 0, 1)
RIGHT = (1, 0, 0)
SCREW = 83.3


def turn(m, slot, profile, n=96, x=0, y=0):
    """Profilo chiuso di rivoluzione, comprese le superfici interne della canna."""
    circle = [(cos(i*tau/n), sin(i*tau/n)) for i in range(n)]
    m.loft(slot, [[(x+r*c, y+r*s, z) for c, s in circle] for z, r in profile], closed=True)


def pad(m, a):
    """Pattino svitabile con rondella, due labbri di gomma e impronta esagonale."""
    x, y = 16.8*cos(a), 16.8*sin(a)
    m.collar(STEEL, (x, y, .83), UP, 1.49, .48, .26, 40)
    turn(m, RUBBER, ((.08, 1.48), (.15, 1.57), (.58, 1.57), (.72, 1.49), (.75, 1.36),
                     (.75, .39), (.34, .39), (.34, .67), (.28, .76), (.06, .81),
                     (0, .89), (0, 1.04), (.063, 1.11), (.063, 1.18), (0, 1.24),
                     (0, 1.39)), 48, x, y)
    m.tube(STEEL, [(x, y, z, r) for z, r in ((.22, .45), (.27, .53), (.4, .53))], 24)
    m.rod(IRON, (x, y, .208), (x, y, .224), .284, 6)


def boss(m, a):
    # La testa svasata segue la conicità della calotta. Il centro della
    # vite è in asse con il tampone sottostante.
    normal = Vector((.15*cos(a), .15*sin(a), 1.)).normalized()
    p = Vector((16.8*cos(a), 16.8*sin(a), 3.04))
    m.collar(RUBBER, p, normal, .73, .39, .12, 32)
    m.collar(BRASS, p+.062*normal, normal, .638, .386, .084, 32)
    m.tube(STEEL, [(*(p+h*normal), r) for h, r in
                   ((-.06, .41), (.077, .483), (.114, .442), (.14, .391))], 36)
    u = Vector((-sin(a), cos(a), 0))
    q = p+.141*normal
    m.rod(IRON, q-.336*u, q+.336*u, .042, 8)


def insignia(m):
    # Il marchio è incastonato sul lato del lettore, tangente al cono.
    a = atan(.15)
    for slot, z, length, width, thickness, radius in (
            (BRASS, 3.39, 5.34, 2.56, .28, 1.19),
            (IRON, 3.52, 5.11, 2.33, .083, 1.075),
            (ENAMEL, 3.56, 4.93, 2.15, .043, 1.01)):
        m.box(slot, (0, -14.2, z), (length, width, thickness), radius,
              min(.048, .36*thickness), 9, (a*180/pi, 0, 0))
    for i, size in enumerate((.35, .76, 1.21, .71, 1.48, .91, .42)):
        m.box(BRASS, ((i-3)*.417, -14.2, 3.594), (.225, size, .052),
              .106, .016, 4, (a*180/pi, 0, 0))
    for side in (-1, 1):
        m.rod(STEEL, (side*1.98, -14.2, 3.553), (side*1.98, -14.21, 3.61), .105, 18)


def ballast(m):
    # Fondo incavato con nervature radiali. Il bordo inferiore rimane
    # staccato dal tappeto. Soltanto i quattro cuscinetti toccano quota zero.
    turn(m, IRON, ((.54, 20.25), (.55, 20.51), (.64, 20.77), (.79, 20.93), (.92, 21),
                   (1.12, 21), (1.17, 20.89), (1.42, 20.89), (1.47, 21),
                   (1.65, 20.98), (1.88, 20.88), (2.12, 20.67), (2.39, 20.19),
                   (2.56, 19.71), (2.68, 19.2), (3.04, 16.8), (4.39, 7.8),
                   (4.53, 7.06), (4.7, 6.37), (5.16, 5.31), (5.58, 4.67),
                   (5.98, 4.27), (6.51, 3.99), (6.87, 3.86), (7.17, 3.86),
                   (7.18, 3.66), (7.18, 2.21), (.71, 2.21), (.7, 3.34),
                   (.92, 3.61), (.94, 19.02), (.89, 19.25), (.57, 19.61)), 160)
    turn(m, BRASS, ((1.145, 20.82), (1.17, 21.), (1.21, 21.04),
                    (1.36, 21.04), (1.42, 20.99), (1.45, 20.82)), 160)
    for r, width in ((18.95, .15), (18.54, .061), (7.97, .102)):
        z = 5.56-.15*r
        turn(m, BRASS, ((z-.029, r), (z+.017, r), (z+.022+.15*width, r-width),
                        (z-.032, r-width)), 160)
    for i in range(8):
        a = i*tau/8
        m.box(IRON, (11.26*cos(a), 11.26*sin(a), .834), (15.91, .724, .37),
              .345, .126, 4, (0, 0, 45*i))
        if i%2:
            pad(m, a)
            boss(m, a)
    m.collar(IRON, (0, 0, .82), UP, 11.18, 10.74, .31, 96)
    m.collar(BRASS, (0, 0, .64), UP, 3.06, 1.54, .21, 64)
    m.collar(STEEL, (0, 0, .435), UP, 2.24, 1.51, .243, 6)
    m.rod(IRON, (0, 0, .35), (0, 0, 2.1), 1.56, 36)
    m.rod(RUBBER, (0, 0, .331), (0, 0, .361), .795, 6)
    insignia(m)


def barrel(m):
    # Boccola di fermo con coste assiali e ghiera di centraggio della colonna.
    turn(m, BRASS, ((7.14, 3.57), (7.17, 3.89), (7.24, 3.964),
                    (7.55, 3.964), (7.59, 3.89), (7.59, 2.25), (7.14, 2.25)))
    turn(m, ENAMEL, ((7.5, 3.6), (7.64, 3.83), (7.87, 3.89), (9.13, 3.89),
                     (9.42, 3.76), (9.47, 3.38), (9.47, 2.28), (7.5, 2.28)))
    for i in range(40):
        a = tau*i/40
        x, y = 3.867*cos(a), 3.867*sin(a)
        m.tube(IRON, [(x, y, h, r) for h, r in
                      ((7.85, .042), (7.97, .096), (9.03, .096), (9.14, .042))], 8)
    turn(m, BRASS, ((9.4, 3.55), (9.41, 3.72), (9.55, 3.79), (9.64, 3.79),
                    (9.72, 3.67), (9.78, 3.67), (9.83, 3.73), (9.94, 3.72),
                    (10.13, 3.48), (10.21, 3.01), (10.23, 2.39), (9.4, 2.39)))
    m.collar(RUBBER, (0, 0, 10.245), UP, 2.774, 2.407, .121, 72)
    # La canna lascia oltre 1 mm alla scala del cursore. Le sottili scanalature
    # longitudinali si chiudono gradualmente prima dei due anelli.
    rings = []
    for z, depth in ((9.5, 0), (12.52, 0), (12.84, .028), (13.43, .052),
                     (76.58, .052), (77.17, .028), (77.49, 0), (80.09, 0)):
        ring = []
        for i in range(112):
            a = tau*i/112
            r = 2.44-depth*(.5+.5*cos(14*a))**4
            ring.append((r*cos(a), r*sin(a), z))
        rings.append(ring)
    for z in (80.09, 9.5):
        rings.append([(1.84*cos(tau*i/112), 1.84*sin(tau*i/112), z) for i in range(112)])
    m.loft(ENAMEL, rings, closed=True)
    for h in (11.79, 12.09, 77.95, 78.26):
        m.collar(BRASS, (0, 0, h), UP, 2.46, 2.423, .097, 80)


def wheel(m):
    # Le filettature visibili si fermano alle facce del dado e del pomello.
    def part(slot, profile, n=48):
        m.tube(slot, [(x, 0, SCREW, r) for x, r in profile], n)

    part(IRON, ((2.67, 1.17), (3.14, 1.13), (3.32, .94), (3.33, .82)))
    m.collar(BRASS, (3.39, 0, SCREW), RIGHT, .946, .504, .28, 6)
    part(STEEL, ((3.28, .57), (4.63, .57)))
    thread = []
    for j in range(121):
        a = tau*j/24
        thread.append((3.5+j*.175/24, .569*cos(a), SCREW+.569*sin(a), .055))
    m.tube(STEEL, thread, 6)
    part(BRASS, ((4.31, .75), (4.37, .88), (4.53, .88), (4.59, 1.02)))
    # Impugnatura a sei lobi con scanalature assiali di presa.
    rings = []
    for x, radius, depth in ((4.47, 1.01, 0), (4.54, 1.53, .068), (4.69, 1.94, .196),
                             (4.87, 2.056, .279), (5.11, 2.065, .276), (6.11, 2.062, .278),
                             (6.32, 1.97, .238), (6.47, 1.68, .11), (6.51, 1.42, 0)):
        ring = []
        for i in range(144):
            a = i*tau/144
            r = radius-depth*(.5+.5*cos(6*a))-.042*(i%3 == 0)*depth/.279
            ring.append((x, r*cos(a), SCREW+r*sin(a)))
        rings.append(ring)
    m.loft(RUBBER, rings)
    for i in range(6):
        a = tau*(i+.5)/6
        m.rod(IRON, (4.456, .845*cos(a), SCREW+.845*sin(a)),
              (4.635, 1.81*cos(a), SCREW+1.81*sin(a)), .113, 9)
    part(BRASS, ((6.488, 1.322), (6.54, 1.363), (6.591, 1.301), (6.6, 1.14)))
    part(ENAMEL, ((6.588, 1.145), (6.612, 1.103), (6.62, .99)))
    for sign in (-1, 1):
        for h in ([0., pi/2] if sign>0 else [0.]):
            p = (6.621, sign*.635-.221*cos(h), SCREW-.221*sin(h))
            q = (6.621, sign*.635+.221*cos(h), SCREW+.221*sin(h))
            m.rod(BRASS, p, q, .033, 8)
    marks = [(6.621, .74*cos(a), SCREW+.74*sin(a), .028)
             for a in (pi*(.19+.62*i/24) for i in range(25))]
    m.tube(BRASS, marks, 7)
    m.rod(RED, (6.621, .57, SCREW+.66), (6.621, .65, SCREW+.409), .043, 7)
    m.rod(RED, (6.621, .65, SCREW+.409), (6.621, .4, SCREW+.46), .043, 7)


def clutch(m):
    turn(m, BRASS, ((79.82, 2.51), (79.93, 3.035), (80.06, 3.11), (80.31, 3.11),
                    (80.42, 3.04), (80.44, 1.815), (79.82, 1.815)))
    turn(m, IRON, ((80.36, 2.78), (80.48, 3.), (80.62, 3.057), (80.77, 3.057),
                   (80.82, 2.976), (84.98, 2.976), (85.07, 3.03), (85.32, 3.03),
                   (85.48, 2.89), (85.55, 2.71), (85.55, 1.79), (80.36, 1.79)))
    for z in (80.913, 84.865):
        m.collar(BRASS, (0, 0, z), UP, 3.007, 2.94, .082, 96)
    turn(m, BRASS, ((85.48, 2.56), (85.53, 2.801), (85.67, 2.787), (85.88, 2.619),
                    (85.91, 2.54), (85.91, 1.79), (85.48, 1.79)))
    turn(m, RUBBER, ((85.89, 2.42), (86.013, 2.404), (86.12, 2.219),
                     (86.12, 1.793), (86.052, 1.779), (85.89, 1.779)))
    # Indice di lettura inciso sul lato anteriore e viti sul collare.
    m.box(BRASS, (0, -2.937, 82.96), (1.06, .155, 2.78), .071, .036, 4)
    m.box(ENAMEL, (0, -3.008, 82.96), (.908, .073, 2.62), .031, .019, 3)
    for side in (-1, 1):
        m.rod(RED, (.307*side, -3.043, 83.55), (0, -3.043, 84.02), .072, 9)
        for z in (82.06, 82.52, 82.98):
            m.rod(BRASS, (0, -3.043, z), (side*.238, -3.043, z), .036, 8)
        m.rod(STEEL, (side*1.96, -2.09, 82.956), (side*2.091, -2.24, 82.956), .296, 24)
        m.rod(RUBBER, (side*2.082, -2.231, 82.956), (side*2.108, -2.26, 82.956), .152, 6)
    wheel(m)


def build(name):
    m = Model()
    ballast(m)
    barrel(m)
    clutch(m)
    hulls = [cylinder((0, 0, 0), (0, 0, 2.63), 20.8),
             cylinder((0, 0, 2.63), (0, 0, 10.1), 4.31),
             cylinder((0, 0, 10.1), (0, 0, 86.12), 2.52),
             rect((4.7, 0, 83.3), (3.81, 3.87, 3.87), tilted=False)]
    return finish(m, name, hulls, 95000)


if __name__ == "__main__":
    export_lectern(__file__, build)
