"""Uscita a due battenti da incassare nella muratura. Origine sul filo interno finito."""
from math import cos, sin, pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

alloy, steel, wood = "MI_Alluminio", "MI_Ottone", "MI_Legno"
black, seal, glass, light = "MI_Tela", "MI_Metallo", "MI_Smalto", "MI_Opale"
front = (90, 0, 0)


def panel(m, mat, x, y, z, w, h, d, r, steps=4):
    m.box(mat, (x, y, z), (w, h, d), r, min(d*.32, r*.56), steps, front)


def screw(m, x, y, z, r=.37):
    # Recesso esagonale con fondo annerito. La testa è bombata e non lascia
    # sporgenze sul piano della guarnizione quando è affogata nella lamiera.
    head = []
    for h, radius in [(.069, 1), (-.043, .931), (-.075, .738),
                      (-.075, .439), (-.042, .371), (.019, .371)]:
        row = []
        for j in range(12):
            a = j*pi/6
            w = r*radius*(cos(pi/6) if j % 2 and radius < .5 else 1)
            row.append((x+w*cos(a), y+h, z+w*sin(a)))
        head.append(row)
    start = len(m.faces)
    m.loft(alloy, head)
    for i in range(2*12, 5*12):
        m.surface[start+i] = (black if i >= 48 else alloy, False)
    cap = m.faces.pop()
    m.surface.pop()
    p = len(m.vertices)
    m.vertices.append((m.vertices[cap[0]]+m.vertices[cap[6]])*.5)
    for i, index in enumerate(cap):
        m.face((index, cap[(i+1) % 12], p), black)


def ring(x, y, z, w, h, r):
    # Tutti i contorni usano gli stessi quadranti, anche nel raccordo
    # fra il perimetro del battente e il taglio passante del visore.
    points = []
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(10):
            a = (i+j/9)*pi/2
            points.append((x+sx*(w/2-r)+r*cos(a), y, z+sz*(h/2-r)+r*sin(a)))
    return points


def leaf(m, s):
    x = s*50
    # Battente da 88 mm dentro la battuta. Il vano del vetro ha un
    # imbotte reale, il bordo interno rientra rispetto all'impiallacciatura.
    outer = [(10, 98.6, 237.8, .42), (9.78, 99.1, 238.3, .67),
             (1.55, 99.1, 238.3, .67), (1.29, 98.92, 238.12, .58),
             (1.2, 98.42, 237.62, .33)]
    body = [ring(x, y, 120.5, w, h, r) for y, w, h, r in outer]
    body.extend(ring(x, y, 166, 27, 79, 6) for y in (1.2, 10))
    m.loft(wood, body, False, closed=True)

    def bezel(slot, profile):
        m.loft(slot, [ring(x, y, 166, 27+2*d, 79+2*d, 6+d) for y, d in profile],
               False, closed=True)

    bezel(black, [(1.26, 3.6), (.68, 3.6), (.49, 3.34), (.49, -.62), (1.26, -.62)])
    bezel(steel, [(.61, 3.08), (.21, 3.08), (-.12, 2.85), (-.51, 2.1),
                  (-.51, .28), (-.4, .11), (.6, -.81), (3.4, -.81), (3.4, -.08), (.61, -.08)])
    bezel(alloy, [(-.45, .91), (-.59, .82), (-.59, .53), (-.45, .47)])
    bezel(seal, [(1.1, -.77), (1.1, -1.02), (1.34, -1.28), (3.74, -1.28), (3.74, -.77)])
    # Distanziatore a due risalti tra la lastra anteriore traslucida
    # (componente separato in Unreal) e la lastra interna fumé.
    bezel(steel, [(3.67, -.24), (3.67, -1.32), (3.89, -1.49),
                  (7.86, -1.49), (8.22, -1.31), (8.22, -.24)])
    for depth in (4.72, 7.01):
        bezel(black, [(depth, -1.43), (depth, -1.63),
                      (depth+.21, -1.63), (depth+.21, -1.43)])
    bezel(seal, [(7.88, -1.01), (7.88, -1.96), (8.29, -2.29),
                 (8.95, -2.29), (8.95, -1.01)])
    panel(m, glass, x, 9.31, 166, 24.9, 76.9, .88, 4.97, 10)
    for dx in (-14.94, 14.94):
        for z in (133, 166, 199):
            screw(m, x+dx, -.51, z, .33)
    # Paracolpi in lamiera con guaina elastica e bordo ripiegato.
    panel(m, seal, x, 1.1, 14.37, 97.1, 24.7, .35, 1.26)
    panel(m, steel, x, .84, 14.37, 96.48, 24.1, .34, 1.03)
    for dx in (-46.6, 0, 46.6):
        for z in (3.97, 24.7):
            screw(m, x+dx, .67, z, .34)
    # Due pieghe irrigidiscono il paracolpi, con una battuta addolcita sul lato
    # esposto. La nervatura sfuma gradualmente prima delle teste di fissaggio.
    for h in (6.88, 21.84):
        bead = [(.74, -.47), (.56, -.38), (.452, -.24), (.423, 0),
                (.452, .24), (.56, .38), (.74, .47)]
        m.loft(steel, [[(x+u, y, h+s*v) for y, v in reversed(bead)]
                       for u, s in [(-45.87, .21), (-45.52, .78), (-45, 1),
                                    (45, 1), (45.52, .78), (45.87, .21)]])
    # Lama parafreddo a filo della soglia.
    panel(m, black, x, 4.2, 1.04, 98.7, .76, 4.5, .15)


