"""Primo studio del doppiatore del confronto 07, variante a destra. Coordinate di progetto in cm."""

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
    return cy-depth*sqrt(max(0, 1-(x/width)**2))-cheek


def head(m, delta):
    # Le labbra appartengono alla stessa superficie del mento. Le righe centrali
    # scorrono verso il basso quando si apre la bocca, mentre i denti restano fermi.
    cols = 56
    rows = [143, 143.4, 144.6, 146.5, 147.6, 148.56, 148.88, 148.92,
            148.97, 149.02, 149.4, 150.25, 151, 152.5, 154, 155.2, 156.5,
            158, 159.5, 161, 162, 164.5, 168, 171, 174, 175.8]
    start = len(m.vertices)
    for k, z in enumerate(rows):
        width, cy, depth = measures(z)
        for i in range(cols):
            a = (i-cols//2)*tau/cols
            x = width*sin(a)
            y = face_y(x, z) if cos(a) > 0 else cy-depth*cos(a)
            u = (i-cols//2)/6
            smile = exp(-(abs(u)/1.23)**6)
            jaw = max(0, cos(a))
            height = z
            motion = -1.45*jaw if k <= 3 else 0
            if 4 <= k <= 11:
                w = max(0, 1-u*u)
                lift = min(1.0, u*u) + .42*u
                height += lift*smile*(.5 if k in (4, 11) else 1)
                if 5 <= k <= 9:
                    height += (149-z)*min(1.0, abs(u)**4)*smile
                y -= (.15, .55, .48, .46, .45, .47, .45, .23)[k-4]*smile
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
    # Dorso del naso lungo, radice incassata, punta e narici.
    lathe(m, SKIN, [(0, -11.9, 151.7, .68, 1.05), (0, -12, 152.2, 1.86, 2.6),
                    (0, -12.15, 153.25, 2.18, 3.27), (0, -12.05, 154, 1.8, 3.02),
                    (0, -11.5, 156.5, 1.36, 2.55), (0, -10.6, 161, 1.22, 1.24),
                    (0, -10, 163.6, 1.46, .74)], 12, .78)
    for s in (-1, 1):
        egg(m, LIP, s*1.35, -13.1, 152.38, .45, .67, .23, 8, 5)
        egg(m, SKIN, s*9.9, -.55, 157.25, 2.65, 1.94, 3.8, 12, 8)
        egg(m, LIP, s*10.55, -1.84, 157.45, 1.42, .69, 2.44, 10, 6)
        egg(m, SKIN, s*10.12, -2.22, 156.5, .82, .58, 1.35, 8, 5)
        eye(m, s)


def eye(m, s):
    """Palpebra, occhio e pupilla condividono la curvatura del viso."""
    center = 4.35*s
    z = 159.6 + (.21 if s < 0 else -.1)

    def surf(u, v, bias=0):
        x = center+u
        bulge = 1.25*max(.03, 1-(u/3.05)**2-(v/2.5)**2)
        return x, face_y(x, z+v)-bulge-bias, z+v

    def lid(u):
        return .44-.12*s*u-.052*u*u

    n = 16
    start = len(m.vertices)
    for i in range(n+1):
        t = 2*i/n-1
        u = 2.72*t
        arc = sqrt(max(.003, 1-t*t))
        top = lid(u)
        bottom = top-1.92*arc
        for v, offset in ((bottom-.7*arc, -.12), (bottom-.32*arc, .13),
                          (bottom, .06), ((bottom+top)/2, 0), (top, .04),
                          (top+.28*arc, .18), (top+1.6*arc, .08), (top+2.25*arc, -.32)):
            m.vertices.append(Vector(surf(u, v, offset)))
        if i:
            for j, slot in enumerate((SKIN, SKIN, WHITE, WHITE, HAIR, SKIN, SKIN)):
                a = start+(i-1)*8+j
                m.face((a, a+8, a+9, a+1), slot, True)
    # L'iride si arresta sotto la palpebra. Un piccolo punto luce rimane leggibile a distanza.
    for slot, r, h in ((HAIR, 1.02, .112), (DARK, .65, .15)):
        start = len(m.vertices)
        for i in range(13):
            t = (i/6-1)*.997
            u = t*r+.45
            d = r*sqrt(1-t*t)
            low = -.03-d
            high = min(lid(u), -.03+d)
            for v in (low, (low+high)/2, high):
                m.vertices.append(Vector(surf(u, v, h)))
            if i:
                for j in (0, 1):
                    a = start+(i-1)*3+j
                    m.face((a, a+3, a+4, a+1), slot, True)
    egg(m, WHITE, *surf(.21, .08, .21), .135, .12, .135, 7, 4)
    arch = .55 if s == -1 else -.25
    sweep(m, HAIR, [(s*x, face_y(s*x, h+arch)-.25, h+arch, r)
                    for x, h, r in [(1.48, 165.3, .32), (2.1, 165.35, .97),
                                    (3.4, 164.8, 1.02), (5.9, 164, .89),
                                    (7.4, 163.0, .61), (8.05, 162, .14)]], 9, 3)


def hair(m):
    # Calotta bassa sulla nuca, attaccatura irregolare sulle tempie.
    rings = []
    for j in range(8):
        ring = []
        for i in range(30):
            a = tau*i/30
            bottom = 161 + 7*cos(a) + 1.4*cos(2*a) + .7*sin(3*a)
            t = j/7
            z = bottom + t*(177.6-bottom)
            width, cy, depth = measures(min(z, 175.8))
            extra = .48 + .9*sin(pi*t) - 3.35*t**20
            ring.append(((width+extra)*sin(a), cy+.36-(depth+extra)*cos(a)+1.2*max(0, -cos(a))*(1-t), z))
        rings.append(ring)
    m.loft(HAIR, rings)
    for s in (-1, 1):
        sweep(m, HAIR, [(s*9, -4.7, 157, .45), (s*9.3, -4.7, 159.5, 1.03),
                        (s*9.5, -4.9, 164, 1.43), (s*8.6, -6, 169, 2.16),
                        (s*6, -4, 172, 2.28)], 10, 3)
        for j in range(3):
            sweep(m, HAIR, [(s*8.3, -6, 168+j, 1.4), (s*9.6, -2, 165+j*2, 1.65),
                            (s*9.85, 2, 163+j*2.7, 1.76), (s*8.7, 6, 162+j*3, 1.41),
                            (s*6.9, 9, 161+j*3, .18)], 9)
    # Una grande onda ripiegata verso la tempia, tre ciuffi più corti sul lato opposto.
    for j in range(3):
        sweep(m, HAIR, [(4, -8.6+j*2.4, 169.6, 1.1), (3.5, -10+j*2.6, 173+1.35*j, 2.15),
                        (.2, -10+j*2.8, 174.5+1.37*j, 2.74), (-4, -10+j*2.7, 171.7+j*1.4, 3.1),
                        (-8.4, -8+j*2.7, 169.2+j*1.4, 2.58), (-11.6, -5.3+j*2.5, 169.6+j, 1.28),
                        (-12.7, -4+j*2.1, 171.8+j, .12)], 12, 3)
        sweep(m, HAIR, [(3.9, -8+j*2, 169, 1.21), (6.2, -8.4+j*2.25, 171+j, 2.22),
                        (8.3, -7+j*2, 170+j, 2.15), (10.4, -4+j*2, 167+j, 1.92),
                        (11.4, -1+j*2, 165+j, .15)], 10, 3)


def sweater(m):
    # Polsino in vita, piccole pieghe spostate su un fianco, spalle spioventi e girocollo.
    lathe(m, SHIRT, [(0, 0, 87.6, 15.78, 11.84), (0, 0, 88, 16.32, 12.34),
                     (0, 0, 91.4, 16.4, 12.3), (0, 0, 92, 15.92, 12.05)], 28)
    rings = []
    for z, width, depth, shift in [
        (91.45, 15.9, 11.85, 0), (92, 16.25, 12.33, .3), (93.75, 16.93, 13.11, 1.0),
        (95.6, 16.75, 12.89, 1.6), (97.2, 15.05, 11.75, 1.1), (99, 15.42, 12, 1.5),
        (102, 14.92, 11.5, 1.2), (109, 14.75, 11.32, .5), (118, 16.3, 12.05, .25),
        (126, 18.5, 12.25, .3), (131.4, 19.75, 11, 0), (134.5, 18.85, 9.95, 0),
        (137.45, 13, 8.15, 0), (139, 7.8, 7.1, 0)]:
        row = []
        for i in range(28):
            a = tau*i/28
            fold = shift*(sin(3*a+.16*z)+.27*sin(5*a))
            row.append(((width+.3*fold)*sin(a), -(depth+.32*fold)*cos(a), z+fold))
        rings.append(row)
    m.loft(SHIRT, rings)
    lathe(m, SHIRT, [(0, 0, 137.75, 8.7, 7.7), (0, 0, 138.3, 8.9, 7.8),
                     (0, 0, 139.7, 8.1, 7.2), (0, 0, 140.1, 7.55, 6.7),
                     (0, 0, 139.7, 6.52, 5.85)], 28)
    lathe(m, SKIN, [(0, 0, 138, 7.01, 6.25), (0, 0, 140, 6.48, 5.8),
                    (0, .45, 143.5, 5, 5.42), (0, .35, 148, 5.04, 5.7),
                    (0, .2, 153, 5.76, 6.15)], 20)


def sleeve(m, s):
    m.tube(SHIRT, [(s*x, y, z, r) for x, y, z, r in [
        (12.6, 0, 130.3, 5.2), (15.8, 0, 129.5, 6.8), (19.1, .1, 127.35, 7.3),
        (23, .6, 123, 6.83), (28, .9, 115.3, 6.05), (30.4, 1.28, 112.6, 6.2),
        (32, .68, 110.6, 5.72), (33.4, .45, 109.2, 6.47), (34, 0, 107, 6.07),
        (34.55, -.5, 105, 5.58), (35.8, -1.1, 104.2, 6.01), (36.8, -1.6, 102.6, 5.3),
        (38, -2.35, 101, 5.6), (39.5, -3, 99.3, 4.8)]], 16)
    m.tube(SHIRT, [(s*x, y, z, r) for x, y, z, r in [
        (36.8, -1.6, 102.7, 5.01), (37, -1.8, 102.3, 5.82), (37.5, -2, 101.8, 6.02),
        (39.3, -2.9, 99.3, 5.82), (39.7, -3.1, 98.8, 5.2), (39.7, -3.1, 98.8, 4.1)]], 16)
    m.tube(SKIN, [(s*x, y, z, r) for x, y, z, r in [
        (38, -2, 101, 4.28), (40, -3.2, 98.3, 4.2), (43, -4.7, 94.5, 3.74),
        (47, -6.7, 89.2, 2.91), (50.5, -8.5, 84.9, 2.46), (52.1, -9.2, 83, 2.51)]], 14)


def hand(m, s):
    # Palmo e falangi nel riferimento del polso, pollice in avanti.
    axis = Vector((s*.56, -.27, -.78)).normalized()
    across = Vector((s*.25, .96, -.13)).normalized()
    normal = axis.cross(across).normalized()
    across = normal.cross(axis)
    wrist = Vector((s*50.5, -8.5, 84.9))

    def local(t, u, v):
        return wrist + axis*(1.09*t) + (across*u + normal*(s*v))*(1+.14*min(1, max(t/5, 0)))

    rings = []
    for t, u, a, b in [(-1, 0, 2.45, 2.31), (1.7, 0, 2.67, 2.5), (4.3, -.25, 3.92, 2.37),
                       (7, 0, 4.4, 1.96), (9.13, .15, 4.15, 1.51), (9.6, 0, 3.86, 1.08)]:
        rings.append([local(t, u+a*cos(i*tau/14), b*sin(i*tau/14)*s) for i in range(14)])
    m.loft(SKIN, rings)
    for i, length in enumerate((7.65, 8.55, 7.8, 6.23)):
        u = (i-1.5)*2.02
        width = 1.24 if i != 3 else 1.08
        path = [(*local(9+t*length, u*(1+.51*t), -.1-.85*t*t), width*r)
                for t, r in [(0, 1), (.31, .97), (.67, .84), (.9, .8), (.98, .62), (1.048, .32)]]
        m.tube(SKIN, path, 8)
    m.tube(SKIN, [(*local(t, u, v), r) for t, u, v, r in [
        (3, -1.3, -.23, 1.9), (4.7, -3.1, -.9, 1.92), (6.4, -4.31, -1.69, 1.53),
        (8.4, -5.89, -2.16, 1.23), (10.8, -6.73, -2.75, 1.13),
        (11.4, -6.89, -2.86, .84), (11.71, -6.95, -2.9, .48)]], 10)


def leg(m, s):
    profile = [
        (13, -.64, 8.43, 6.22, 7.6), (13, -.64, 9.1, 6.45, 7.75), (13, .15, 11.1, 6.73, 7.5),
        (12.95, .25, 12.4, 6.19, 6.44), (12.95, .49, 13.4, 6.74, 6.83),
        (12.75, .1, 16.4, 6.6, 6.72), (12.65, .3, 22, 6, 6.15),
        (12.26, .63, 31.5, 6.85, 7.1), (12, .36, 38.5, 6.86, 7.05),
        (11.79, -.4, 43.1, 6.29, 6.88), (11.69, -1, 45, 6.79, 7.24),
        (11.66, -1.23, 46.7, 6.47, 7.11), (11.51, -1, 49.2, 6.83, 7.27),
        (11.03, -.55, 52.3, 6.61, 7.53), (10.72, .11, 61, 7.03, 8.6),
        (9.5, .22, 73, 7.72, 9.47), (8.3, .35, 79, 8.1, 10.05),
        (7.2, .4, 84, 8.5, 10.02), (6, .3, 90, 8.22, 9.84)]
    rings = []
    for x, y, z, a, b in profile:
        fold = .84 if 11 <= z <= 17 or 42 < z < 52 else 0
        rings.append([(u, v, h+fold*sin(tau*i/18*2+z*.39))
                      for i, (u, v, h) in enumerate(oval(s*x, y, z, a, b, 18, .89))])
    m.loft(PANTS, rings)


def shoe_parts(m, s):
    # Suola, tomaia e tre passanti della scarpa.
    def shoe(slot, levels):
        rings = []
        for z, y, a, b in levels:
            rings.append([(u-s*.122*v, v, z) for u, v, _ in oval(s*13, y, z, a, b, 20, .74)])
        m.loft(slot, rings)

    shoe(SOLE, [(0, -6, 6.37, 13.1), (.46, -6, 6.85, 13.66),
                (1.88, -6, 6.92, 13.76), (2.43, -6, 6.62, 13.46)])
    shoe(WHITE, [(2.27, -6, 6.6, 13.44), (3.15, -6, 6.66, 13.32), (5.38, -6, 6.4, 12.9),
                 (6.13, -5.36, 6.19, 12.05), (7.07, -2.52, 5.93, 9.25),
                 (8.95, -.87, 5.74, 7.59), (10.35, 0, 5.26, 6.11)])
    for j in range(3):
        y = -12.85+j*2.09
        z = 6.91+j*.66
        m.tube(WHITE, [(s*(13-.122*y)+x, y+.1*abs(x), z-.084*x*x, .37)
                       for x in (-3.82, -2.4, 0, 2.4, 3.82)], 6)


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
        knee = (s*11.7, -1, 46)
        ankle = (s*13, 0, 9)
        toe = (s*14.4, -12, 4)
        bone("thigh"+suffix, "pelvis", (s*8.2, 0, 85), knee)
        bone("calf"+suffix, "thigh"+suffix, knee, ankle)
        bone("foot"+suffix, "calf"+suffix, ankle, toe)
        bone("ball"+suffix, "foot"+suffix, toe, (s*15.3, -19, 3))
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {b.name: obj.vertex_groups.new(name=b.name) for b in data.bones}

    def assign(index, first, second=None, t=0):
        weight = min(1., max(0., t))
        if weight < 1:
            groups[first].add([index], 1-weight, "REPLACE")
        if weight > 0:
            groups[second].add([index], weight, "REPLACE")

    for part, suffix, start, end in sections:
        for i in range(start, end):
            x, y, z = obj.data.vertices[i].co*100
            x = abs(x)
            if part == "head":
                assign(i, "head")
            elif part == "trunk":
                k = max(0, min(len(trunk)-2, sum(z > h for h in levels)-1))
                assign(i, trunk[k], trunk[k+1], (z-levels[k])/(levels[k+1]-levels[k]))
            elif part == "arm":
                if z > 119:
                    assign(i, "clavicle"+suffix, "upperarm"+suffix, (x-10)/10)
                elif z > 95:
                    assign(i, "upperarm"+suffix, "lowerarm"+suffix, (x-34+107-z+6)/12)
                else:
                    assign(i, "lowerarm"+suffix, "hand"+suffix, (x-50.5+84.9-z+4)/8)
            elif part == "leg":
                if z > 67:
                    assign(i, "pelvis", "thigh"+suffix, (90-z)/14)
                elif z > 23:
                    assign(i, "thigh"+suffix, "calf"+suffix, (53-z)/14)
                else:
                    assign(i, "calf"+suffix, "foot"+suffix, (14-z)/6)
            elif part == "shoe":
                assign(i, "foot"+suffix, "ball"+suffix, (-y-9)/6)
            else:
                assign(i, part+suffix)
    obj.parent = rig
    obj.modifiers.new("ProvaPosa", "ARMATURE").object = rig

def build(name):
    m = Model()
    delta = {}
    sections = []

    def section(part, suffix=""):
        start = sections[-1][3] if sections else 0
        sections.append((part, suffix, start, len(m.vertices)))

    head(m, delta)
    hair(m)
    section("head")
    sweater(m)
    section("trunk")
    lathe(m, PANTS, [(0, .35, 78.7, 3.6, 5.35), (0, .3, 81, 11.6, 9.57), (0, .25, 84, 15.11, 10.76),
                     (0, .2, 88, 14.96, 10.65), (0, .2, 92, 13.2, 9.5)], 24, .81)
    section("pelvis")
    for s, suffix in [(-1, "_r"), (1, "_l")]:
        sleeve(m, s)
        section("arm", suffix)
        hand(m, s)
        section("hand", suffix)
        leg(m, s)
        section("leg", suffix)
        shoe_parts(m, s)
        section("shoe", suffix)
    obj = m.finish(name, 20000)
    obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name="BoccaAperta")
    for i, change in delta.items():
        key.data[i].co += Vector(change)/100
    bind_preview(obj, sections)
    return obj


if __name__ == "__main__":
    export_model(__file__, build, character=True)
