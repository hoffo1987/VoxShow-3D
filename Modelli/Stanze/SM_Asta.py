"""Piede zavorrato, colonna e controllo cuffia. Il lettore è sul lato −X.

Riferimenti di costruzione, senza riprenderne loghi o grafica commerciale
https://www.k-m.de/en/microphone-stands-without-boom/260-1-microphone-stand-black
https://audient.com/products/audio-interfaces/id4/overview/
https://www.neutrik.com/en/product/np3x
"""

from math import cos, radians, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from microfonia import export_audio, finish_audio


IRON, BRASS, STEEL = "MI_Ghisa", "MI_Tornito", "MI_Cromo"
RUBBER, ENAMEL, COPPER = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame"
WOOD, IVORY = "MI_NoceLeggio", "MI_Tampografia"
GLASS, LIVE = "MI_Schermo", "MI_InOnda"
UP = (0, 0, 1)
RIGHT = (1, 0, 0)


def turn(m, slot, profile, n=72, x=0, y=0):
    """Profilo quotato in altezza e raggio. Il ritorno interno chiude la sezione."""
    circle = [(cos(i*tau/n), sin(i*tau/n)) for i in range(n)]
    m.loft(slot, [[(x+r*c, y+r*s, z) for c, s in circle] for z, r in profile], closed=True)


def screw(m, x, y, z, r):
    # Rondella isolante, flangia fresata e cava esagonale con fondo scuro.
    m.rod(RUBBER, (x, y, z-.12), (x, y, z+.03), r*1.25, 28)
    turn(m, STEEL, ((z+.01, r*.9), (z+.04, r), (z+.081, r*.966),
                    (z+.105, r*.78), (z+.105, r*.5), (z+.01, r*.46)), 24, x, y)
    m.rod(IRON, (x, y, z), (x, y, z+.108), r*.594, 6)


def ballast(m):
    # Fondo incavato sotto il bordo toroidale, appoggio su quattro piedini.
    turn(m, IRON, ((.57, 19.55), (.58, 20.25), (.65, 20.64), (.82, 20.86),
                   (1, 20.98), (1.24, 21), (1.33, 20.89), (1.57, 20.89),
                   (1.64, 21), (1.81, 20.96), (2.12, 20.77), (2.32, 20.49),
                   (2.48, 20.06), (2.56, 19.39), (2.62, 18.5), (2.76, 17.45),
                   (2.82, 16.83), (2.82, 14.19), (2.87, 13.65), (3.17, 9.84),
                   (3.33, 8.19), (3.62, 7.24), (4.11, 6.43), (4.78, 5.84),
                   (5.16, 5.67), (5.33, 5.65), (5.42, 5.54), (5.42, 3.13),
                   (.74, 3.13), (.74, 4.77), (.97, 5.18), (1.01, 18.94),
                   (.94, 19.25)), 144)
    turn(m, BRASS, ((1.29, 20.83), (1.35, 21.01), (1.39, 21.04), (1.52, 21.04),
                    (1.56, 21.01), (1.59, 20.83)), 144)
    for r, z, width in ((18.47, 2.62, .105), (17.95, 2.69, .063), (8.22, 3.33, .115)):
        turn(m, BRASS, ((z-.05, r), (z+.023, r), (z+.037, r-width), (z-.05, r-width)), 144)
    for i in range(4):
        a = tau*(i+.5)/4
        x, y = 15.54*cos(a), 15.54*sin(a)
        # Ciascun piedino ha due labbri concentrici e un incavo sotto la vite.
        turn(m, RUBBER, ((.04, 1.65), (.12, 1.74), (.23, 1.76), (.66, 1.76),
                         (.74, 1.62), (.74, .41), (.37, .41), (.37, .75),
                         (.09, .81), (0, .94), (0, 1.12), (.067, 1.19),
                         (.067, 1.34), (0, 1.4), (0, 1.55)), 40, x, y)
        m.collar(STEEL, (x, y, .87), UP, 1.49, .43, .32, 32)
        m.rod(STEEL, (x, y, .238), (x, y, 1.2), .51, 24)
        m.rod(IRON, (x, y, .225), (x, y, .27), .277, 6)
        screw(m, x, y, 2.82, .67)
        m.box(IRON, (9.17*cos(a), 9.17*sin(a), .852), (10.12, .68, .428),
              .308, .109, 3, (0, 0, 45+90*i))
    m.collar(STEEL, (0, 0, .675), UP, 3.59, 1.7, .18, 56)
    m.collar(IRON, (0, 0, .54), UP, 2.83, 1.84, .26, 6)
    m.rod(BRASS, (0, 0, .42), (0, 0, 6.1), 1.89, 36)
    m.rod(RUBBER, (0, 0, .401), (0, 0, .54), .76, 6)


