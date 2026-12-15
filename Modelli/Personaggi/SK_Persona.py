"""Doppiatore 03 in stile artigianale. Coordinate di progetto in cm."""

import sys
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model

SKIN, LIP, DARK = "MI_Pelle", "MI_Labbra", "MI_Bocca"
HAIR, WHITE = "MI_Capelli", "MI_Avorio"
SHIRT, PANTS, SOLE = "MI_Ocra", "MI_Tela", "MI_Suola"


def oval(x, y, z, width, depth, sides, power=1):
    def curve(t):
        return (1 if t > 0 else -1)*abs(t)**power

    return [(x+width*curve(sin(tau*i/sides)), y-depth*curve(cos(tau*i/sides)), z)
            for i in range(sides)]


def lathe(m, slot, profile, sides=18, power=1):
    m.loft(slot, [oval(*p, sides, power) for p in profile])


def egg(m, slot, x, y, z, a, b, c, sides=12, steps=7):
    angles = [(i/(steps-1)-.5)*2.92 for i in range(steps)]
    lathe(m, slot, [(x, y, z+c*sin(t), a*cos(t), b*cos(t)) for t in angles], sides)


def sweep(m, slot, points, sides=8, steps=2):
    """Interpola il raggio e il percorso di una ciocca o di un sopracciglio."""
    p = [Vector(v) for v in [points[0], *points, points[-1]]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(steps):
            t = i / steps
            path.append(b + .5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))
    path.append(p[-2])
    m.tube(slot, path, sides)


# Quota, semilarghezza, centro in profondità e semiprofondità.
PROFILE = [
    (143, 1.7, -6.8, 2.3), (143.4, 3.2, -6.3, 3.6), (144.6, 4.65, -5, 5.55),
    (146.5, 5.9, -3.1, 7.45), (149, 7.0, -1.9, 8.95), (151, 7.8, -1.5, 9.55),
    (154, 8.8, -1, 10.1), (156.5, 9.45, -.85, 10.45), (159.5, 9.65, -.6, 10.3),
    (162, 9.75, -.5, 10.55), (164.5, 9.8, -.6, 10.8), (168, 9.65, -.5, 10.5),
    (171, 8.95, -.2, 9.6), (174, 6.7, 0, 7), (175.8, 3.2, 0, 3.6),
]


def measures(z):
    for a, b in zip(PROFILE, PROFILE[1:]):
        if z <= b[0]:
            return [u + (v-u)*(z-a[0])/(b[0]-a[0]) for u, v in zip(a[1:], b[1:])]
    return PROFILE[-1][1:]


def face_y(x, z):
    width, cy, depth = measures(z)
    cheek = .42*exp(-((abs(x)-5.8)/2.8)**2 - ((z-155)/2.6)**2)
    # Il naso nasce dalla griglia della guancia, senza uno scalino tra gli occhi.
    nose = 0
    if 151 <= z < 164.5:
        radius, height = interpolate([
            (151, 2, 0), (151.4, 2.45, .34), (151.76, 2.72, 2.16),
            (152.21, 2.85, 4.12), (152.71, 2.74, 4.79), (153.28, 2.49, 4.51),
            (154, 2.08, 4), (156.5, 1.94, 2.77), (159.5, 1.87, 1.42),
            (162, 2.31, .48), (164.5, 2.4, 0)], z)
        nose = height * max(0, 1-(x/radius)**2)**1.55
        nose += 1.29*exp(-((abs(x)-1.75)/.75)**2 - ((z-152.36)/.75)**2)
    return cy-depth*sqrt(max(0, 1-(x/width)**2))-cheek-nose


