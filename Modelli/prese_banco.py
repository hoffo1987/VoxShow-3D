"""Retro della console. Tutte le quote in cm, operatore dal lato -Y."""

from math import cos, sin, tau

from regia import (STEEL, DARK, RUBBER, GOLD, PAPER, TEAL, COPPER,
                   CORD_BLACK, CORD_TEAL, CORD_OCHRE)
from retro_rack import plate, screw, ring, dsub, mains, xlr, bend, run, boot


FACE = 36.145
LOOM_Y = 43.85
BOTTOM = 60.7
PITCH = .48


def connector_strip(m, x, width, slot):
    plate(m, slot, x, FACE-.265, 77, width, 19.6, .53, .235, .084, 3)
    for sign in (-1, 1):
        for h in (68.09, 86.06):
            screw(m, x+sign*(width*.5-.735), FACE+.006, h, .278)
    # Feritoie stampate con il labbro piegato verso l'esterno.
    for dx in (-6.9, -2.995, 2.995, 6.9):
        u = x+dx
        for h in (68.12, 69.01):
            plate(m, RUBBER, u, FACE+.017, h, 3.37, .415, .056, .197, steps=3)
            m.box(DARK, (u, FACE+.094, h+.141), (3.207, .337, .136),
                  .132, .044, 2, (-23, 0, 0))


def mic_input(m, x):
    # XLR femmina con scatto di ritenuta sopra l'inserto isolante.
    z = 82.41
    plate(m, DARK, x, 36.237, z, 2.64, 3.116, .215, .275, .051)
    for sign in (-1, 1):
        screw(m, x+sign*.958, 36.35, z+sign*1.194, .197)
    ring(m, STEEL, x, 36.485, z, 1.145, .98, .325, 24)
    ring(m, DARK, x, 36.652, z, 1.093, .944, .088, 24)
    m.rod(RUBBER, (x, 36.27, z), (x, 36.417, z), .99, 24)
    ring(m, DARK, x, 36.521, z, .792, .692, .22, 24)
    for dx, dz in ((-.35, .197), (.35, .197), (0, -.335)):
        # Il contatto in ottone rimane arretrato rispetto al bordo di invito.
        ring(m, RUBBER, x+dx, 36.542, z+dz, .283, .149, .281)
        ring(m, GOLD, x+dx, 36.522, z+dz, .159, .117, .176, 12)
    plate(m, STEEL, x, 36.552, z+1.23, .849, .412, .574, .093, .052)
    for dz in (1.134, 1.244, 1.354):
        plate(m, DARK, x, 36.836, z+dz, .591, .04, .027, .018, steps=1)


def jack(m, x, z, tint, occupied=False):
    # Presa TRS da 6,35 mm. Rondella isolante, dado esagonale e flangia.
    ring(m, RUBBER, x, 36.196, z, .862, .422, .129, 20)
    ring(m, tint, x, 36.269, z, .838, .427, .076, 20)
    ring(m, STEEL, x, 36.439, z, .764, .458, .281, 6)
    ring(m, DARK, x, 36.489, z, .484, .314, .436, 20)
    ring(m, STEEL, x, 36.622, z, .503, .473, .041, 20)
    ring(m, STEEL, x, 36.708, z, .459, .316, .076, 20)
    if not occupied:
        m.rod(RUBBER, (x, 36.11, z), (x, 36.303, z), .335, 16)
        ring(m, GOLD, x, 36.422, z, .32, .292, .142)
        return
    # Spina a gomito con corpo in due metà e passacavo flessibile stampato.
    m.rod(STEEL, (x, 36.357, z), (x, 36.915, z), .309, 16)
    m.tube(STEEL, [(x, y, z, r) for y, r in (
        (36.737, .469), (36.803, .547), (36.978, .547), (37.06, .661),
        (37.237, .661), (37.32, .681), (38.517, .681), (38.64, .622),
        (39.947, .622))], 18)
    ring(m, tint, x, 37.533, z, .698, .64, .341, 18)
    for i in range(4):
        ring(m, DARK, x, 37.993+.13*i, z, .696, .643, .048, 18)
    plate(m, DARK, x, 40.457, z-.128, 1.64, 1.992, 1.64, .695, .14, 4)
    plate(m, tint, x, 41.255, z-.128, 1.58, 1.929, .215, .666, .043, 4)
    plate(m, DARK, x, 41.429, z-.128, 1.57, 1.912, .237, .648, .082, 4)
    for dz in (-.58, .375):
        screw(m, x, 41.548, z+dz, .174)
    m.tube(RUBBER, [(x, 40.6, h, r) for h, r in (
        (71.618, .514), (70.961, .514), (70.771, .427),
        (69.989, .316), (69.911, .264))], 16)
    for i in range(4):
        m.collar(tint if not i else RUBBER, (x, 40.6, 70.971-i*.253),
                 (0, 0, 1), .546-i*.048, .322, .129, 16)