def mast(m):
    turn(m, BRASS, ((5.35, 5.41), (5.42, 5.58), (5.56, 5.58), (5.69, 5.34),
                    (5.69, 3.04), (5.35, 3.04)))
    turn(m, IRON, ((5.63, 5.09), (5.71, 5.23), (5.95, 5.23), (6.34, 4.92),
                   (6.58, 4.79), (7.94, 4.79), (8.14, 4.63), (8.22, 3.49),
                   (5.63, 3.49)))
    m.collar(BRASS, (0, 0, 7.89), UP, 4.818, 4.61, .184, 72)
    m.collar(RUBBER, (0, 0, 8.19), UP, 4.09, 3.41, .32, 72)
    m.rod(ENAMEL, (0, 0, 5.5), (0, 0, 38.24), 3.54, 80)
    for z, width in ((9.51, .1), (9.93, .052), (35.2, .14)):
        m.collar(BRASS, (0, 0, z), UP, 3.558, 3.49, width, 80)
    # Placchetta ovale a filo della canna con la stessa onda del leggio.
    for slot, x, width, height, thickness in ((BRASS, -3.48, 2.38, 4.74, .25),
                                               (IRON, -3.594, 2.1, 4.46, .094)):
        m.box(slot, (x, 0, 28.1), (height, width, thickness), width*.49, thickness*.27, 8, (0, -90, 0))
    for i, size in enumerate((.39, .87, 1.43, .76, 1.73, 1.07, .42)):
        m.box(BRASS, (-3.643, (i-3)*.249, 28.1), (size, .137, .045), .065, rotation=(0, -90, 0))
    for z in (26.49, 29.71):
        m.rod(STEEL, (-3.63, 0, z), (-3.686, 0, z), .121, 16)
    # Frizione con manicotto elastico scanalato e guarnizione antipolvere.
    turn(m, IRON, ((36.59, 3.51), (36.77, 3.69), (37.21, 4.08), (37.41, 4.11),
                   (42.68, 4.11), (43, 4.04), (43.22, 3.83), (43.44, 3.16),
                   (43.44, 2.65), (37.25, 2.65), (36.59, 3.12)))
    for z, width in ((37.46, .177), (42.65, .34)):
        m.collar(BRASS, (0, 0, z), UP, 4.169, 4.04, width, 80)
    grip = []
    for z, r, depth in ((37.67, 4.094, 0), (37.79, 4.19, .034), (37.91, 4.244, .113),
                        (42.15, 4.244, .113), (42.29, 4.19, .034), (42.4, 4.094, 0)):
        ring = []
        for i in range(160):
            a = tau*i/160
            radius = r-depth*(1, .14, 0, .14)[i%4]
            ring.append((radius*cos(a), radius*sin(a), z))
        grip.append(ring)
    m.loft(RUBBER, grip)
    m.collar(RUBBER, (0, 0, 43.42), UP, 3.165, 2.71, .31, 72)
    m.rod(STEEL, (0, 0, 43.1), (0, 0, 67), 2.77, 80)
    # Scala riportata sulla curva del cromato in passi da mezzo centimetro.
    for i in range(39):
        span = .54 if i%10 == 0 else .35 if i%2 == 0 else .18
        z = 44.36+.5*i
        m.tube(IRON, [(-2.772*cos(a), 2.772*sin(a), z, .022)
                      for a in (span*j/4 for j in range(5))], 6)
    turn(m, IRON, ((64.83, 3.08), (64.88, 3.65), (65.18, 4.18), (65.35, 4.32),
                   (67.8, 4.32), (68.28, 4.54), (68.79, 5.22), (69.12, 6.08),
                   (69.54, 8.97), (69.86, 9.37), (70.11, 9.44), (70.57, 9.44),
                   (70.63, 9.35), (70.63, 2.69), (64.83, 2.69)), 96)
    m.collar(BRASS, (0, 0, 65.77), UP, 4.38, 4.19, .31, 72)
    m.collar(RUBBER, (0, 0, 70.751), UP, 9.28, 2.23, .326, 96)