def head(m, delta, blink):
    # Le labbra appartengono alla stessa superficie del mento. Le righe centrali
    # scorrono verso il basso quando si apre la bocca, mentre i denti restano fermi.
    cols = 56
    rows = [143, 143.4, 144.6, 146.5, 147.6, 148.56, 148.88, 148.92,
            148.97, 149.02, 149.4, 150.25, 151, 151.4, 151.76, 152.21, 152.71, 153.28, 154, 155.2, 156.5,
            158, 159.5, 161, 162, 164.5, 168, 171, 174, 175.8]
    start = len(m.vertices)
    for k, z in enumerate(rows):
        width, cy, depth = measures(z)
        for i in range(cols):
            a = (i-cols//2)*tau/cols
            if abs(i-cols//2) < 6 and z >= 151:
                idx = i-cols//2
                a = (1 if idx > 0 else -1)*(0, .068, .14, .213, .308, .465)[abs(idx)]
            x = width*sin(a)
            y = face_y(x, z) if cos(a) > 0 else cy-depth*cos(a)
            u = (i-cols//2)/6
            smile = exp(-(abs(u)/1.23)**6)
            jaw = max(0, cos(a))
            height = z
            motion = -1.45*jaw if k <= 3 else 0
            if 4 <= k <= 11:
                w = max(0, 1-u*u)
                lift = min(1.0, u*u) + .93*u
                height += lift*smile*(.5 if k in (4, 11) else 1)
                if 5 <= k <= 9:
                    height += (149-z)*min(1.0, abs(u)**4)*smile
                y -= (.15, .59, .56, .53, .47, .63, .48, .23)[k-4]*smile
                motion = (-2.3, -2.85, -3.1, -1.9, -.68, 0, 0, 0)[k-4]*w
                if k <= 5:
                    motion -= (1-w)*jaw*(1.15 if k == 4 else .5)
            if motion:
                delta[len(m.vertices)] = (0, -.09*motion, motion)
            m.vertices.append(Vector((x, y, height)))
    for k in range(len(rows)-1):
        for i in range(cols):
            a = start + k*cols + i
            b = start + k*cols + (i+1) % cols
            slot = SKIN
            if cols//2-6 <= i < cols//2+6:
                slot = {5: LIP, 6: DARK, 7: DARK, 8: WHITE, 9: LIP}.get(k, SKIN)
                if slot == WHITE and abs(i+.5-cols//2) > 4:
                    slot = DARK
            m.face((a, b, b+cols, a+cols), slot, True)
    m.face(reversed(range(start, start+cols)), SKIN)
    m.face(range(len(m.vertices)-cols, len(m.vertices)), SKIN)
    for s in (-1, 1):
        egg(m, LIP, s*1.48, -12.98, 152.03, .41, .5, .2, 10, 5)
        egg(m, SKIN, s*10.15, -.55, 156.85, 3.13, 1.94, 4.06, 12, 8)
        egg(m, LIP, s*10.95, -1.84, 157.21, 1.63, .69, 2.44, 10, 6)
        egg(m, SKIN, s*10.46, -2.22, 156.5, .82, .58, 1.35, 8, 5)
        eye(m, s, blink)
        if s == 1:
            # Accenno di fossetta sul lato del sorriso sollevato.
            sweep(m, LIP, [(x, face_y(x, z)-d, z, r)
                           for x, z, d, r in [(3.2, 150.99, .28, .018), (4.39, 150.63, .18, .091),
                                               (5.03, 149.95, .07, .083), (5.24, 149.3, .01, .018)]], 7)


def close_patch(m, start, columns, rows, slot, depth, blink):
    """Dai spessore alla griglia di un occhio, anche quando si abbassa la palpebra."""
    count = columns*rows
    for i in range(start, start+count):
        m.vertices.append(m.vertices[i]+Vector((0, depth, 0)))
        if i in blink:
            blink[i+count] = blink[i]
    for i in range(columns-1):
        for j in range(rows-1):
            p = start+count+i*rows+j
            m.face((p, p+1, p+1+rows, p+rows), slot)
    rim = (list(range(0, count, rows)) + list(range(count-rows+1, count))
           + list(range(count-rows-1, 0, -rows)) + list(range(rows-2, 0, -1)))
    for i, j in zip(rim, rim[1:]+rim[:1]):
        a, b = start+i, start+j
        m.face((a, a+count, b+count, b), slot)


def eye(m, s, blink):
    """Palpebra, occhio e pupilla condividono la curvatura del viso."""
    center = 4.6*s
    z = 159.25 + (.03 if s < 0 else -.11)

    def surf(u, v, bias=0):
        x = center+u
        bulge = 1.23*max(.03, 1-(u/3.05)**2-(v/2.5)**2)
        return x, face_y(x, z+v)-bulge-bias, z+v

    def lid(u):
        return .41-.085*s*u-.052*u*u

    n = 16
    start = len(m.vertices)
    for i in range(n+1):
        t = 2*i/n-1
        u = 2.72*t
        arc = sqrt(max(.003, 1-t*t))
        top = lid(u)
        bottom = top-2.11*arc
        line = top-1.63*arc
        # I tre anelli della sclera rientrano sotto il bordo della palpebra.
        opened = [(bottom-1.42*arc, -.17), (bottom-.58*arc, .53), (bottom, .06),
                  ((bottom+top)/2, 0), (top, .04), (top+.28*arc, .235),
                  (top+1.22*arc, .52), (top+2.25*arc, -.32)]
        closed = [opened[0], (line-.66*arc, .11), (line-.04*arc, .032),
                  (line-.02*arc, -.048), (line, .05), (line+.19*arc, .46),
                  (top+.20*arc, .51), opened[-1]]
        for (v, offset), (h, bias) in zip(opened, closed):
            p = Vector(surf(u, v, offset))
            blink[len(m.vertices)] = Vector(surf(u, h, bias))-p
            m.vertices.append(p)
        if i:
            for j, slot in enumerate((SKIN, SKIN, WHITE, WHITE, HAIR, SKIN, SKIN)):
                a = start+(i-1)*8+j
                m.face((a, a+8, a+9, a+1), slot, True)
    close_patch(m, start, n+1, 8, SKIN, .55, blink)
    # L'iride si arresta sotto la palpebra. Un piccolo punto luce rimane leggibile a distanza.
    for slot, r, h in ((HAIR, 1.13, .112), (DARK, .65, .15)):
        start = len(m.vertices)
        for i in range(13):
            t = (i/6-1)*.997
            u = t*r+.16
            d = r*sqrt(1-t*t)
            low = -.03-d
            high = min(lid(u), -.03+d)
            for v in (low, (low+high)/2, high):
                m.vertices.append(Vector(surf(u, v, h)))
            if i:
                for j in (0, 1):
                    a = start+(i-1)*3+j
                    m.face((a, a+3, a+4, a+1), slot, True)
        close_patch(m, start, 13, 3, slot, .07, blink)
    highlight = len(m.vertices)
    egg(m, WHITE, *surf(.21, .08, .21), .135, .12, .135, 7, 4)
    for index in range(highlight, len(m.vertices)):
        blink[index] = (0, .34, 0)
    arch = -.46 if s == -1 else .07
    sweep(m, HAIR, [(s*x, face_y(s*x, h+arch)-.25, h+arch, r)
                    for x, h, r in [(1.99, 165.3, .71), (2.1, 165.35, 1.03),
                                    (3.4, 164.8, 1.02), (5.9, 164, .89),
                                    (7.4, 163.0, .78), (8.05, 162, .14)]], 9, 3)


def hair(m):
    # La massa di base segue il cranio. Le ciocche sono schiacciate radialmente,
    # larghe sulle tempie e corte alla nuca, con punte sollevate alla sommità.
    rows = []
    for j in range(10):
        row = []
        for i in range(40):
            a = tau*i/40
            t = j/9
            bottom = 159.5 + 9.5*cos(a) + 1.4*cos(2*a) + .42*sin(3*a)
            z = bottom + t*(176.8-bottom)
            width, cy, depth = measures(min(z, 175.8))
            extra = .4 + 1.54*sin(pi*t) - 2.45*t**16
            extra += (.26*sin(9*a+4*t) + .14*sin(17*a+6*t))*sin(pi*t)
            row.append(((width+extra)*sin(a), cy+.36-(depth+extra)*cos(a)+1.2*max(0, -cos(a))*(1-t), z))
        rows.append(row)
    m.loft(HAIR, rows)

    def lock(*path, thickness=.68):
        points = [Vector(v) for v in path]
        sections = []
        for i, p in enumerate(points):
            axis = (points[min(i+1, len(points)-1)].xyz-points[max(0, i-1)].xyz).normalized()
            radial = p.xyz-Vector((0, 0, 163))
            if i == 0:
                u = axis.cross(radial).normalized()
            v = axis.cross(u).normalized()
            u = v.cross(axis)
            row = []
            for j in range(12):
                a = tau*j/12
                r = p.w*(1+.07*sin(5*a-.24*i)+.055*cos(3*a+.28*i))
                row.append(p.xyz+r*(u*cos(a)+thickness*v*sin(a)))
            sections.append(row)
        m.loft(HAIR, sections)

    for s in (-1, 1):
        def side(*path):
            lock(*[(s*x, y, z, r) for x, y, z, r in path])

        side((7, -5, 170, 1.8), (9.1, -5, 166, 2.3), (9.85, -4.5, 162, 1.75),
             (9.75, -4.15, 157.2, 1), (9.42, -4.04, 156.5, .42))
        # Ciocche dietro l'orecchio e lungo la nuca.
        side((9, 1, 167, 1.8), (10.45, 2, 162.8, 2.65), (9.8, 3.2, 158.3, 2.7),
             (9.05, 3.65, 153.7, 2.1), (10, 4.1, 151.1, .53))
        side((6, 8, 163, 2), (7.5, 7.85, 159.1, 3.04), (6.2, 7.8, 154, 2.94),
             (5.9, 6.46, 150.4, 2.14), (6.7, 5.84, 148, .48))
        side((2.3, 9.6, 165, 2), (3.4, 11, 159, 3.54), (2.1, 10.1, 154, 3.11),
             (2.42, 8.91, 150, 2.36), (1.3, 7.6, 147.8+s, .41))
        side((5, 6, 170, 2.36), (9.1, 6.2, 166, 3.5), (9.26, 6.88, 161, 3.57),
             (7.41, 8.38, 156, 2.45), (8.5, 8, 153+s*.6, .48))
        side((0, 8, 173, 1.5), (3.65, 10.6, 168, 3.4), (5, 11.4, 163, 3.4),
             (4, 11.65, 158, 2.61), (4.6, 11.5, 155+s*.7, .55))
        side((3, -1.6, 174, 2), (7.9, -1.2, 172, 3.9), (10.3, -.9, 168, 3.81),
             (11.4, -.1, 164.5, 2.54), (12.6, .73, 162.55+s, .63))
        side((2, 2.4, 175.55, 1.4), (7, 3.4, 174, 3.44), (10.6, 4.21, 170, 3.86),
             (12.18, 5.5, 165.1, 2.43), (14.2, 6.73, 164+s*.67, .5))
        side((1, 1, 175.13, 1.4), (4, 6, 174.35, 3.66), (8.9, 8.35, 171.45, 3.52),
             (11, 9.1, 169, 2.65), (13.7, 9.8, 169.53+s, .35))
    lock((-1, 0, 174, 2.1), (-2, 5.8, 175, 3.53), (-.68, 10, 171.2, 4.27),
         (1.35, 12, 166.76, 2.43), (.5, 13.3, 162, .61))
    lock((3, -3, 174.44, 2.6), (-3.54, -.32, 176.22, 3.36), (-7.68, 2, 175, 3.32),
         (-10.5, 3.6, 174.32, 1.6), (-12, 4.2, 176, .52))
    lock((2, -4, 174, 1.84), (1, 0, 176, 2.66), (-1, 3.25, 177.28, 1.81),
         (-3.41, 4, 178.4, 1.23), (-3.81, 4, 179.85, .4))
    lock((3, -7, 172.42, 1.01), (4, -5, 176, 1.35), (4.1, -5.3, 178.51, 1),
         (3.32, -5.5, 179.88, .33))
    lock((3, -6.5, 172.25, 1.3), (5.4, -5.71, 175.41, 1.54),
         (7.1, -4.1, 176.72, .97), (9.12, -3, 176.32, .36))
    # La riga cade a destra, due frange sfalsate interrompono l'attaccatura.
    lock((2, -5.5, 173.12, 1.1), (-2.4, -5.6, 175.07, 3.38), (-7.1, -5.23, 173.7, 3.9),
         (-11.63, -3.2, 171.23, 2.75), (-14.83, -2.1, 171.9, .61))
    lock((.88, -7.5, 172.1, 1.46), (-4, -9.6, 173.02, 3.74), (-8.47, -8.7, 170.06, 3.52),
         (-10.52, -6.35, 164.8, 2.84), (-12.92, -4.6, 162.6, .56))
    lock((4.12, -5.6, 172.73, 1.22), (7.44, -6.4, 173.14, 3.12), (10.34, -5.2, 170.64, 3.35),
         (12.83, -3.7, 167.74, 2.45), (15.22, -2.15, 168.1, .51))
    lock((2.45, -8, 171.84, 1.14), (5.7, -9.95, 172.12, 3.06), (7.81, -9.1, 168.36, 3.08),
         (9.97, -7.82, 166.31, 2), (12.43, -6.8, 166.13, .52))
    lock((3.72, -7.17, 172.55, 1.5), (.31, -10.21, 174.71, 2.62), (-3.85, -10.2, 174.2, 2.7),
         (-6.77, -9.51, 173.53, 1.88), (-8.02, -8.77, 174.48, .51))
    lock((2.9, -9.42, 172.12, 1.36), (.5, -11.81, 172.33, 2.53), (-2.5, -12.06, 170.1, 2.63),
         (-4.2, -11.55, 167.94, 1.84), (-5.05, -11.43, 167.2, .61), thickness=.82)
    lock((2.1, -9.07, 171.52, .9), (3.25, -11.34, 171.61, 2.53), (5.12, -11.3, 169.53, 2.07),
         (6.3, -10.83, 166.84, 1.36), (6.95, -10.42, 166.04, .52))


# Il secondo elemento di ogni quota è la semilarghezza. L'ultimo misura
# l'apertura davanti, dal piccolo spacco sull'orlo fino al collo a scialle.
COAT = [
    (71.12, 17.27, 11.76, 3.78), (71.61, 17.62, 12.03, 3.61), (73, 17.81, 12.21, 3.33),
    (76.8, 17.88, 12.53, 2.45), (77.4, 17.91, 12.59, 2.32), (78.6, 18.42, 13.09, 2.17),
    (81, 18.99, 13.35, 1.78), (87, 18.84, 13.36, 1.16), (93, 18.62, 12.96, .57),
    (100, 17.42, 12.14, 0), (106, 16.56, 11.62, 0), (113, 15.92, 11.42, 0),
    (117, 15.78, 11.55, 1.53), (121, 16.31, 11.68, 4.05), (125, 16.58, 11.61, 6.05),
    (129, 16.92, 11.28, 7.68), (133, 16.78, 10.36, 8.44),
    (135.6, 15.32, 9.24, 9.02), (137, 12.74, 8.49, 9.09), (139.3, 9.18, 8.11, 7.44),
]
WOOD, PATCH = "MI_Legno", "MI_Suola"


def interpolate(profile, z):
    for a, b in zip(profile, profile[1:]):
        if z <= b[0]:
            return [x+(y-x)*(z-a[0])/(b[0]-a[0]) for x, y in zip(a[1:], b[1:])]
    return profile[-1][1:]


def cloth(m, rows, columns, courses, rib=False, cyclic=True):
    # La lavorazione dei punti nel ritratto di Blender usa gli stessi anelli della mesh.
    if m.panels is not None:
        m.panels.append((rows, columns, courses, rib, cyclic))


def fabric_loft(m, slot, rows, columns, courses, rib=False, trim=0):
    start = len(m.vertices)
    m.loft(slot, rows)
    n = len(rows[0])
    grid = [list(range(i, i+n)) for i in range(start, len(m.vertices), n)]
    cloth(m, grid[trim:len(grid)-trim], columns, courses, rib)
    return grid


def drape(x, z, back):
    # Dall'ascella due pieghe oblique si attenuano sul petto.
    u = abs(x)
    s = 1 if x > 0 else -1
    underarm = exp(-((u-13.5)/4.3)**2-((z-114.2)/7)**2)
    raised = .83 if s > 0 else 1.21
    fold = raised*underarm*sin((z-.74*u)*.91-s*.86)
    # Tasche e peso della lana fanno avanzare l'orlo. Sul dorso il tessuto
    # rientra all'altezza della cintura e tende in diagonale tra le scapole.
    tuck = exp(-((z-85)/10.5)**2)
    fullness = (.46*sin(.84*x+.08*z)+.27*sin(1.33*x-.17*z))*tuck
    rib = .32*exp(-((u-11)/6)**2)*sin(.61*x+.17*z)*exp(-((z-104)/17)**2)
    rise = (.47*sin(x*.245+1.71)+.47*s)*min(1, u/9)*exp(-((z-77)/17)**2)
    # La maglia si raccoglie sopra l'orlo a coste e si tende
    # verso la tasca destra. Le pieghe terminano ad altezze diverse.
    side = exp(-((u-13.6)/4.5)**2)
    gather = side*(.79*exp(-((z-81-1.6*s)/3.2)**2)-.66*exp(-((z-88+.41*x)/3.8)**2))
    drag = .67*exp(-((z-98+.54*x)/6)**2)*sin(x*.6-z*.19)
    return fold+fullness+rib+gather+drag+(.39*tuck if back else 0), rise


def coat_point(x, z, back=False, offset=0):
    a, b, _ = interpolate(COAT, z)
    y = b*sqrt(max(.001, 1-(x/a)**2))
    roll, rise = drape(x, z, back)
    return Vector((x, (1 if back else -1)*(y+offset+roll*y/b), z+rise))


def button(m, x, z, depth):
    center = coat_point(x, z, False, depth+.448)
    rows = []
    for r, h in [(1.48, -.97), (1.77, -.18), (1.79, .29), (1.57, .51),
                 (1.33, .53), (1.19, .25), (.92, .23)]:
        rows.append([center+Vector((r*.908*cos(tau*j/24), -h, r*.908*sin(tau*j/24))) for j in range(24)])
    m.loft("MI_Noce", rows)
    for s in (-1, 1):
        for k in (-1, 1):
            egg(m, DARK, *(center+Vector((s*.44, -.235, k*.44))), .225, .055, .225, 8, 4)
        m.tube("MI_Camoscio", [(*(center+Vector((.44*t, -.265-.14*(1-t*t), s*.44*t))), .103)
                       for t in (-1, 0, 1)], 7)


def pocket(m, s):
    rows = []
    for z, half, rise in [(78.1, 3.89, .41), (78.44, 5.21, .94), (79.6, 5.92, 1.63),
                          (82, 6.18, 2), (89, 6.13, 2.04), (91.32, 6.18, 2.17),
                          (91.7, 6.27, 2.39), (93.9, 6.52, 2.42), (94.48, 6.39, 2.18)]:
        row = []
        for i in range(32):
            a = tau*i/32
            u = sin(a)
            x = s*12.89+half*u*.817
            h = z-1.31*s*u+.44*sin(u*3.1+s)+s*.65
            weight = max(0, cos(a))**.74
            bulge = (.86*rise+.53)*weight-.49
            if s > 0:
                bulge += 1.68*weight*exp(-((h-93.13)/5.18)**2)
            row.append(coat_point(x, h, offset=bulge)-Vector((0, .45, 0)))
        rows.append(row)
    start = len(m.vertices)
    m.loft(SHIRT, rows)
    grid = [[start+32*j+i%32 for i in range(-8, 9)] for j in range(len(rows))]
    cloth(m, grid[:6], 13, 14, cyclic=False)
    cloth(m, grid[5:], 12, 3, True, False)


def shawl(m):
    # Due bande a coste sul davanti che si arrotolano intorno alla nuca.
    halves = []
    for s in (-1, 1):
        rows = []
        path = []
        for z, a, b, opening in COAT:
            x = s*opening
            if z < 94:
                x = s*(.91*opening+.05+.49*exp(-((z-86)/4.3)**2))
            if z > 114:
                x = s*(opening-.22)
            extra = max(0, min(1, (z-111)/17))
            depth = (.43 if s < 0 else 1.08) + .23*extra
            if z > 114:
                depth = .98 + .50*extra
            if z > 137:
                continue
            center = coat_point(x, z, offset=depth)
            center.x += .30*sin(.18*z-.8)*min(1, max(0, (z-109)/11))
            path.append((center, 1.67+.71*extra, .48+.26*extra))
        path.extend([(Vector((s*8.82, -6.16, 137.95)), 2.69, .79),
                     (Vector((s*8.72, -3.63, 138.97)), 2.84, .89),
                     (Vector((s*8.58, 0, 139.36)), 3.17, .99)])
        for j in range(1, 10):
            a = j*pi/18
            path.append((Vector((s*8.58*cos(a), 8.82*sin(a), 139.36-.61*sin(a))), 3.17, 1.02))
        right = Vector((1, 0, 0))
        for i, (p, width, height) in enumerate(path):
            tangent = (path[min(len(path)-1, i+1)][0]-path[max(0, i-1)][0]).normalized()
            # Il collo si ripiega all'esterno in alto e si appoggia sulle spalle.
            roll = min(1., max(0., (p.z-129)/9.3))
            a = max(0, i-len(path)+10)*pi/18
            right = Vector((cos(a), s*sin(a), -s*1.78*roll**1.5))
            if i == len(path)-1:
                tangent = Vector((-s, 0, 0))
            front = right.cross(tangent).normalized()
            right = tangent.cross(front)
            row = []
            for j in range(16):
                a = tau*j/16
                row.append(p+right*width*sin(a)+front*height*(cos(a)+.11*sin(a)**2))
            rows.append(row)
        halves.append(rows)
    # La costa continua da un lembo all'altro, anche al centro della nuca.
    continuous = halves[0][:-1]+[[r[-i % 16] for i in range(16)] for r in reversed(halves[1])]
    fabric_loft(m, SHIRT, continuous, 11, 144, "cross")
    for x, z, depth in [(.04, 111.36, 2.19), (.03, 98.34, 2.18), (-1.87, 85.48, 1.81), (-2.65, 74.4, 1.44)]:
        button(m, x, z, depth)
    for z in (74.7, 85.61):
        x = interpolate(COAT, z)[-1]*.91+.05+.49*exp(-((z-86)/4.3)**2)
        m.tube(PATCH, [(*coat_point(x+t, z+.092*t, offset=2.38), r)
                       for t, r in [(-1, .107), (0, .244), (1, .107)]], 7)


def sweater(m):
    grid = []
    count = 64
    cuts = (12, 44)
    holes = [i+j for i in cuts for j in range(1, 8)]
    gaps = [i+j for i in cuts for j in range(8)]
    for z, a, b, opening in COAT:
        row = []
        for i in range(count):
            angle = tau*(i-count//2)/count
            x, y = a*sin(angle), -b*cos(angle)
            front = cos(angle) > 0
            gap = max(0, opening-1.42)
            if front and abs(x) < gap:
                y += min(6, (gap-abs(x))*4) if z < 94 else .89
            roll, rise = drape(x, z, not front)
            y -= roll*cos(angle)
            x += (.63*sin(4*angle+.45*z)+.48*cos(.18*z))*sin(angle)**5*exp(-((z-97)/16)**2)
            h = z+rise+.27*sin(angle*3+.07*z)*sin(angle)**2
            # La maglia chiara scende sotto la costina, seguendo la curva del collo.
            if z > 137:
                h -= 1.52*sin(angle)**4
            if front and z >= 129:
                v = max(0, 1-(x/8.2)**2)
                weight = v*min(1, (z-129)/10.3)
                h -= 4.93*weight
                y -= 1.55*weight
            row.append((x, y, h))
        current = ring(m, row, holes if 117 < z < 137 else ())
        if grid:
            for i, p in enumerate(current):
                if 117 < z <= 137 and i in gaps:
                    continue
                j = (i+1) % count
                center = abs((row[i][0]+row[j][0])/2)
                slot = SHIRT
                if row[i][1] < 0 and center < opening:
                    slot = WHITE if z >= 116 else PANTS
                m.face((grid[-1][i], grid[-1][j], current[j], p), slot, True)
        else:
            m.face(reversed(current), SHIRT)
        grid.append(current)
    m.face(current, WHITE)
    # Lo scalfo è un'apertura nella stessa superficie del busto. Il bordo
    # comune alla manica descrive la salita dall'ascella all'acromion.
    rims = {}
    for s, i in zip((-1, 1), cuts):
        rim = (grid[12][i:i+9]+[r[i+8] for r in grid[13:18]]
               +grid[18][i:i+9][::-1]+[r[i] for r in grid[17:12:-1]])
        for j, index in enumerate(rim):
            a = tau*(j+3)/28
            m.vertices[index] = Vector((s*(15.16-1.05*sin(a)-1.18*cos(a)**2),
                                        -s*5.96*cos(a), 125.34-8.68*sin(a)))
        rims[s] = rim

    m.body = [v for row in grid for v in row if v is not None]
    m.seams = [v for rim in rims.values() for v in rim]
    # Regge la maglia anche in corrispondenza del dorso della spalla.
    m.shoulders = {s: grid[19][i:i+9][::-1] for s, i in zip((-1, 1), cuts)}
    cloth(m, grid[:5], 65, 6, "hem")
    cloth(m, [r[20:45] for r in grid[4:]], 27, 49, "body", False)
    cloth(m, [r[52:]+r[:13] for r in grid[4:]], 27, 50, "back", False)
    for i in cuts:
        cloth(m, [r[i:i+9] for r in grid[4:13]], 8, 32, False, False)

    lathe(m, SKIN, [(0, 0, 131, 6.78, 8.95), (0, -.49, 135, 6.46, 8.92), (0, 0, 139, 6.1, 5.8),
                    (0, .45, 143.5, 5, 5.42), (0, .35, 148, 5.04, 5.7),
                    (0, .2, 153, 5.76, 6.15)], 24)
    # Bordo a coste della maglia avorio, più basso sul davanti.
    collar = []
    for z, w, d in [(136.33, 7.96, 9.77), (136.71, 7.91, 10.41), (137.7, 7.79, 10.12),
                    (138.08, 7.42, 9.53), (138.27, 6.17, 6.19)]:
        collar.append([(x, .59*y if y > 0 else y, z+.268*min(0, y)+.008*x*x)
                       for x, y, _ in oval(0, 0, z, w, d, 40)])
    fabric_loft(m, WHITE, collar, 59, 4, "ivory")
    shawl(m)
    for s in (-1, 1):
        pocket(m, s)
    return rims


def patch(m, center, across, up, normal, width, height, shape, bend, slot=PATCH, surface=None):
    # Punto a sopraggitto. L'ago entra nella toppa e ritorna nel tessuto,
    # con passo e inclinazione leggermente diversi a ogni punto.
    def sample(t, r, h):
        u, v = cos(t), sin(t)
        factor = (abs(u)**(2/shape)+abs(v)**(2/shape))**(-shape/2)
        x, z = width*r*u*factor, height*r*v*factor
        if surface:
            return surface(x, z, h)
        lift = h-bend*x*x-.008*z*z+.043*sin(2.1*x+.75*z)
        return center+across*x+up*z+normal*lift

    rows = []
    for r, h in [(.22, -.8), (.91, -.6), (1, .07), (.986, .24), (.82, .29), (.48, .31), (.1, .34)]:
        rows.append([sample(tau*i/64, r, h) for i in range(64)])
    m.loft(slot, rows)
    distance = 0
    for i in range(720):
        t = i*tau/720
        if distance >= 1.03+.086*sin(i):
            step = .023*sin(3.43*i)
            path = []
            for u, r, h in [(0, .878, .15), (.2, .913, .44), (.6, 1.011, .41), (1, 1.091, -.3)]:
                path.append((*sample(t+step*u, r, h), .092))
            m.tube("MI_Camoscio", path, 6)
            distance = 0
        distance += (sample(t, .97, .34)-sample(t+tau/720, .97, .34)).length


def sleeve(m, s, rim):
    rows = []
    for x, y, z, radius, crease in [
        (17.43, 0, 125.57, 7.26, .07), (19.15, .12, 125.12, 7.17, .16),
        (20.8, .27, 124.38, 6.93, .19), (22.52, .45, 122.59, 6.31, .23),
        (24.16, .64, 120.45, 5.94, .36), (25.61, .8, 118.41, 5.85, .36),
        (27.91, .86, 115.61, 5.62, .32), (29.66, .7, 113.36, 5.93, .6),
        (31, .49, 111.65, 5.32, .94), (32.81, .26, 109.14, 5.88, .61),
        (34, 0, 107, 6.11, .33), (35.47, -.75, 105, 5.74, .6),
        (37.1, -1.6, 102.6, 6.09, .66), (39.5, -2.83, 99.3, 5.56, .42),
        (41.67, -4.06, 96.41, 5.36, .51), (43, -4.7, 94.37, 5.57, .81),
        (44.24, -5.43, 92.4, 5.99, .66), (45.21, -5.8, 91.2, 5.67, .46),
        (45.91, -6.17, 90.08, 4.86, .26), (46.26, -6.35, 89.68, 4.57, .11),
        (46.81, -6.67, 88.97, 4.58, .08), (48.69, -7.58, 86.41, 4.41, .05),
        (49, -7.76, 85.88, 4.29, .02), (49.1, -7.8, 85.79, 3.98, .02),
        (48.64, -7.6, 86.4, 3.29, 0)
    ]:
        tilt = min(1, max(0, (111-z)/7))
        slope = min(.78, .16+.109*(x-17.43))
        axis = Vector((s*.61, -.28*tilt, -slope)).normalized()
        side = axis.cross(Vector((0, -1, 0))).normalized()
        front = side.cross(axis)
        row = []
        for j in range(28):
            a = tau*(j+3)/28 + (pi if s < 0 else 0)
            # Pieghe di compressione all'interno del gomito e sopra il polsino.
            r = radius*(.846+.08*exp(-((z-87)/3)**2))+crease*.84*cos(3*a+.5*z+s)
            r += 1.29*max(0, cos(a))**2*exp(-((z-109)/4.9)**2)*sin(1.44*z+sin(a))
            r += .67*cos(2*a+.91*z)*exp(-((z-94)/3.6)**2)
            p = Vector((s*x, y, z)) + r*(cos(a)*front+sin(a)*side)
            if x < 21:
                weight = (21-x)/3.57
                p.z -= s*weight*.92*sin(a)
                p.x += weight*1.07*sin(a)
            row.append(p+axis*crease*sin(2*a+.25*z))
        rows.append(row)
    grid = [rim]
    for row in rows:
        current = ring(m, row)
        band(m, SHIRT, grid[-1], current)
        grid.append(current)
    m.face(current, SHIRT)
    # Le colonne della manica proseguono sulla spalla fino alla scollatura.
    cap = rim[:14]+m.shoulders[s]+rim[23:]
    cloth(m, [cap]+grid[:20], 27, 44, "sleeve")
    cloth(m, grid[19:25], 21, 6, True)
    m.arms[s] = [i for row in grid[1:] for i in row]

    def elbow(x, z, height):
        # La gomitiera usa la superficie della manica come cartamodello.
        t = 11-z/2.44
        i = int(t)
        angle = pi+.19*s-x/5.15
        u = ((angle-(pi if s < 0 else 0))*28/tau-3) % 28
        k, q = int(u), (int(u)+1) % 28
        a, b = grid[i], grid[i+1]
        p0 = m.vertices[a[k]].lerp(m.vertices[a[q]], u-k)
        p1 = m.vertices[b[k]].lerp(m.vertices[b[q]], u-k)
        point = p0.lerp(p1, t-i)
        centers = [sum((m.vertices[h] for h in row), Vector())/28 for row in (a, b)]
        outward = (point-centers[0].lerp(centers[1], t-i)).normalized()
        return point+outward*(.61+height)

    patch(m, None, None, None, None, 4.51, 6.36, 1, 0, surface=elbow)


def ring(m, points, skip=()):
    indices = []
    for i, point in enumerate(points):
        if i in skip:
            indices.append(None)
        else:
            indices.append(len(m.vertices))
            m.vertices.append(Vector(point))
    return indices


def band(m, slot, first, second, skip=()):
    if len(first) != len(second):
        raise ValueError("Anelli incompatibili")
    for j, a in enumerate(first):
        if j in skip:
            continue
        k = (j+1) % len(first)
        m.face((a, first[k], second[k], second[j]), slot, True)


def wrist_frame(s):
    axis = Vector((s*.56, -.27, -.78)).normalized()
    normal = axis.cross(Vector((s*.25, .96, -.13))).normalized()
    wrist = Vector((s*50.5, -8.5, 84.9))
    return wrist, axis, normal.cross(axis), normal


def hand(m, s):
    """Una superficie continua dall'avambraccio alle quattro dita, con archi fra le nocche."""
    wrist, axis, across, normal = wrist_frame(s)

    def local(t, u, v):
        return wrist + axis*(t if t < 0 else .937*t) + across*u + normal*v

    # Il polso si assottiglia sopra il palmo, con un leggero rilievo verso il mignolo.
    previous = None
    palm = []
    start = -1 if s == 1 else -2
    gap = [(start+j) % 20 for j in range(3)]
    for t, u, a, b in [
        (-21, -.27, 3.37, 3.32), (-17, -.29, 3.35, 3.16), (-12, -.23, 3.21, 3.02),
        (-7, -.1, 3.07, 2.71), (-3.4, .11, 2.7, 2.31), (-1.6, .16, 2.78, 2.19),
        (0, 0, 2.7, 2.03), (1.7, -.1, 3.03, 2.06), (3.8, -.37, 4.01, 2.22),
        (5.7, -.28, 4.58, 2.15), (7.5, -.11, 4.64, 1.84), (8.65, 0, 4.56, 1.61),
    ]:
        row = []
        for j in range(20):
            angle = -pi + tau*j/20
            x, y = cos(angle), sin(angle)
            cup = (.22-.54*x*x)*min(1, max(0, t/6))
            row.append(local(t-.4*x*x*max(0, t/8.65), u+a*x, b*y+s*cup))
        current = ring(m, row, gap[1:] if 1.7 < t < 7.5 else ())
        if previous is None:
            m.face(reversed(current), SKIN)
        else:
            band(m, SKIN, previous, current, gap if 1.7 < t <= 7.5 else ())
        if 1.7 <= t <= 7.5:
            palm.append([current[(start+j) % 20] for j in range(4)])
        previous = current

    # I due lati del palmo condividono tre ponti ai punti di separazione.
    row = []
    for j in range(20):
        k = min(j, 20-j)
        u = (-4.5, -4.25, -3.2, -2.12, -1.06, 0, 1.06, 2.12, 3.2, 4.25, 4.5)[k]
        depth = (0, .8, 1.42, 1.17, 1.48, 1.24, 1.45, 1.14, 1.29, .72, 0)[k]
        slope = (u/4.5)**2
        row.append(local(10.21-.92*slope-.066*u, u, (depth if j > 10 else -depth)-s*.38*slope))
    rim = ring(m, row)
    band(m, SKIN, previous, rim)
    bridges = [rim[0]]
    for j in (3, 5, 7):
        bridges.append(len(m.vertices))
        m.vertices.append((row[j]+row[20-j])/2 + axis*.1)
    bridges.append(rim[10])
    for i, length in enumerate((7.65, 8.4, 7.79, 6.27)):
        k = 2*i+2
        previous = [bridges[i], rim[k-1], rim[k], rim[k+1], bridges[i+1],
                    rim[19-k], rim[20-k], rim[21-k]]
        u = (i-1.5)*2.12
        for t, size in [(.14, 1), (.31, .94), (.46, .963), (.57, .87), (.78, .82),
                        (.88, .8), (.967, .76), (1.015, .41)]:
            center = 10.1-.92*(u/4.5)**2-.066*u+t*length
            radius = size*(.93 if i == 3 else 1.065)
            row = []
            for j in range(8):
                angle = -pi + tau*j/8
                side = u*(1+.26*t)+radius*cos(angle)
                curl = .38*(u/4.5)**2+(2.34+i*.316)*t*t
                tip = local(center-1.06*t**3, side, radius*sin(angle)-s*curl)
                if s < 0 and m.panels is not None:
                    # Indice e medio divaricati. Anulare e mignolo si ripiegano sul palmo.
                    if i < 2:
                        pos = local(center, u+(i*2-1)*1.59*t+radius*cos(angle), radius*sin(angle)+.35*t)
                    else:
                        a = 1.15+2.86*t
                        rr = 2.45 if i == 2 else 1.92
                        h = 9.91-.58*(i-2)+rr*(sin(a)-sin(1.15))+.67*t
                        d = rr*(cos(1.15)-cos(a))+1.22*t
                        pos = local(h-radius*sin(angle)*sin(a), u+radius*cos(angle),
                                    d+radius*sin(angle)*cos(a))
                    m.gesture[len(m.vertices)+j] = pos-tip
                row.append(tip)
            current = ring(m, row)
            band(m, SKIN, previous, current)
            previous = current
        m.face(previous, SKIN)

    # Il pollice cresce dal bordo dell'apertura nel palmo.
    edge = palm[0] + [palm[1][-1], palm[2][-1]] + palm[3][::-1] + [palm[2][0], palm[1][0]]
    base = sum((m.vertices[i] for i in edge), Vector())/len(edge)
    previous = edge
    for thumb, (t, u, v, size) in enumerate([
        (5.47, -4.01, -1.02, 1.87), (6.51, -4.68, -1.46, 1.63),
        (8.5, -5.69, -1.85, 1.36), (9.5, -6.25, -2.02, 1.34),
        (11.4, -6.99, -2.51, 1.2), (12.07, -7.08, -2.75, .91), (12.38, -7.1, -2.87, .46)
    ]):
        center = local(t, u, s*v)
        direction = (axis - across*(.82 if t < 7 else .45) - normal*s*.28).normalized()
        v_axis = direction.cross(m.vertices[edge[0]]-base).normalized()
        u_axis = v_axis.cross(direction)
        row = []
        # Passaggio del pollice sopra le due dita piegate.
        flex = [(5.17, -4.01, 1.28), (5.9, -4.23, 2.35), (7.48, -3.76, 3.75),
                (8.22, -2.96, 4.12), (8.61, -.9, 4.72), (8.8, .05, 4.73), (8.91, .61, 4.71)]
        target = local(*flex[thumb])
        tangent = (local(*flex[min(6, thumb+1)])-local(*flex[max(0, thumb-1)])).normalized()
        bend = direction.rotation_difference(tangent)
        for j in range(len(edge)):
            angle = tau*j/len(edge)
            p = center + size*(cos(angle)*u_axis + sin(angle)*v_axis)
            if previous is edge:
                p = p.lerp(m.vertices[edge[j]], .32)
            if s < 0 and m.panels is not None:
                m.gesture[len(m.vertices)+j] = target+bend@(p-center)-p
            row.append(p)
        current = ring(m, row)
        if previous is edge:
            # Smussa la piega fra pollice e palmo.
            for j, index in enumerate(edge):
                m.vertices[index] = m.vertices[index].lerp(row[j], .3)
        band(m, SKIN, previous, current)
        previous = current
    m.face(previous, SKIN)


def trousers(m):
    CUFF = "MI_Risvolto"
    # Quota, asse della gamba, semilarghezza e semiprofondità.
    profile = [
        (16.88, 10.91, .12, 5.31, 5.84), (19.01, 10.95, .15, 5.29, 5.69),
        (20.73, 11.06, .2, 5.92, 6.14), (22.81, 10.98, .28, 5.69, 6.06),
        (25.17, 10.81, .24, 5.82, 6.44), (27, 10.81, .24, 6.16, 6.68),
        (30.26, 10.74, .6, 6.46, 7.09), (34.3, 10.67, .5, 6.52, 6.98),
        (37.53, 10.64, .21, 6.41, 6.71), (39.82, 10.58, -.35, 6.51, 6.64),
        (41.42, 10.54, -.64, 6.63, 6.81), (43, 10.49, -.94, 6.82, 7.04),
        (44.82, 10.34, -1.02, 6.97, 7.34), (46.66, 10.19, -1.08, 7.03, 7.37),
        (49.54, 9.91, -.96, 7.21, 7.58), (51.91, 9.78, -.55, 7.39, 7.88),
        (54.52, 9.51, -.31, 7.58, 8.19), (57.42, 9.31, .03, 7.73, 8.37),
        (60.86, 8.98, .09, 7.89, 8.81), (62.9, 8.61, .15, 8.11, 9.05),
        (64.49, 8.42, .16, 8.27, 9.31), (65.92, 8.38, .21, 8.29, 9.42)]

    def leg(s, t, z):
        x, y, a, b = interpolate(profile, z)
        u, v = sin(t), cos(t)
        roll = exp(-((z-22)/4.3)**2)
        knee = exp(-((z-44)/4.61)**2)
        ripples = .74*roll*sin(2*t+.45*z+s)+.38*knee*sin(t-.76*z)
        crease = 1.48*roll*cos(5*t+.67*z+s)
        crease += .54*exp(-((z-31)/6)**2)*sin(3*t+.47*z+s)
        crease += 1.21*knee*max(0, -v)*sin(1.44*z+sin(2*t)+s)
        crease += .53*exp(-((z-53)/3.3)**2)*sin(2*t+.96*z+s)
        crease += .42*exp(-((z-62)/4)**2)*sin(.93*z+2*u*s)
        # La piega si apre dal risvolto verso la cucitura esterna.
        crease -= 1.28*exp(-((z-22.89+3.1*u*s)/1.84)**2)*max(0, v)
        crease -= .82*exp(-((z-39.14+3.45*u*s)/2.07)**2)*max(0, -v)
        crease += .69*sin(.93*z+.91*s*u)*exp(-((z-58.21-2*u)/5.04)**2)
        # Ai lati del cavallo si distendono le sezioni tonde delle gambe.
        span = max(0, min(1, (z-60)/8))**1.5
        chord = max(0, min(pi, (t+pi/4)*2/3))
        widen = (16.34*sin(chord)**.91-x-a*u)*span
        deepen = (10.08*cos(chord)-b*v)*span if -.7854 <= t <= 3.927 else 0
        return Vector((s*(x+(a+crease)*u+widen), y-(b+crease)*v-deepen, z+ripples))

    bridge = ring(m, [(0, -9.43*cos(pi*j/10)+.17, 69.64-3.1*sin(pi*j/10)) for j in range(11)])
    halves = {}
    tubes = {}
    for s in (-1, 1):
        previous = None
        grid = []
        for z, *_ in profile:
            current = ring(m, [leg(s, tau*(j-5)/40, z) for j in range(40)])
            if s < 0:
                current.reverse()
            if previous is None:
                m.face(reversed(current), PANTS)
            else:
                band(m, PANTS, previous, current)
            previous = current
            grid.append(current)
        tubes[s] = [row[::s] for row in grid]

        # Cucitura esterna bordata su entrambi i lati.
        for shift in (-.078, .078):
            path = []
            for z, *_ in profile[1:]:
                p = leg(s, pi/2+shift, z)
                p.x += s*.11
                path.append((*p, .097))
            m.tube(CUFF, path, 7)

        def hem(angle, z, radius):
            h = .32*sin(angle+s*2.7)+.13*cos(angle*2)
            return Vector((s*10.91+radius*sin(angle), .12-(radius+.26)*cos(angle), z+h))

        cuff = [[hem(tau*i/40, z, a) for i in range(40)] for z, a in
                [(15.23, 5.36), (15.34, 5.87), (15.94, 6.35), (17.89, 6.31),
                 (18.46, 6.17), (18.49, 6.34), (18.74, 6.54), (19.83, 6.47),
                 (20.12, 6.26), (20.09, 5.91), (19.71, 5.42)]]
        start = len(m.vertices)
        m.loft(CUFF, cuff)
        cloth(m, [list(range(start+i*40, start+(i+1)*40)) for i in range(5, 10)], 104, 8, "cord")
        for j in range(52):
            m.tube("MI_Camoscio", [(*hem(tau*(j+t)/52, 18.29, 6.49), .068)
                                   for t in (0, .33, .71)], 5)
        for t in (-pi/2, pi/2):
            m.tube(PANTS, [(*hem(t, z, r), .236) for z, r in
                           [(15.47, 5.83), (16, 6.13), (18.42, 6.22), (19.58, 6.43)]], 8)
        def knee_patch(x, z, height):
            # La toppa avvolge il ginocchio e segue le sue pieghe anche agli angoli.
            level = 44.37+z-.038*x*s
            t = (x*.152+.009*z)*s
            p = leg(s, t, level)
            outward = Vector((s*sin(t), -cos(t), 0))
            return p+outward*(height+.356+.035*sin(2.5*x+.23*z))

        patch(m, None, None, None, None, 4.52, 5.94, .31, 0, "MI_Toppa", knee_patch)

        row = []
        for j in range(1, 30):
            a = pi*j/30
            row.append((s*16.35*sin(a)**.91, .17-10.14*cos(a), 69.64-.32*sin(a)))
        halves[s] = [bridge[0]] + ring(m, row) + [bridge[-1]]
        current = halves[s] + bridge[-2:0:-1]
        if s < 0:
            current.reverse()
        band(m, PANTS, previous, current)
        tubes[s].append(current[::s])

    previous = halves[1] + halves[-1][-2:0:-1]
    waist = [previous]
    top = [(69.64, 16.35, 10.14), (71.28, 16.26, 10.07), (73.04, 16.08, 10.31),
           (75.13, 16.31, 10.62), (78.81, 16.37, 10.72), (81, 16.24, 10.49),
           (84.55, 15.91, 10.17), (87.15, 15.18, 9.89), (91.04, 14.43, 9.64)]
    for z, w, d in top[1:]:
        current = ring(m, oval(0, .17, z, w, d, 60, .91))
        band(m, PANTS, previous, current)
        previous = current
        waist.append(current)
    m.face(previous, PANTS)
    # Le coste proseguono senza interruzioni dal risvolto alla cintura.
    for s, tube in tubes.items():
        outside = [r[:31] for r in tube]
        outside.extend([[r[j*s] for j in range(31)] for r in waist[1:]])
        cloth(m, [r[::s] for r in outside], 85, 165, "cord", False)
        inside = [r[30:]+[r[0]] for r in tube]
        cloth(m, [r[::s] for r in inside], 29, 109, "cord", False)

    def hip(x, z, sign, offset):
        w, d = interpolate(top, z)
        y = d*max(.001, 1-abs(x/w)**(2/.91))**(.91/2)
        return Vector((x, .17+sign*(y+offset), z))

    for s in (-1, 1):
        # Tasche a punta con doppia impuntura e bordo ribattuto.
        rows = []
        for level in (0, .029, .11, .71, .87, .92, .986, 1):
            row = []
            for j in range(40):
                u = 1-abs(j-20)/10
                x = s*8.46+u*(4.84+.57*level)
                bottom = 67.21+2.18*abs(u)
                z = bottom+(80.37-bottom)*level
                y = .173+(.526 if j > 20 else -.327)*min(1, (1-abs(u))*6)
                row.append(hip(x, z, 1, y+(.091 if level > .91 else 0)))
            rows.append(row)
        start = len(m.vertices)
        m.loft(PANTS, rows)
        cloth(m, [[start+40*j+i%40 for i in range(20, 41)] for j in range(len(rows))],
              32, 29, "cord", False)
        for pad in (.14, .44):
            seam = []
            for u, z in [(-5.09, 79.14), (-4.65, 69.47), (0, 67.74),
                         (4.65, 69.47), (5.09, 79.14), (0, 79.14), (-5.09, 79.14)]:
                seam.append(hip(s*8.46+u*(1-pad/5), z+pad, 1, .48))
            for a, b in zip(seam, seam[1:]):
                count = max(1, round((b-a).length/.64))
                for i in range(count):
                    points = []
                    for t in (0, .4, .77):
                        p = a.lerp(b, (i+t)/count)
                        points.append((*hip(p.x, p.z, 1, .919), .079))
                    m.tube(CUFF, points, 5)
        # Ingresso della tasca laterale e cucitura del carré sul retro.
        for sign, x0, x1, z0, z1 in [(-1, 11.32, 16.08, 86.93, 73.96),
                                      (1, .05, 15.43, 81.68, 84.29)]:
            path = [(*hip(s*(x0+(x1-x0)*t/22), z0+(z1-z0)*t/22, sign, .314), .216) for t in range(23)]
            m.tube(PANTS, path, 8)

    # Patta, cintura, bottone in metallo brunito e passanti.
    lathe(m, PANTS, [(0, .17, z, a, b) for z, a, b in
                     [(86.49, 15.03, 9.92), (86.66, 15.58, 10.28), (87.08, 15.68, 10.4),
                      (90.73, 15.19, 10.36), (91.09, 14.91, 10.14), (91.17, 14.36, 9.91)]], 60, .91)
    # Sulla cintura il velluto è tagliato nel verso opposto.
    def belt(t, v, lift):
        def power(u):
            return (1 if u >= 0 else -1)*abs(u)**.91
        return Vector(((15.66-.51*v+lift)*power(sin(t)),
                       .17-(10.4-.047*v+lift)*power(cos(t)), 87.02+3.74*v))

    for row in range(11):
        v = row/10
        rings = [[belt(tau*j/96, v+.035*sin(a), .022+.135*cos(a))
                  for j in range(96)] for a in (tau*k/6 for k in range(6))]
        m.loft(PANTS, rings, closed=True)
    for v in (.068, .913):
        for j in range(116):
            m.tube(CUFF, [(*belt(tau*(j+t)/116, v, .173), .053) for t in (0, .34, .68)], 5)
    for a in (-2.32, -1.41, -.52, .52, 1.41, 2.32, pi):
        m.box(PANTS, belt(a, .396, .32), (1.38, .65, 5.58),
              .21, .128, rotation=(0, 0, a*180/pi))
    m.box(PANTS, (1.08, -10.56, 88.84), (3.77, .77, 4.21), .35, .29)
    egg(m, PATCH, 1.12, -11.12, 88.86, .93, .26, .93, 16, 8)
    for dx in (0, .29):
        sweep(m, CUFF, [(*hip(x+dx, z, -1, .334), .087) for x, z in
                        [(-.48, 86.74), (-.46, 77.29), (-.28, 72.62),
                         (1.42, 74.46), (2.31, 77.04), (2.33, 86.5)]], 7, 4)


def shoe_parts(m, s):
    SAND = "MI_Camoscio"
    # Suola a barchetta, più stretta al tallone e sollevata sotto la punta.
    def local(x, y, z):
        return Vector((s*10.91+x*.976-s*.217*y, s*.217*x+.976*y, z))

    def signed(v, power):
        return (1 if v > 0 else -1)*abs(v)**power

    def floor(y):
        return .89*(max(0, -y-11)/9.6)**2 + .26*(max(0, y-3.6)/4)**2

    def edge(t, inset, h):
        y = -6.31-(14.84-inset)*signed(cos(t), .78)
        width = 5.57+.65*exp(-((y+13.3)/6.7)**2)-.37*exp(-((y+1.6)/3.35)**2)
        width += .65*exp(-((y+18.19)/2.92)**2)
        return local((width-inset)*signed(sin(t), .76), y, h+floor(y))

    def sole(slot, levels):
        m.loft(slot, [[edge(tau*i/96, inset, h) for i in range(96)] for inset, h in levels])

    sole(WOOD, [(.63, 0), (.28, .01), (.14, .2), (.14, .53)])
    sole(WHITE, [(.3, .36), (.1, .41), (0, .56), (0, 1.99), (.05, 2.13), (.14, 2.21),
                 (.04, 2.29), (.04, 2.54), (.22, 2.65), (.48, 2.67)])
    for i in range(88):
        m.tube(SOLE, [(*edge(tau*(i+t)/88, -.027, 1.84), .039) for t in (0, .35, .71)], 6)
    # Quota, semilarghezza e dorso del piede. Il collo è più basso sui fianchi.
    profile = [
        (-20.32, .56, 3.63), (-20.08, 2.11, 4.16), (-19.6, 3.31, 4.78),
        (-18.64, 4.26, 5.4), (-17.24, 5.01, 5.96), (-15.61, 5.48, 6.42),
        (-13.24, 5.71, 6.98), (-11.6, 5.78, 7.63), (-9.49, 5.74, 8.82),
        (-7.81, 5.56, 10.04), (-6.14, 5.23, 11.19), (-5.32, 5.03, 11.86),
        (-4.2, 4.93, 10.94), (-3.03, 4.88, 10.12), (-.68, 4.82, 9.56),
        (2.11, 4.99, 9.87), (4.11, 4.84, 10.51), (5.76, 4.42, 10.86),
        (6.51, 3.92, 10.69), (7.18, 3.15, 10.42), (7.59, 2.01, 10.04), (7.75, .53, 9.78)]

    def top(u, y, extra=0):
        width, height = interpolate(profile, y)
        a = u*pi/2
        x = (width+extra)*signed(sin(a), .93)
        base = 2.24+.85*floor(y)
        end = max(-1, min(1, (y+17)/3)) if y < -17 else max(0, min(1, (y-5)/2.5))
        return local(x, y+extra*end*.66+.243*max(0, -end), base+(height-base+extra)*max(0, cos(a))**.81)

    rows = []
    for y, width, h in profile:
        row = [top(i/20, y) for i in range(-20, 21)]
        row += [local(width*u, y, 2.28+floor(y)) for u in (.89, .38, 0, -.38, -.89)]
        rows.append(row)
    start = len(m.faces)
    m.loft(WHITE, rows)
    # Lo strato sotto il puntale conserva il colore del camoscio anche all'estremità.
    for i in range(start, len(m.faces)):
        y = sum((m.vertices[j].y*.976-s*.217*(m.vertices[j].x-s*10.91)) for j in m.faces[i])/len(m.faces[i])
        if y < -17.81 or y > 5.34:
            m.surface[i] = (SAND, m.surface[i][1])

    def panel(slot, path, rise=.16):
        # Pelle sottile ricavata direttamente sulla tomaia. I due risvolti di ogni
        # striscia rientrano nella tela ai bordi e si sovrappongono alle cuciture.
        grid = []
        for coords in path:
            row = [top(u, y, rise) for u, y in coords]
            row.extend(top(u, y, rise-.185) for u, y in coords[::-1])
            grid.append(row)
        a, b = grid[:2]
        if (a[1]-a[0]).cross(b[0]-a[0]).dot(a[0]-a[-1]) < 0:
            grid = [row[::-1] for row in grid]
        m.loft(slot, grid)

    # Puntale a ferro di cavallo e controtallone in camoscio color sabbia.
    toe = []
    for i in range(33):
        u = (i-16)/16
        end = -17.74+5.61*abs(u)**1.47
        toe.append([(u, -20.32+t*(end+20.32)) for t in (0, .13, .43, .76, .94, 1)])
    panel(SAND, toe, .163)
    heel = []
    for i in range(33):
        u = (i-16)/16
        end = 5.25-2.57*u*u
        heel.append([(u, end+t*(7.75-end)) for t in (0, .07, .27, .61, .93, 1)])
    panel(SAND, heel, .19)
    for i in range(32):
        m.tube(WHITE, [(*top(u, -17.91+5.15*abs(u)**1.44, .186), .043)
                       for u in ((i-16+t)/16 for t in (0, .37, .73))], 6)
    for sign in (-1, 1):
        for j in range(2):
            rows = []
            for i in range(15):
                t = i/14
                u = sign*(.294+.702*t)
                y = -10.97+3.46*j+t*4.85
                rows.append([(u, y+offset) for offset in (-1.09, -.96, 0, .96, 1.09)])
            panel(SHIRT, rows, .192)
        # Occhielliera obliqua in due pezzi, con impunture a filo.
        path = []
        for j in range(23):
            y = -14.56+j*.475
            path.append([(sign*(u+.08*j/22), y) for u in (.173, .203, .302, .417, .456)])
        panel(SAND, path, .32)
        for j in range(17):
            m.tube(WHITE, [(*top(sign*(.426+.07*(j+t)/17), -14.02+(j+t)*.56, .359), .037)
                           for t in (0, .36, .72)], 6)

    # Linguetta in tela imbottita e bordino alla caviglia.
    panel(WHITE, [[(i/32, -14.37+j*.501) for i in range(-8, 9)] for j in range(21)], .235)
    panel(SHIRT, [[(i/53, -6.54+j*.406) for i in range(-6, 7)] for j in range(5)], .34)
    for sign in (-1, 1):
        m.tube(SAND, [(*top(sign*u, y, .17), .32) for u, y in [
            (.29, -4.43), (.41, -3.32), (.51, -.69), (.51, .69), (.46, 2.42),
            (.31, 4.49), (.16, 5.56), (0, 5.79)]], 10)
    panel(SHIRT, [[(i/24, 5.4+j*.282) for i in range(-11, 12)] for j in range(9)], .339)
    lathe(m, WHITE, [(s*10.91, 0, z, r, r*1.14) for z, r in
                     [(7.72, 3.85), (10.84, 3.89), (12.68, 3.73), (14.63, 3.52), (16.15, 3.38), (16.92, 3.13)]], 28)

    # Cinque coppie di occhielli, con bordo e foro scuro.
    for j in range(5):
        y = -13.49+1.94*j
        u = .315+.018*j
        for sign in (-1, 1):
            center = top(sign*u, y, .358)
            across = (top(sign*u+.01, y)-top(sign*u-.01, y)).normalized()
            tangent = (top(sign*u, y+.05)-top(sign*u, y-.05)).normalized()
            normal = across.cross(tangent).normalized()
            tangent = normal.cross(across)
            rings = []
            for r, h in [(.42, -.055), (.43, .033), (.365, .107), (.284, .088), (.26, -.055)]:
                rings.append([center+across*r*cos(a)+tangent*r*sin(a)+normal*h
                              for a in (tau*k/16 for k in range(16))])
            m.loft(SOLE, rings, closed=True)
            if j < 4:
                path = []
                for i in range(17):
                    t = i/16
                    v = sign*(u*(1-t)-(u+.018)*t)
                    height = .393+(.30+sign*.22)*sin(pi*t)**.53
                    path.append((*top(v, y+1.94*t, height), .259))
                m.tube(WHITE, path, 10)
            else:
                sweep(m, WHITE, [(*top(sign*u*f, y-d, h), .25) for f, d, h in [
                    (1, 0, .35), (.82, .22, .76), (.41, .5, .99), (0, .68, 1.17)]], 10)
    # Le asole si piegano sul collo della scarpa. I capi scendono sui fianchi.
    for sign in (-1, 1):
        sweep(m, WHITE, [(*local(x*sign, y, z), .246) for x, y, z in
                         [(0, -6.31, 12.21), (2.12, -6.64, 12.75), (4.39, -7.16, 11.88),
                          (5.14, -8.13, 10.93), (4.88, -8.68, 10.08), (3.77, -8.38, 10.54),
                          (1.63, -7.52, 12.12), (0, -6.41, 12.42)]], 9, 3)
        sweep(m, WHITE, [(*local(x*sign, y, z), .224) for x, y, z in
                         [(0, -6.38, 12.39), (1.69, -7.34, 12.41),
                          (3.56, -8.32, 11.47), (5.36, -8.81, 9.42), (6.16, -9.83, 6.72)]], 8, 3)
    egg(m, WHITE, *local(0, -6.39, 12.43), .72, .65, .56)


def bind_preview(obj, sections):
    """Scheletro ridotto per la prova di posa in Blender. Manca il confronto col manichino del 007."""
    data = bpy.data.armatures.new("ProvaPosa")
    rig = bpy.data.objects.new("Armature", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, parent, a, b):
        joint = data.edit_bones.new(name)
        joint.head, joint.tail = Vector(a)/100, Vector(b)/100
        if parent:
            joint.parent = data.edit_bones[parent]

    bone("root", None, (0, 0, 0), (0, 0, 10))
    trunk = ["pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05",
             "neck_01", "neck_02", "head"]
    levels = [85, 94, 103, 112, 121, 129, 138, 143, 148, 172]
    for i, name in enumerate(trunk):
        bone(name, trunk[i-1] if i else "root", (0, 0, levels[i]), (0, 0, levels[i+1]))
    for s, suffix in [(-1, "_r"), (1, "_l")]:
        shoulder = (s*16, 0, 130)
        elbow = (s*34, 0, 107)
        wrist = (s*50.5, -8.5, 84.9)
        bone("clavicle"+suffix, "spine_05", (s*3, 0, 132), shoulder)
        bone("upperarm"+suffix, "clavicle"+suffix, shoulder, elbow)
        bone("lowerarm"+suffix, "upperarm"+suffix, elbow, wrist)
        bone("hand"+suffix, "lowerarm"+suffix, wrist, (s*56, -11.2, 77.1))
        knee = (s*9.17, -1, 46)
        ankle = (s*8.97, 0, 9)
        toe = (s*11.57, -12, 4)
        bone("thigh"+suffix, "pelvis", (s*8.2, 0, 85), knee)
        bone("calf"+suffix, "thigh"+suffix, knee, ankle)
        bone("foot"+suffix, "calf"+suffix, ankle, toe)
        bone("ball"+suffix, "foot"+suffix, toe, (s*13.09, -19, 3))
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {b.name: obj.vertex_groups.new(name=b.name) for b in data.bones}

    def assign(index, first, second=None, t=0):
        weight = min(1., max(0., t))
        if weight < 1:
            groups[first].add([index], 1-weight, "REPLACE")
        if weight > 0:
            groups[second].add([index], weight, "REPLACE")

    for part, suffix, start, end in sections:
        if part == "hand":
            wrist, axis, _, _ = wrist_frame(1 if suffix == "_l" else -1)
        for i in range(start, end):
            x, y, z = obj.data.vertices[i].co*100
            if part == "trousers":
                suffix = "_l" if x > 0 else "_r"
            x = abs(x)
            if part == "head":
                assign(i, "head")
            elif part == "trunk":
                k = max(0, min(len(trunk)-2, sum(z > h for h in levels)-1))
                assign(i, trunk[k], trunk[k+1], (z-levels[k])/(levels[k+1]-levels[k]))
            elif part == "arm":
                # Il peso dell'omero cresce con la distanza dalla cucitura.
                # Anche i punti sul lato dell'ascella seguono le stesse sezioni.
                row = (i-start)//28
                if row < 7:
                    weight = (.098, .259, .47, .674, .837, .946, 1)[row]
                    inner = min(1., max(0., (124-z)/6))
                    weight -= inner*(.073, .16, .237, .246, .195, .108, .03)[row]
                    assign(i, "clavicle"+suffix, "upperarm"+suffix, weight)
                elif z > 95:
                    assign(i, "upperarm"+suffix, "lowerarm"+suffix, (x-34+107-z+8)/16)
                else:
                    assign(i, "lowerarm"+suffix, "hand"+suffix, (x-50.5+84.9-z+4)/8)
            elif part == "hand":
                t = (obj.data.vertices[i].co*100-wrist).dot(axis)
                assign(i, "lowerarm"+suffix, "hand"+suffix, (t+4.4)/7.6)
            elif part == "trousers":
                if z > 67:
                    lateral = min(1, x/5.8 + max(0, 77-z)/9)
                    assign(i, "pelvis", "thigh"+suffix, min(1, (90-z)/14)*lateral)
                elif z > 23:
                    assign(i, "thigh"+suffix, "calf"+suffix, (53-z)/14)
                else:
                    assign(i, "calf"+suffix, "foot"+suffix, (14-z)/6)
            elif part == "shoe":
                assign(i, "foot"+suffix, "ball"+suffix, (-y-9)/6)
            else:
                assign(i, part+suffix)
    obj.parent = rig
    deform = obj.modifiers.new("ProvaPosa", "ARMATURE")
    deform.object = rig
    deform.use_deform_preserve_volume = True


def settle(m, sections):
    """Assesta il cardigan sulla sagoma interna prima di cucirvi tasche e bordi."""
    from mathutils.kdtree import KDTree
    import numpy as np

    # Vestibilità dei pantaloni. Il centro resta continuo al cavallo e
    # la riduzione tocca insieme le coste, i rammendi e le impunture.
    for part, _, start, end in sections:
        if part == "shoe":
            for v in m.vertices[start:end]:
                v.x -= 1.94 if v.x > 0 else -1.94
                v.z += max(0, v.z-2.67)*.104
        if part != "trousers":
            continue
        for index in range(start, end):
            p = m.vertices[index]
            a = min(1., max(0., (p.z-49)/17))
            axis = min(10.88, 10.36+.019*(45-p.z))*(1 if p.x > 0 else -1)
            narrow = .79+.03*exp(-((p.z-17)/4)**2)
            p.x = (1-a)*(axis*.979+(p.x-axis)*narrow)+a*.907*p.x
            p.x -= (1 if p.x > 0 else -1)*(1-a)*min(1.71, .90+.021*(55-p.z))
            p.y *= .85+.043*a

    # Superficie di calcolo. Gli scalfi condividono sia le molle del busto
    # sia quelle delle maniche. Il bordo del collo è sostenuto dalle spalle.
    ids = m.body+m.arms[-1]+m.arms[1]
    count = len(m.body)
    index = {v: i for i, v in enumerate(ids)}
    rest = np.array([m.vertices[v][:] for v in ids])
    seams = [index[v] for v in m.seams]
    z = rest[:, 2]
    x = np.abs(rest[:, 0])
    body = np.arange(len(ids)) < count
    fitted = rest.copy()
    # Sul torace e sui fianchi rimane un agio di circa un centimetro.
    width = np.interp(z, [71, 77, 84, 99, 110, 117, 129, 135, 139],
                      [.931, .914, .909, .881, .876, .873, .929, .954, 1])
    fitted[body, 0] *= width[body]
    fitted[body, 1] *= np.interp(z[body], [71, 87, 100, 114, 132, 139], [.925, .9, .877, .89, .93, 1])
    fitted[~body, 0] *= 1-.069*np.clip((z[~body]-114)/12, 0, 1)
    fitted[:, 2] -= .94*np.exp(-((x-17)/4.3)**2-((z-133)/5)**2)
    fitted[:, 2] -= 1.49*np.exp(-((x-15)/4.4)**2-((z-118)/3.2)**2)
    # La massa dell'orlo e l'apertura dei due lembi distribuiscono la trazione.
    fitted[body, 2] += (.80*np.sin(rest[body, 0]*.15-.72)+.63*np.sign(rest[body, 1]))*np.exp(
        -((z[body]-74)/11)**2)
    fitted[body, 0] += .72*np.sign(rest[body, 0])*np.exp(-((z[body]-72)/8)**2-(x[body]/7)**2)

    springs = set()
    for face in m.faces:
        if len(face) == 4 and all(v in index for v in face):
            a, b, c, d = (index[v] for v in face)
            for i, j in [(a, b), (b, c), (c, d), (d, a), (a, c), (b, d)]:
                springs.add((min(i, j), max(i, j)))
    a, b = np.asarray(sorted(springs)).T
    target = np.linalg.norm(fitted[b]-fitted[a], axis=1)
    degree = np.bincount(np.r_[a, b], minlength=len(ids)).clip(min=1)[:, None]
    # Sezioni ellittiche del bacino, della vita, del torace e della clavicola.
    cross = [71, 80, 90, 101, 111, 121, 127, 134, 139]
    radii = np.array([np.interp(z, cross, values) for values in [
        [15.52, 15.71, 14.76, 12.62, 12.82, 13.23, 13.97, 12.52, 6.05],
        [10.22, 10.51, 10.35, 8.86, 9.03, 9.79, 10.17, 8.17, 6.02]]]).T
    pin = np.where(body, .027, .093)
    pin[z > 135.9] = .83
    pin[(z < 91) & ~body] = .91
    pin[(x < 5) & (rest[:, 1] < 0)] = .15
    pin[seams] = .081
    axis = np.zeros_like(rest)
    axis[:, 2] = 1
    gravity = .077+.051*np.exp(-((z-80)/8)**2)
    p = fitted.copy()
    velocity = np.zeros_like(p)
    for _ in range(40):
        old = p.copy()
        p += .77*velocity - gravity[:, None]*axis
        for _ in range(4):
            edge = p[b]-p[a]
            strain = 1-target/np.maximum(np.linalg.norm(edge, axis=1), 1e-6)
            force = edge*strain[:, None]
            impulse = np.zeros_like(p)
            np.add.at(impulse, a, force)
            np.add.at(impulse, b, -force)
            p += .94*impulse/degree
            p += pin[:, None]*(fitted-p)
            # La stoffa scivola sulla sagoma. Un vincolo di curvatura elimina
            # lo spigolo della giunzione e lascia aperto lo spazio sotto il braccio.
            distance = np.linalg.norm(p[:, :2]/radii, axis=1)
            contact = body & (distance < 1) & (z < 135)
            p[contact, :2] /= distance[contact, None].clip(min=.2)
            mean = np.zeros_like(p)
            np.add.at(mean, a, p[b])
            np.add.at(mean, b, p[a])
            bend = mean/degree-p
            p[seams] += .39*bend[seams]
            p += .109*bend*np.exp(-((z-126)/9)**2)[:, None]
        velocity = p-old

    # Il lato interno del giro manica percorre un arco molto più breve della
    # testa. Ripartire le prime sezioni evita che si accavallino sotto l'ascella.
    for side in (-1, 1):
        start = 28 if side > 0 else 0
        rings = np.array(seams[start:start+28]+[index[v] for v in m.arms[side][:28*6]]).reshape(-1, 28)
        inner = np.clip((124.5-p[rings[0], 2])/7.0, 0, 1)
        # Lo scalfo sale verso la piega ascellare. Il margine anteriore e
        # quello posteriore rientrano nel torace senza formare una punta.
        p[rings[0], 2] += 1.79*inner
        p[rings[0], 0] -= side*1.14*inner
        p[rings[0], 1] *= 1+.115*inner
        for k in range(1, 6):
            t = k/6
            middle = (1-t)*p[rings[0]] + t*p[rings[-1]]
            middle[:, 2] += (2.08-2.33*inner)*np.sin(t*np.pi)
            middle[:, 0] -= side*inner*1.41*np.sin(t*np.pi)
            fade = (inner*.68+.31)[:, None]
            p[rings[k]] += fade*(middle-p[rings[k]])
        for _ in range(4):
            q = p[rings]
            p[rings[1:-1]] += .36*((q[:-2]+q[2:])*.5-q[1:-1])
        # Deformazione continua della stoffa su clavicola e deltoide.
        for _ in range(6):
            smooth = np.zeros_like(p)
            np.add.at(smooth, a, p[b])
            np.add.at(smooth, b, p[a])
            indices = rings[:4]
            p[indices] += .24*(smooth[indices]/degree[indices]-p[indices])
        # Accompagna il giro della manica sul fianco nella zona di compressione.
        p[rings[0], 0] -= side*inner*1.08
        p[rings[0], 2] += inner*.79
        p[rings[1], 0] -= side*inner*.58
        # Il bordo sopra la spalla segue la pendenza della clavicola.
        cap = p[rings[0]]
        slope = np.clip((cap[:, 2]-122)/10, 0, 1)
        p[rings[0], 0] += .91*side*slope
        p[rings[1], 0] += .45*side*slope
        p[rings[0], 2] -= .61*slope
        p[rings[1], 2] -= .29*slope
        for k in range(1, 6):
            p[rings[k], 0] -= side*.88*slope*np.sin(k*np.pi/6)
    # La piega laterale si perde nel bordo della tasca.
    side = np.exp(-((np.abs(p[:, 0])-13.4)/4.3)**2)
    fold = np.sin((p[:, 2]-.52*p[:, 0])*.65 + p[:, 1]*.19)
    tension = np.exp(-((p[:, 2]-103)/10)**2)
    # Il peso dei pannelli tiene il fianco quasi verticale fra scalfo e tasca.
    ease = np.exp(-((p[:, 2]-111.6)/8.4)**2)*np.clip(1-(p[:, 1]/10.8)**2, 0, 1)
    p[body, 0] += (side*(2.23*ease*np.sign(p[:, 0])+.88*fold*tension))[body]
    p[body, 1] += (.96*side*fold*tension)[body]

    # I particolari cuciti si spostano con il pannello al quale appartengono.
    for part, suffix, start, end in sections:
        if part not in ("trunk", "arm"):
            continue
        samples = m.body if part == "trunk" else m.arms[1 if suffix == "_l" else -1]
        tree = KDTree(len(samples))
        for v in samples:
            tree.insert(m.vertices[v], index[v])
        tree.balance()
        delta = p-rest
        for v in range(start, end):
            if v in index or (part == "trunk" and m.vertices[v].z > 136.5):
                continue
            near = tree.find_n(m.vertices[v], 8)
            weights = [1/(.92+d*d) for _, _, d in near]
            d = sum((Vector(delta[j])*w for w, (_, j, _) in zip(weights, near)), Vector())
            m.vertices[v] += d/sum(weights)
    for i, v in enumerate(ids):
        m.vertices[v] = Vector(p[i])


def build(name, panels=None):
    m = Model()
    m.panels = panels
    m.gesture = {}
    m.arms = {}
    delta, blink = {}, {}
    sections = []

    def section(part, suffix=""):
        start = sections[-1][3] if sections else 0
        sections.append((part, suffix, start, len(m.vertices)))

    head(m, delta, blink)
    hair(m)
    section("head")
    rims = sweater(m)
    section("trunk")
    trousers(m)
    section("trousers")
    for s, suffix in [(-1, "_r"), (1, "_l")]:
        sleeve(m, s, rims[s])
        section("arm", suffix)
        hand(m, s)
        section("hand", suffix)
        shoe_parts(m, s)
        section("shoe", suffix)
    settle(m, sections)
    # Variante 03 ad alta definizione autorizzata per il 006. Il costo in gioco è da misurare.
    obj = m.finish(name, limit=None)
    obj.shape_key_add(name="Basis")
    shapes = [("BoccaAperta", delta), ("OcchiChiusi", blink)]
    if m.gesture:
        shapes.append(("Saluto", m.gesture))
    for label, offsets in shapes:
        key = obj.shape_key_add(name=label, from_mix=False)
        key.value = 0.0
        for i, change in offsets.items():
            key.data[i].co += Vector(change)/100
    if panels is not None:
        # Gruppi di selezione per isolare i capi nella tavola di Blender.
        for label, parts in [("Pantaloni", {"trousers"}), ("Scarpe", {"shoe"}), ("Cardigan", {"arm", "trunk"})]:
            group = obj.vertex_groups.new(name=label)
            for part, _, start, end in sections:
                if part in parts:
                    group.add(list(range(start, end)), 1, "REPLACE")
    bind_preview(obj, sections)
    return obj


if __name__ == "__main__":
    export_model(__file__, build, character=True)
