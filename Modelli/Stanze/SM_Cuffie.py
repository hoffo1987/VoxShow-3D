"""Cuffie circumaurali da studio con cavo staccabile, poggiate sul rack."""

import sys
from math import cos, dist, pi, radians, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


BLACK = "MI_Metallo"
BRASS = "MI_Ottone"
WOOD = "MI_Legno"
FELT = "MI_Tela"
LEATHER = "MI_Suola"
STEEL = "MI_Alluminio"
CENTER = 15.15


def leather_cover(m, rings, closed):
    # Sviluppo della pelle seguendo le lunghezze della cucitura e del risvolto.
    # Sulle pieghe una proiezione assiale spezzerebbe la continuità del rilievo.
    def distances(points, repeat):
        steps = [0.]
        for a, b in zip(points, points[1:]):
            steps.append(steps[-1]+dist(a, b))
        return [s*repeat/steps[-1] for s in steps]

    section = rings[5 if closed else len(rings)//2]
    profile = [ring[0] for ring in rings]
    u = distances(section+section[:1], 3 if closed else 1)
    v = distances(profile+profile[:1] if closed else profile, 1 if closed else 3)
    start = len(m.faces)
    m.loft(LEATHER, rings, closed=closed)
    return start, u, v


def cushion(m, side):
    # Profilo del rivestimento chiuso a ciambella. Il terzo valore misura
    # la libertà della pelle tra il cordoncino esterno e il risvolto interno.
    profile = ((4.47, 3.14, .75), (4.29, 3.32, .68), (4.23, 3.52, .47),
               (4.25, 3.77, .44), (4.35, 4.02, .67), (4.54, 4.24, .93),
               (4.86, 4.47, 1.), (5.16, 4.59, .87), (5.29, 4.61, .52),
               (5.49, 4.49, 0), (5.72, 4.62, .52), (5.94, 4.6, .84),
               (6.15, 4.54, .74), (6.54, 4.17, .29), (6.72, 3.63, 0),
               (6.69, 2.9, 0), (6.36, 2.47, 0), (5.81, 2.33, .13),
               (5.45, 2.35, .46), (5.13, 2.42, .61), (4.91, 2.55, .82),
               (4.73, 2.71, .91))
    rings = []
    for i, (x, r, freedom) in enumerate(profile):
        # La piega entra lungo la normale alla sezione, così la parte che
        # tocca l'orecchio è più liscia di quella raccolta presso il filo.
        px, pr, _ = profile[i-1]
        qx, qr, _ = profile[(i+1) % len(profile)]
        nx, nr = qr-pr, px-qx
        scale = freedom/(nx*nx+nr*nr)**.5
        row = []
        for j in range(184):
            a = side*tau*j/184
            phase = 23*a+.82*sin(4*a+side)+.69*sin(7*a+.8*x)+.7*(r-3.2)*sin(3*a+x)
            deep = (.5+.5*cos(phase))**3
            gather = (.5+.5*sin(5*a+side*.37))*sin(13*a+1.6*x)
            amount = scale*((.109+.055*sin(5*a+side))*(deep-.24)+.038*gather)
            radius = r+nr*amount
            row.append((side*(x+nx*amount), radius*cos(a), CENTER+1.156*radius*sin(a)))
        rings.append(row)
    return leather_cover(m, rings, True)


def cup(m, side):
    # Le sezioni ovali ruotano intorno all'asse X. Il verso della sezione si
    # inverte a sinistra per lasciare sempre all'esterno le normali.
    def profile(slot, rings, closed=False, steps=56):
        sections = []
        for x, r in rings:
            section = []
            for i in range(steps):
                a = side*tau*i/steps
                section.append((side*x, r*cos(a), CENTER+1.156*r*sin(a)))
            sections.append(section)
        m.loft(slot, sections, closed=closed)

    # Bordino interno e guarnizione in battuta sulla calotta.
    profile(FELT, [(5.69, 2.36), (5.75, 2.29), (5.85, 2.28),
                   (5.92, 2.34), (5.81, 2.42)], closed=True, steps=64)
    profile(BLACK, [(5.33, 4.5), (5.34, 4.65), (5.49, 4.73), (5.62, 4.65),
                    (5.65, 4.49)], closed=True, steps=72)
    profile(BLACK, [(6.33, 2.84), (6.51, 4.11), (6.81, 4.41), (7.18, 4.52),
                    (7.74, 4.46), (8.28, 4.23), (8.61, 3.89)])
    # La tela interna lascia un'ombra nella cavità ovale. La griglia è sotto il labbro del cuscinetto.
    profile(FELT, [(6.13, 2.21), (6.17, 2.42), (6.41, 2.49)], steps=40)
    profile(BLACK, [(6.19, 2.17), (6.06, 2.19), (6.05, 2.31), (6.24, 2.4)], closed=True, steps=40)
    for i in range(-5, 6):
        y = i*.366
        h = 1.156*(2.23**2-y*y)**.5
        m.rod(BLACK, (side*6.112, y, CENTER-h), (side*6.112, y, CENTER+h), .066, 6)
    profile(BRASS, [(7.21, 4.45), (7.24, 4.55), (7.39, 4.54), (7.43, 4.44)])
    profile(WOOD, [(7.87, 4.21), (8.32, 4.31), (8.72, 4.28), (9.13, 4.17),
                   (9.49, 3.96), (9.87, 3.59), (10.13, 3.11), (10.37, 2.38)])
    profile(BLACK, [(10.29, 2.49), (10.49, 2.55), (10.63, 2.47),
                    (10.71, 2.26), (10.78, 1.32)])
    profile(BRASS, [(10.51, 2.37), (10.51, 2.58), (10.62, 2.56), (10.64, 2.39)], closed=True)

    # Il punto di cucitura scavalca il cordoncino del cuscinetto.
    for i in range(38):
        a = i*tau/38+.009*sin(7*tau*i/38+side)
        path = []
        for dx, da, r in ((-.32, 0, 4.42), (-.19, .013, 4.69), (0, .026, 4.77),
                          (.19, .039, 4.69), (.32, .052, 4.42)):
            path.append((side*(5.49+dx), r*cos(a+da), CENTER+1.156*r*sin(a+da), .044))
        m.tube(WOOD, path, 5)
    for i, size in enumerate((.47, 1.25, 2.36, 1.35, 1.97, .86, .35)):
        y = (i-3)*.38
        m.rod(BRASS, (side*10.79,y,CENTER-size/2), (side*10.79,y,CENTER+size/2), .096, 10)
    # Corone concentriche e aperture di sfogo intorno al simbolo della forma d'onda.
    profile(BRASS, [(10.7, 1.65), (10.809, 1.63), (10.817, 1.56), (10.703, 1.53)], closed=True)
    for i in range(16):
        a = i*tau/16
        u, h = 1.98*cos(a), CENTER+2.29*sin(a)
        if i % 4:
            m.collar(STEEL, (side*10.74, u, h), (1, 0, 0), .179, .132, .129, 10)
            m.rod(FELT, (side*10.68, u, h), (side*10.759, u, h), .138, 10)
        else:
            m.rod(BRASS, (side*10.68, u, h), (side*10.84, u, h), .19, 14)
            m.rod(BLACK, (side*10.83, u, h), (side*10.87, u, h), .09, 6)

    # Forcella articolata sui due fianchi, con perni a brugola.
    arc = [(side*8.46, 4.76*cos(pi*i/32), CENTER+5.73*sin(pi*i/32), .31)
           for i in range(33)]
    m.tube(BLACK, arc, 16)
    m.tube(BRASS, [(x+side*.29, y, z, .101) for x, y, z, _ in arc], 8)
    for sign in (-1,1):
        def spindle(y):
            return (side*8.46, sign*y, CENTER)
        # Boccola del giunto, rasamento e testa del perno. Il bordo esagonale
        # arriva al piano di posa come nella cuffia originale.
        m.tube(BLACK, [(*spindle(y), r) for y, r in (
            (4.01, .69), (4.36, .86), (4.62, .94), (4.91, .94), (5., .83))], 32)
        m.collar(STEEL, spindle(4.79), (0, 1, 0), .968, .91, .123, 32)
        m.collar(BRASS, spindle(5.08), (0, 1, 0), .764, .338, .226, 32)
        m.rod(FELT, spindle(4.95), spindle(5.23), .369, 24)
        m.collar(BLACK, spindle(5.26), (0, 1, 0), .48, .24, .16, 6)
    m.box(BLACK, (side*8.46, 0, 21.08), (1.33, 3.92, 1.53), .57, .41, 6)
    m.box(BRASS, (side*8.46, 0, 21.43), (1.38, 3.97, .19), .6, .064, 6)
    # Ponticello di collegamento esterno con due passacavi, dal cursore alla calotta.
    m.tube(BLACK, [(side*x, y, z, .114) for x, y, z in (
        (8.45, 1.86, 22.44), (8.48, 2.37, 22.4), (8.51, 2.79, 22.25),
        (8.55, 3.05, 21.96), (8.62, 3.18, 21.58), (8.78, 3.19, 21.12),
        (9.07, 3.07, 20.62), (9.24, 2.79, 20.18), (9.29, 2.39, 19.68),
        (9.29, 1.96, 19.12))], 10)
    m.rod(STEEL, (side*8.46, 2.06, 22.41), (side*8.46, 2.46, 22.41), .205, 14)
    m.rod(BLACK, (side*9.29, 1.86, 18.99), (side*9.29, 2.28, 19.54), .21, 14)


def headband(m):
    # Fascia imbottita con bordi stondati sospesa sotto due archetti d'acciaio.
    profile = ((-1.94,-.44), (-1.84,-.64), (-1.53,-.75), (-1.36,-.73),
               (-1.07,-.79), (-.68,-.818), (-.38,-.79), (0,-.741),
               (.38,-.79), (.68,-.818), (1.07,-.79), (1.36,-.73), (1.53,-.75),
               (1.84,-.64), (1.94,-.44), (1.94,.04), (1.76,.18), (-1.76,.18), (-1.94,.04))
    def curve(t, y, thickness):
        return ((8.46+thickness)*sin(t), y, 21.69+(8.83+thickness)*cos(t))

    # Imbottitura a due coste. Le grinze si attenuano verso il dorso teso.
    band = []
    for i in range(-48, 49):
        a = i*pi/96
        row = []
        for y, h in profile:
            pressure = max(0, -h-.48)*.24
            fold = (.5+.5*cos(41*a+.26*sin(9*a)+y*.82))**2
            row.append(curve(a, y, h+pressure*(fold-.32)))
        band.append(row)
    wrap = leather_cover(m, band, False)
    # La guaina centrale tiene in squadra i due archetti sopra la fascia.
    cover = ((-1.78,-.13), (-1.61,-.39), (1.61,-.39), (1.78,-.13),
             (1.78,.09), (1.61,.26), (-1.61,.26), (-1.78,.09))
    for center, width, slot in ((0, .454, BLACK), (-.46, .025, BRASS), (.46, .025, BRASS)):
        sections = []
        steps = 18 if slot == BLACK else 2
        for i in range(steps+1):
            a = center+width*(2*i/steps-1)
            # La ghiera copre la fine della guaina senza facce coincidenti.
            k = 1. if slot == BLACK else 1.09
            sections.append([((8.46+k*h)*sin(a), k*y, 21.36+(11.36+k*h)*cos(a)) for y, h in cover])
        m.loft(slot, sections)
    for sign in (-1,1):
        m.tube(BLACK, [(*curve(i*pi/64, sign*1.93, -.28), .083)
                       for i in range(-32,33)], 8)
        # Impunture regolari su entrambi i lati della fascia.
        for i in range(-28, 28):
            m.tube(WOOD, [(*curve((i+dt)*pi/56, sign*1.68, h), .04)
                          for dt,h in ((0,.12), (.17,.21), (.58,.21), (.74,.12))], 6)
        m.tube(STEEL, [(8.46*sin(i*pi/64), sign*1.34, 21.36+11.36*cos(i*pi/64), .23)
                       for i in range(-32,33)], 14)
        for side in (-1,1):
            m.rod(BLACK, (side*8.46, sign*1.34, 21.45), (side*8.41, sign*1.34, 23.32), .38, 20)
            m.rod(BRASS, (side*8.41, sign*1.34, 23.18), (side*8.41, sign*1.34, 23.44), .41, 20)
            if sign > 0:
                m.box(BLACK, (side*8.46, 0, 22.39), (1.13, 4.36, 1.11), .46, .22, 5)
            m.rod(BRASS, (side*8.97, sign*1.34, 22.39),
                  (side*9.15, sign*1.34, 22.39), .19, 16)
    return wrap


def aux_input(m):
    # Jack da 3,5 mm. Presa obliqua sul padiglione destro, libera anche
    # quando la cuffia è stesa sul rack. La spina segue il cavo in gioco.
    axis = (0, -.6, -.8)

    def at(depth):
        return 7.36, -2.62-.6*depth, 10.36-.8*depth

    m.tube(BLACK, [(*at(t), r) for t, r in (
        (-.72, .49), (-.48, .668), (-.29, .652), (-.24, .59))], 32)
    m.collar(STEEL, at(-.227), axis, .589, .221, .183, 6)
    m.collar(BLACK, at(-.116), axis, .456, .224, .143, 32)
    m.collar(BRASS, at(-.051), axis, .373, .183, .102, 32)
    m.rod(FELT, at(-.265), at(-.175), .219, 28)


def controls(m):
    # Sul lato sinistro i tre pulsanti volume e ascolto. Il selettore di
    # accensione e la spia di collegamento occupano l'altro padiglione.
    for i in range(-1, 2):
        x, y = -7.46, -4.46+.128*abs(i)
        z = CENTER+1.29*i
        rot = (90-14*i, 0, 0)
        m.box(FELT, (x, y, z), (.92, 1.16, .64), .31, .12, 4, rot)
        m.box(BRASS, (x, y-.29, z), (.74, .94, .29), .29, .1, 4, rot)
        if i:
            m.box(BLACK, (x, y-.44, z), (.47, .12, .051), rotation=rot)
            if i > 0:
                m.box(BLACK, (x, y-.44, z), (.12, .47, .051), rotation=rot)
        else:
            m.rod(BLACK, (x, y-.418, z), (x, y-.47, z), .18, 16)
    m.box(FELT, (7.36, -4.34, CENTER), (.97, 2.45, .59), .39, .21, 5, (90, 0, 0))
    m.box(BRASS, (7.36, -4.67, CENTER+.39), (.71, 1.38, .44), .28, .12, 5, (90, 0, 0))
    for j in range(3):
        m.box(BLACK, (7.36, -4.885, CENTER+.15+j*.24),
              (.45, .1, .07), rotation=(90, 0, 0))
    m.rod("MI_Opale", (7.36, -4.58, CENTER-.77), (7.36, -4.69, CENTER-.77), .16, 16)
    # Presa di ricarica sul lato opposto ai comandi di sinistra.
    face = (90, 0, 0)
    m.box(STEEL, (-7.05, 4.473, CENTER), (.78, 1.48, .214), .374, .088, 6, face)
    m.box(FELT, (-7.05, 4.577, CENTER), (.55, 1.24, .099), .27, steps=6, rotation=face)
    m.box(BRASS, (-7.05, 4.627, CENTER), (.101, .89, .04), .048, steps=3, rotation=face)
    aux_input(m)
    # La fascia centrale resta leggibile anche appoggiando le cuffie. Due
    # cuciture sfalsate chiudono il risvolto in pelle dell'archetto.
    for edge in (-1, 1):
        for i in range(-13,13):
            path = []
            for part in (.08,.68):
                t = (i+part)*.052
                path.append((8.23*sin(t),-1.927,21.69+8.6*cos(t)+edge*.126,.052))
            m.tube(BRASS,path,6)
    # Linguette terminali di regolazione e tacche di estensione.
    for side in (-1,1):
        for i in range(4):
            t = side*(1.343-.048*i)
            x, z = 8.46*sin(t), 21.36+11.36*cos(t)
            m.rod(BRASS, (x-.186,-1.558,z), (x+.186,-1.558,z), .063, 7)
    for side in (-1, 1):
        x = side*8.46
        # Piccole targhette degli snodi con le iniziali di sinistra e destra.
        m.box(BRASS, (x, -2.189, 22.39), (.88, .92, .125), .16, .05, 4, (90, 0, 0))
        strokes = ((2, 2), (-2, 2), (-2, 0), (2, 0), (2, -2), (-2, -2)) if side < 0 else (
            (-2, -2), (-2, 2), (0, 2), (2, 1), (2, -1), (0, -2), (-2, -2))
        m.tube(BLACK, [(x+i*.108, -2.251, 22.39+j*.13, .057) for i, j in strokes], 8)


def lay_flat(m):
    # Tre punti di contatto, ai due perni e sull'archetto. Il pivot è sul
    # piano d'appoggio e tiene conto dell'ingombro dei comandi wireless.
    angle = radians(11.707)
    c, s = cos(angle), sin(angle)
    for v in m.vertices:
        v.y, v.z = c*v.z-s*v.y, -c*v.y-s*v.z
    # Riferimento fisso del 014. I ritocchi alla pelle non spostano il jack
    # rispetto ai punti di presa e alle collisioni del corpo in Unreal.
    center, floor = 20.96977786, min(v.z for v in m.vertices)
    if abs(floor+8.40035276) > .003:
        raise ValueError("Il perno delle cuffie non poggia sul rack")
    for v in m.vertices:
        v.y -= center
        v.z -= floor
    # Il centro rimane vuoto anche per le collisioni semplici di Unreal.
    for side in (-1, 1):
        m.collision((side*7.45, -5.82, 5.32), (6.64, 10.77, 10.64))
    m.collision((0, 8.82, 2.19), (14.2, 5.41, 4.38))


def build(name):
    m = Model()
    for side in (-1, 1):
        cup(m, side)
    controls(m)
    # Il nuovo slot della pelle viene dopo i sei della cuffia precedente.
    covers = [cushion(m, side) for side in (-1, 1)]
    covers.append(headband(m))
    lay_flat(m)
    model = m.finish(name, 71000)
    uv = model.data.uv_layers[0].data
    for index, u, v in covers:
        for a, b in zip(v, v[1:]):
            for left, right in zip(u, u[1:]):
                face = model.data.polygons[index]
                for loop, point in zip(face.loop_indices, ((left, a), (right, a), (right, b), (left, b))):
                    uv[loop].uv = point
                index += 1
    return model


if __name__ == "__main__":
    export_static(__file__, build)