def platter(m):
    # Labbri interni al filo del piatto, battute del morsetto a 70,90 e 74,98 cm.
    m.tube(WOOD, [(0, 0, z, r) for z, r in (
        (70.9, 22.26), (70.97, 22.54), (71.12, 22.76), (71.39, 22.95),
        (71.65, 23), (71.93, 23), (72.04, 22.87), (72.25, 22.87),
        (72.36, 23), (73.43, 23), (73.56, 22.84), (73.93, 22.84),
        (74.06, 23), (74.32, 23), (74.52, 22.96), (74.72, 22.8),
        (74.88, 22.48), (74.9, 22.21), (74.9, 21.77), (74.98, 21.59))], 160)
    for z, width, r in ((72.14, .171, 22.939), (73.75, .292, 23.047)):
        turn(m, BRASS, ((z-width*.5, 22.8), (z-width*.42, r-.03), (z-width*.34, r),
                        (z+width*.34, r), (z+width*.42, r-.03), (z+width*.5, 22.8)), 160)
    m.collar(BRASS, (0, 0, 74.896), UP, 21.99, 21.8, .048, 160)
    for i in range(6):
        a = tau*i/6
        m.rod(STEEL, (8*cos(a), 8*sin(a), 69.15), (8*cos(a), 8*sin(a), 69.6), .416, 6)
        m.rod(IRON, (8*cos(a), 8*sin(a), 69.13), (8*cos(a), 8*sin(a), 69.19), .209, 6)


def patch_lead(m):
    """Jack coassiale sul retro, soffietto stampato e ansa fino al passacavo."""
    def plug(slot, profile, n=32):
        m.tube(slot, [(x, 2, 76.58, r) for x, r in profile], n, smooth=n>6)

    plug(RUBBER, ((3.03, 1.08), (3.26, 1.08), (3.3, .97)))
    plug(STEEL, ((3.24, .93), (3.31, .998), (3.52, .998), (3.6, .9)), 6)
    plug(IRON, ((3.52, .76), (3.87, .76), (3.94, .694), (5.5, .694),
                (5.67, .643), (5.95, .543)))
    plug(BRASS, ((3.78, .76), (3.83, .802), (4.02, .802), (4.09, .752)))
    for i in range(24):
        a = i*tau/24
        y, z = 2+.691*cos(a), 76.58+.691*sin(a)
        m.rod(RUBBER, (4.23, y, z), (5.28, y, z), .052, 6)
    plug(COPPER, ((5.42, .69), (5.44, .727), (5.61, .727), (5.66, .64)))
    boot = [(5.79, .53)]
    for i in range(5):
        x, r = 5.85+i*.28, .602-i*.043
        boot.extend(((x, r), (x+.13, r), (x+.17, r-.07), (x+.24, r-.07)))
    plug(RUBBER, boot, 20)

    path = []
    def bend(a, b, c, d):
        for i in range(16):
            t = i/16
            u = 1-t
            point = [u**3*w + 3*u*u*t*x + 3*u*t*t*y + t**3*z
                     for w, x, y, z in zip(a, b, c, d)]
            path.append((*point, .32))

    bend((7, 2, 76.58), (9.5, 2, 76.58), (12, 4.5, 75.298), (12, 8, 75.298))
    bend((12, 8, 75.298), (12, 12, 75.298), (11.4, 14, 76.58), (8.5, 14, 76.58))
    bend((8.5, 14, 76.58), (7.5, 14, 76.58), (7, 14, 76.1), (7, 14, 75.15))
    m.tube(RUBBER, path+[(7, 14, 75.1, .32)], 16)
    turn(m, BRASS, ((74.95, 1.16), (75.01, 1.22), (75.09, 1.195),
                    (75.16, 1.01), (75.16, .79), (74.95, .79)), 48, 7, 14)
    turn(m, RUBBER, ((74.97, .87), (75.17, .951), (75.24, .889), (75.27, .678),
                     (75.32, .59), (75.35, .39), (75.33, .319), (74.97, .319)), 48, 7, 14)