def jamb(m):
    # Profilati a U con ritorno interno nel vano 212 × 247.
    # Faccia anteriore della parete a Y 0, fondo a Y 20.
    def surround(slot, profile):
        def section(half, y):
            return [(-half, y, 0), (-half, y, 141+half),
                    (half, y, 141+half), (half, y, 0)]
        if sum(a*d-b*c for (a, b), (c, d) in zip(profile, profile[1:]+profile[:1])) > 0:
            profile = list(reversed(profile))
        paths = [section(*p) for p in profile]
        m.loft(slot, list(zip(*paths)), False)

    surround(seal, [(100, .45), (100, 19.8), (105.98, 19.8), (105.98, .45)])
    surround(black, [(105.9, 0), (105.9, -.66), (112.5, -.66), (112.5, 0)])
    surround(steel, [(100, .45), (100, -.16), (100.39, -.54), (105.15, -.54),
                     (105.6, -1.42), (106.6, -1.83), (110.9, -1.83),
                     (111.6, -1.28), (111.6, -.66), (105.9, -.66), (105.9, .45)])
    surround(alloy, [(107, -1.7), (107, -1.98), (107.83, -1.98), (107.83, -1.7)])
    surround(black, [(97, 10), (97, 13.8), (100.2, 13.8), (100.2, 10)])
    panel(m, black, 0, 7.6, 120.6, 1, 239.4, 4.8, .29)
    panel(m, steel, 0, .94, 120.5, 2.65, 238.4, .64, .29)
    panel(m, seal, 0, .58, 120.5, .51, 238.4, .28, .14)
    # La battuta sul pavimento è smussata, con due strisce antiscivolo.
    m.box(steel, (0, 3.55, .34), (200, 17.4, .68), 1.1, .31, 5)
    for y in (-3.4, -2.35, -1.3):
        m.box(seal, (0, y, .705), (197.8, .56, .12), .24, .05)


def hinge(m, s, z):
    p = s*99.78
    for side in (-1, 1):
        inside = side == -s
        x, y = p+side*2.85, .79 if inside else -.88
        panel(m, steel, x, y, z, 4.85, 15.8, .86, .59, 3)
        if inside:
            panel(m, steel, p+side*1.14, -.39, z, 1.47, 7.21, 2.32, .35, 3)
        for h in (-5.85, 0, 5.85):
            screw(m, x+side*.37, y-.43, z+h)
    # Tre nodi con rondelle scure fra i manicotti.
    m.rod(black, (p, -1.52, z-7.94), (p, -1.52, z+7.94), 1.1, 16)
    for dz in (-3.63, 3.63):
        m.collar(steel, (p, -1.52, z+dz), (0, 0, 1), 1.214, 1.08, .235, 16)
    for a, b in ((-8.2, -3.76), (-3.5, 3.5), (3.76, 8.2)):
        m.tube(alloy, [(p, -1.52, z+a, 1.04), (p, -1.52, z+a+.21, 1.23),
                       (p, -1.52, z+b-.21, 1.23), (p, -1.52, z+b, 1.04)], 16)