def support(m, x, count, mounted):
    # Sezione oblunga della fascetta, sul numero effettivo di rami.
    top = BOTTOM+(count-1)*PITCH
    def profile(u, radius):
        return [(u, LOOM_Y+radius*cos(a), h+radius*sin(a))
                for h, shift in ((top, 0), (BOTTOM, .5))
                for a in ((shift+j/16)*tau for j in range(9))]
    m.loft(RUBBER, [profile(x-.29, .306), profile(x+.29, .306),
                    profile(x+.29, .193), profile(x-.29, .193)], closed=True)
    mid = (top+BOTTOM)*.5
    plate(m, DARK, x, LOOM_Y+.318, mid, .858, .744, .319, .121, .059)
    for i in (-1, 0, 1):
        plate(m, STEEL, x+i*.17, LOOM_Y+.479, mid, .062, .481, .038, .024)
    if not mounted:
        return
    # Squadre con ritorno imbullonato. La staffa resta dietro la fascetta.
    plate(m, DARK, x, 36.368, 68.621, 1.557, 2.629, .476, .26, .092)
    for dx in (-.439, .439):
        screw(m, x+dx, 36.618, 69.403, .178)
    m.box(DARK, (x, 40.034, 67.796), (1.057, 6.933, .444), .175, .073)
    plate(m, DARK, x, 43.324, (68+mid)*.5, 1.057, 68-mid, .475, .201, .07)
    screw(m, x, 43.573, 66.984, .213)


def breakout(m):
    # La prima coppia occupa il fondo della treccia. Ogni ramo si inserisce
    # dall'alto in una sede diversa senza dover attraversare i precedenti.
    y = LOOM_Y
    for i in range(8):
        x, h = -8.2+i*5.25, BOTTOM+i*PITCH
        path = [(x, 40.6, 70.027)]
        bend(path, (x, 40.6, 68.462), (x, y, h+3.46), (x, y, h+1.9))
        bend(path, (x, y, h+.851), (x+.851, y, h), (x+1.9, y, h), 10)
        path.append((30.965, y, h))
        slot = (CORD_OCHRE, CORD_BLACK, CORD_BLACK, CORD_TEAL)[i % 4]
        run(m, slot, path, .193)
    for i, x in enumerate((0, 11, 21, 30.609)):
        support(m, x, 2*i+2, i in (0, 2))

    # Manicotto sagomato che raccoglie gli otto capi in un multicoppia.
    z = BOTTOM+3.5*PITCH
    def profile(x, r, span):
        return [(x, y+r*cos(a), z+sign*span+r*sin(a))
                for sign, shift in ((1, 0), (-1, .5))
                for a in ((shift+j/20)*tau for j in range(11))]
    m.loft(RUBBER, [profile(*section) for section in (
        (30.912, .361, 1.704), (31.011, .438, 1.729), (31.393, .461, 1.729),
        (32.894, .629, .123), (33.463, .626, .015), (33.546, .59, .014))])
    for i in range(3):
        m.collar(COPPER if not i else RUBBER, (33.313+.412*i, y, z),
                 (1, 0, 0), .681-i*.062, .45, .214, 18)
    path = [(36.8, 40.273, 72.32)]
    bend(path, (36.8, 42.275, 72.32), (36.8, y, 70.723), (36.8, y, 68.74))
    path.append((36.8, y, z+2.55))
    bend(path, (36.8, y, z+1.142), (35.392, y, z), (34.25, y, z))
    path.append((33.352, y, z))
    run(m, CORD_BLACK, path, .455)