def headphone_jack(m):
    # La battuta interna scura arretra di oltre 5 mm rispetto al bordo del jack.
    m.rod(RUBBER, (-11.11, 2.76, 76.72), (-11.293, 2.76, 76.72), 1.18, 40)
    def socket(slot, x, outer, inner, width, n=40):
        m.collar(slot, (x, 2.76, 76.72), RIGHT, outer, inner, width, n)

    socket(BRASS, -11.33, 1.068, .413, .117)
    socket(STEEL, -11.517, .99, .458, .281, 6)
    socket(STEEL, -11.684, .701, .46, .103)
    socket(RUBBER, -11.543, .51, .314, .519)
    socket(BRASS, -11.792, .554, .318, .152)
    socket(STEEL, -11.874, .478, .319, .056)


def knurl(m, x, y):
    """Grani a diamante sulla presa. Le diagonali passano sul fondo delle incisioni."""
    from mathutils import Vector

    sides, rows = 132, 12
    start = len(m.vertices)
    for i in range(rows+1):
        for j in range(sides):
            a = tau*j/sides
            r = 3.121 if (i+j)%2 and i not in (0, rows) else 3.028
            m.vertices.append(Vector((x+r*cos(a), y+r*sin(a), 78.72+1.768*i/rows)))
    for i in range(rows):
        for j in range(sides):
            a = start+sides*i+j
            b = start+sides*i+(j+1)%sides
            c, d = b+sides, a+sides
            if (i+j)%2:
                a, b, c, d = b, c, d, a
            m.face((a, b, c), BRASS)
            m.face((a, c, d), BRASS)
    m.face(reversed(range(start, start+sides)), BRASS)
    end = start+rows*sides
    m.face(range(end, end+sides), BRASS)


def dial(m):
    x, y = -4.37, .82
    # Nervatura dell'incasso, gola scura, ghiera zigrinata e disco smaltato.
    m.rod(RUBBER, (x, y, 78.18), (x, y, 78.39), 3.64, 80)
    turn(m, STEEL, ((78.23, 3.63), (78.29, 3.707), (78.36, 3.684),
                    (78.409, 3.56), (78.409, 3.44), (78.23, 3.41)), 80, x, y)
    m.tube(IRON, [(x, y, z, r) for z, r in ((78.34, 3.12), (78.48, 3.18),
                                            (78.54, 3.09), (78.78, 3.01))], 80)
    m.collar(BRASS, (x, y, 78.653), UP, 3.095, 2.98, .166, 80)
    knurl(m, x, y)
    turn(m, BRASS, ((80.462, 3.005), (80.53, 3.124), (80.67, 3.124),
                    (80.85, 2.994), (80.972, 2.84), (81, 2.74), (81, 2.593),
                    (80.91, 2.51), (80.462, 2.51)), 96, x, y)
    m.tube(ENAMEL, [(x, y, z, r) for z, r in ((80.47, 2.546), (80.97, 2.546),
             (81.045, 2.502), (81.089, 2.385), (81.105, 2.19))], 96)
    for i in range(41):
        a = radians(-140+7*i)
        major = i%4 == 0
        points = [(x+r*cos(a), y+r*sin(a), 78.233) for r in (3.903, 4.525 if major else 4.18)]
        m.rod(COPPER if i > 36 else IVORY, *points, .061 if major else .037, 8)
    a = radians(42)
    m.rod(IVORY, *[(x+r*cos(a), y+r*sin(a), 81.092) for r in (1.1, 2.42)], .094, 10)
    for sign in (-1, 1):
        p = (x-4.635, y+sign*2.39, 78.24)
        m.box(IVORY, p, (.123, .816, .056), .054)
        if sign > 0:
            m.box(IVORY, (p[0], p[1], 78.244), (.816, .123, .056), .054)