def crossbar(m, s):
    x = s*50
    # Maniglione a spinta. La barra si innesta nei carter laterali su due
    # giunti con asse trasversale. Il frontale ha un labbro di presa inferiore.
    for dx in (-39.5, 39.5):
        cx = x+dx
        panel(m, black, cx, .81, 103, 11.6, 18.6, .96, 2.45)
        panel(m, steel, cx, -.19, 103, 10.77, 17.68, 1.56, 2.1)
        for h in (-6.89, 6.89):
            screw(m, cx, -.97, 103+h, .47)
        m.loft(seal, [ring(cx, y, 103+z, w, h, r) for y, z, w, h, r in (
            (-.85, 0, 9.91, 12.59, 2.21), (-3.81, 0, 9.91, 12.59, 2.21),
            (-4.47, .12, 9.79, 12.1, 2.2), (-9.8, .91, 8.74, 9.99, 2.13),
            (-10.9, .92, 8.51, 9.66, 2.05), (-11.6, .92, 7.79, 8.86, 1.86),
            (-11.87, .92, 6.81, 7.97, 1.56))])
        m.rod(steel, (cx-4.9, -5.84, 104), (cx+4.9, -5.84, 104), 1.95, 16)
        for sign in (-1, 1):
            m.collar(alloy, (cx+4.85*sign, -5.84, 104), (1, 0, 0), 1.7, 1.34, .28, 16)
        panel(m, steel, cx, -11.85, 104, 5.86, 6.83, .67, 1.42)
        screw(m, cx, -12.185, 104, .68)
    m.box(black, (x, -8.97, 104), (6.54, 4.67, 74), 1.68, .47, 5, (0, 90, 0))
    m.box(alloy, (x, -10.58, 104), (7.42, 4.36, 71.8), 1.61, .65, 6, (0, 90, 0))
    panel(m, seal, x, -12.68, 104.16, 68.17, 4.53, .81, 1.39, 6)
    # Rivestimento antiscivolo a nervature oblique stampate, entro la sporgenza
    # del maniglione. Un profilo sottile raccoglie il bordo superiore e inferiore.
    for dz in (-1.71, 1.71):
        panel(m, black, x, -13.057, 104.16+dz, 64.32, .187, .13, .085, 2)
    for i in range(-18, 19):
        grip = [(-.177, -13.041), (.177, -13.041), (.157, -13.111),
                (.093, -13.143), (-.093, -13.143), (-.157, -13.111)]
        m.loft(black, [[(x+i*1.72+u*w+v*.32, y, 104.16+v) for u, y in reversed(grip)]
                       for v, w in [(-1.32, .45), (-1.19, 1), (1.19, 1), (1.32, .45)]])


def closer(m, s):
    # Chiudiporta a slitta su binario, ancorato alla traversa.
    x = s*62
    panel(m, black, x, .71, 229.75, 38.22, 8.64, 1.04, 1.45)
    panel(m, steel, x, -2.63, 229.75, 37.42, 7.98, 6.56, 1.41)
    panel(m, alloy, x, -5.77, 229.75, 33.67, 7.31, .87, .93)
    panel(m, seal, x-12*s, -2.01, 244.21, 64, 4.45, 4.83, .78)
    panel(m, steel, x-12*s, -4.46, 244.21, 61.16, 3.62, .83, .63)
    panel(m, black, x-12*s, -4.94, 243.89, 57, .81, .22, .29)
    for dx in (-40, 16):
        screw(m, x+s*dx, -4.87, 245.22, .29)
    for px, y, a, b in ((x+11*s, -3.1, 233.5, 239.1), (x-28*s, -3.3, 236.67, 242.19)):
        m.rod(seal, (px, y, a), (px, y, b), 1.59, 16)
        m.collar(alloy, (px, y, 237.8), (0, 0, 1), 2.06, 1.51, 1.47, 18)
    m.box(steel, (x-8.5*s, -3.2, 237.8), (38.66, 2.83, 1.03), .92, .33, 4)
    # Perno di regolazione e pattino solidale con la slitta superiore.
    panel(m, steel, x-28*s, -4.92, 243.89, 6.84, 1.42, .65, .53, 3)
    panel(m, seal, x-9*s, -4.59, 237.8, 8.18, 1.19, .43, .32, 3)
    for end in (-1, 1):
        cx = x+end*13.9
        m.collar(steel, (cx, -6.204, 229.75), (0, -1, 0), 1.28, .873, .216, 18)
        screw(m, cx, -6.22, 229.75, .779)
    for j in range(5):
        panel(m, steel, x-4.1+j*2.05, -6.199, 229.75, .32, 3.11, .13, .144, 2)


def exit_sign(m):
    # Cassonetto su piastra. La faccia opalina a -8.3 riceve la scritta di gioco.
    panel(m, black, 0, -1.03, 276, 93, 21, 2.06, 1.18)
    panel(m, steel, 0, -4.49, 276, 99.3, 25.8, 5.18, 2.43)
    panel(m, seal, 0, -7.03, 276, 98.42, 24.91, .86, 2.02)
    panel(m, light, 0, -7.68, 276, 95.48, 21.74, 1.24, 1.12)
    for side in (-1, 1):
        for h in (266, 286):
            screw(m, side*48.45, -7.46, h, .34)


def build(name):
    m = Model()
    jamb(m)
    exit_sign(m)
    for side in (-1, 1):
        leaf(m, side)
        for z in (38, 124, 201, 225):
            hinge(m, side, z)
        crossbar(m, side)
        closer(m, side)
    m.collision((0, 5, 120), (200, 15, 240))
    return m.finish(name, 57400)


if __name__ == "__main__":
    export_static(__file__, build)