def power_cord(m):
    # C13 con due spigoli tagliati. Il risalto maggiore si ferma sul bordo
    # esterno della vaschetta IEC, senza nascondere il cassetto dei fusibili.
    x, z = 45.88, 82.452
    def profile(y, a, b):
        return [(x+dx, y, z+dz) for dx, dz in (
            (-a, b-.493), (-a+.493, b), (a-.493, b), (a, b-.493),
            (a, -b+.1), (a-.1, -b), (-a+.1, -b), (-a, -b+.1))]
    m.loft(RUBBER, [profile(37.054, 1.318, 1.016),
                    profile(38.077, 1.318, 1.016)], False)
    plate(m, DARK, x, 38.101, z, 3.437, 2.621, .424, .435, .104, 4)
    plate(m, RUBBER, x, 39.306, z, 3.196, 2.33, 2.294, .406, .252, 4)
    for side in (-1, 1):
        for i in range(6):
            m.box(DARK, (x+side*1.584, 38.733+i*.233, z),
                  (1.491, .121, .137), .057, .039, 3, (0, 90, 0))
    for i in range(4):
        m.box(DARK, (x, 38.811+i*.232, z+1.15),
              (1.945, .134, .127), .06, .038)
    boot(m, x, z, 40.36, .418, DARK)
    # L'ultimo tratto torna nel passacavo incassato nel sottopiano, tra
    # il montante e il bordo posteriore. Due curve ampie danno agio al cavo.
    path = [(x, 41.643, z)]
    bend(path, (x, 43.45, z), (x, 44.86, 81.004), (x, 44.86, 79.21))
    bend(path, (x, 44.86, 74.624), (x, 43.908, 68.6), (x, 43.908, 64.762))
    # Il ritorno scarta di lato la flangia da 95 mm della piantana.
    bend(path, (x, 43.908, 59.87), (41.02, 40.108, 57.623), (41.02, 34.18, 57.623))
    x = 41.02
    bend(path, (x, 31.12, 57.623), (x, 29.4, 58.924), (x, 29.4, 61.373))
    run(m, CORD_BLACK, path, .402)
    m.tube(RUBBER, [(x, 29.4, h, r) for h, r in (
        (61.19, .502), (61.251, .604), (61.454, .661), (61.476, 1.114),
        (61.553, 1.216), (61.771, 1.216))], 24)
    m.collar(STEEL, (x, 29.4, 61.599), (0, 0, 1), 1.268, 1.196, .103, 24)


def console_rear(m):
    for i in range(4):
        connector_strip(m, -42.325+21*i, 20.92, DARK)
    connector_strip(m, 42.04, 21.57, TEAL)
    for i in range(16):
        x = -50.2+5.25*i
        mic_input(m, x)
        jack(m, x, 78.62, TEAL)
        jack(m, x, 75.47, DARK)
        tint = (COPPER, PAPER, PAPER, TEAL)[i % 4]
        jack(m, x, 72.32, tint if i >= 8 else COPPER, i >= 8)
    for x in (35, 40.2):
        jack(m, x, 78.62, TEAL)

    # Stessi standard meccanici del rack. Trasporto delle flange da Y=18,94.
    start = len(m.vertices)
    dsub(m, 36.8, 72.32, True, COPPER)
    dsub(m, 46.8, 72.32, False)
    for x in (35, 40.2):
        xlr(m, x, 82.41)
    power = len(m.vertices)
    mains(m)
    for v in m.vertices[start:]:
        v.y += FACE-18.94
    for v in m.vertices[power:]:
        v.x += 52.784
        v.z += 61.85
    breakout(m)
    power_cord(m)