def monitor_keys(m):
    # Placca in vetro fumé, due colonne di indicatori e tasti a corsa breve.
    m.box(RUBBER, (1.229, .82, 78.239), (1.51, 8.19, .092), .442, .032, 5)
    for row in range(2):
        for i in range(12):
            slot = LIVE if i == 11 else COPPER if i >= 9 else ENAMEL
            m.box(slot, (.93+.604*row, -2.626+.626*i, 78.291),
                  (.387, .447, .087), .078, .036, 3)
    x, live, listen = -4.37, -8.386, -5.436
    for y, slot in ((live, LIVE), (listen, IVORY)):
        m.box(BRASS, (x, y, 78.277), (6.88, 2.45, .17), .84, .06, 5)
        m.box(RUBBER, (x, y, 78.381), (6.615, 2.185, .24), .71, .08, 5)
        m.box(IRON, (x, y, 78.534), (6.183, 1.847, .375), .492, .121, 5)
        m.box(slot, (x, y, 78.793), (6.016, 1.754, .54), .49, .177, 6)
        for side in (-1, 1):
            for i in range(3):
                m.box(slot, (x+side*(1.85+i*.21), y, 79.059), (.084, .91, .062), .041)
        m.rod(STEEL, (.307, y, 78.186), (.307, y, 78.313), .409, 32)
        m.rod(RUBBER, (.307, y, 78.285), (.307, y, 78.365), .334, 32)
        m.tube(slot, [(.307, y, z, r) for z, r in ((78.355, .25), (78.399, .245),
                      (78.462, .177), (78.485, .099))], 24)
    for i, size in enumerate((.39, .87, 1.43, .76, 1.73, 1.07, .42)):
        m.box(IVORY, (x, live+(i-3)*.196, 79.065), (size, .12, .05), .05)
    m.tube(IRON, [(x+.57*sin(i*tau/32), listen+.57*cos(i*tau/32),
                   79.065, .072) for i in range(17)], 8)
    for side in (-1, 1):
        m.box(IRON, (x-.209, listen+.488*side, 79.07), (.617, .279, .068), .126)
        for y in (-10.23, 6.24):
            screw(m, -4+5.23*side, y, 78.22, .31)


def monitor(m):
    m.box(RUBBER, (-4, -2, 75.17), (14.6, 19.5, .391), 1.84, .12, 6)
    m.box(IRON, (-4, -2, 76.66), (14.34, 19.24, 2.9), 1.74, .44, 8)
    m.box(ENAMEL, (-4, -2, 77.84), (14.255, 19.17, .354), 1.741, .122, 7)
    m.box(BRASS, (-4, -2, 78.08), (13.77, 18.73, .186), 1.614, .057, 7)
    m.box(GLASS, (-4, -2, 78.12), (13.5, 18.43, .2), 1.53, .08, 7)
    # Le guance lasciano liberi la presa cuffie e il jack del cavo.
    for sign in (-1, 1):
        x = -4+sign*7.72
        spans = ((-11.08, 1.25), (4.27, 7.08)) if sign < 0 else ((-11.08, .7), (3.3, 7.08))
        for start, end in spans:
            y = (start+end)*.5
            m.box(WOOD, (x, y, 76.26), (1.42, end-start, 2.58), .65, .49, 6)
            m.box(BRASS, (x, y, 75.44), (1.51, end-start-.24, .32), .69, .14, 5)
            for inset in (1, end-start-1):
                m.rod(BRASS, (x+sign*.672, start+inset, 76.42),
                      (x+sign*.769, start+inset, 76.42), .244, 20)
                m.rod(IRON, (x+sign*.752, start+inset, 76.42),
                      (x+sign*.783, start+inset, 76.42), .132, 6)
    dial(m)
    monitor_keys(m)
    headphone_jack(m)
    patch_lead(m)


def build(name):
    m = Model()
    ballast(m)
    mast(m)
    platter(m)
    monitor(m)
    m.collision((0, 0, 2.1), (36, 36, 4.2))
    m.collision((0, 0, 37), (7, 7, 70))
    m.collision((0, 0, 72.9), (39, 39, 4))
    return finish_audio(m, name, 110000)


if __name__ == "__main__":
    export_audio(__file__, build)
