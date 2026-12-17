"""Bottiglieria, scatole della miscela e sala di preparazione."""

from math import asin, cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, DARK, BLACK, SILVER, GOLD, TEAL, SEA, IVORY,
                 RUST, PAPER, RED, HONEY, WEAVE, FELT)
from loose import mark

EMERALD, COBALT, AMBER = "MI_Foglia", "MI_Indaco", "MI_Sepalo"
RUBY, SKY = "MI_Labbra", "MI_Cielo"
LABEL, PULP, PEEL = "MI_Toppa", "MI_Costa", "MI_FibraSecca"
LEAF, STEM = "MI_Lamina", "MI_Stelo"
BOTTLE_SHELF = 144
BLENDS = ("Alba", "Notte", "Oro", "Serena")


class Stock(Bar):
    """Le carte hanno spessore proprio, solo il diritto riceve la stampa."""

    def __init__(self):
        super().__init__()
        self.artwork = {}

    def label(self, cell, x, y, z, width, radius=0):
        # y è il punto di tangenza anteriore. Curvatura e suddivisioni
        # della carta sono indipendenti dalle facce sottostanti del vetro.
        row, col = divmod(cell, 4)
        if not 0 <= cell <= 15 or radius and width >= radius * 2:
            raise ValueError(f"Etichetta {cell} fuori formato")

        def uv(t, v):
            return ((col + .02 + .96*t) / 4, 1 - (row + .02 + .96*(1-v)) / 4)

        count = 16 if radius else 1
        half = width / 2
        arc = asin(half/radius) if radius else 0
        rings = []
        steps = []
        for i in range(count + 1):
            t = i / count
            a = (2*t - 1)*arc
            u = radius*sin(a) if radius else width*t-half
            d = y + radius*(1-cos(a))
            steps.append(.5+u/width)
            # La carta entra nel supporto per 1,6 millimetri. Il bordo
            # esterno resta leggibile anche nei punti di massima curvatura.
            rings.append([(x+u+r*sin(a), d-r*cos(a), h) for r, h in (
                (-.16, z-half), (-.16, z+half), (.115, z+half), (.115, z-half))])
        start = len(self.faces)
        self.loft(PAPER, rings, False)
        for i, (l, r) in enumerate(zip(steps, steps[1:])):
            face = start + i*4 + 2
            self.surface[face] = (LABEL, radius > 0)
            self.artwork[face] = (uv(l, 1), uv(l, 0), uv(r, 0), uv(r, 1))

    def apply_artwork(self, data):
        uv = data.uv_layers.active
        for index, corners in self.artwork.items():
            polygon = data.polygons[index]
            if polygon.loop_total != 4 or data.materials[polygon.material_index].name != LABEL:
                raise ValueError("Il supporto della stampa non corrisponde al modello")
            for loop, point in zip(polygon.loop_indices, corners):
                uv.data[loop].uv = point

    def assemble(self, name):
        import bpy
        # Il vetro azzurro è specifico della bottiglieria. Si registra
        # la tinta dell'anteprima anche per l'esportazione indipendente.
        if SKY not in bpy.data.materials:
            mat = bpy.data.materials.new(SKY)
            mat.diffuse_color = (.145, .54, .71, 1)
            mat.roughness = .17
            if bpy.app.version < (5, 0, 0):
                mat.use_nodes = True
            shader = next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = mat.roughness
        obj = self.finish(name, 110000)
        self.apply_artwork(obj.data)
        return obj


def glass(m, slot, profile, n=32):
    # La prima sezione è interna al fondello. La scanalatura scende
    # a quota zero lungo un anello, come nei vetri soffiati a stampo.
    # Dove è indicata una costa la faccetta resta piana dopo l'importazione.
    rings = []
    for z, r, *cut in profile:
        section = []
        for i in range(n):
            angle = tau*i/n
            size = r + (cut[0] if cut and i % 2 else 0)
            section.append((size*sin(angle), -size*cos(angle), z))
        rings.append(section)
    start = len(m.faces)
    m.loft(slot, rings)
    for k in range(len(profile)-1):
        if len(profile[k]) == 3 or len(profile[k+1]) == 3:
            for i in range(n):
                m.surface[start + k*n + i] = slot, False


def decanter(m, slot, profile, steps=4):
    # Pianta a rettangolo raccordato. Ogni sezione ha i propri semiassi
    # e il proprio raccordo, fino alla transizione quasi circolare del collo.
    rings = []
    for z, w, d, r in profile:
        sections = []
        for j, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(steps+1):
                a = (j+i/steps)*pi/2
                sections.append((sx*(w-r)+r*cos(a), sy*(d-r)+r*sin(a), z))
        rings.append(sections)
    m.loft(slot, rings)


def reflection(m, path, slot=SILVER):
    # Lame molto sottili seguono solo un fianco della spalla. La larghezza
    # si estingue alle due estremità per non lasciare una riga di contorno.
    m.tube(slot, [(x, y, z, .065 if i in (0, len(path)-1) else .136)
                  for i, (x, y, z) in enumerate(path)], 6)


def glint(m, a, profile, slot=SILVER):
    reflection(m, [((r-.032)*sin(a), -(r-.032)*cos(a), z) for z, r in profile], slot)


def crown(m, h, r, enamel, teeth=18):
    # Lamierino piegato sul risalto della gola e guarnizione in gomma.
    m.post(BLACK, 0, 0, [(h-.28, r-.18), (h+.47, r-.16)], 18)
    glass(m, enamel, [(h, r, .21), (h+.33, r+.04, .16), (h+.77, r+.13),
                       (h+1.01, r+.03), (h+1.17, r-.26)], teeth*2)
    m.post(GOLD, 0, 0, [(h+1.14, r-.48), (h+1.23, r-.58)], 20)


def pump(m, h, metal, s):
    # Dosatore a pistone. All'estremità il tubetto ha il foro di uscita.
    m.post(BLACK, 0, 0, [(h-.4, 1.77), (h, 2.01), (h+.86, 2.01)], 20)
    glass(m, metal, [(h+.37, 2.12, .16), (h+1.81, 2.12, .16),
                     (h+2.17, 1.86), (h+2.31, .87)], 36)
    m.post(SILVER, 0, 0, [(h+2, .76), (h+4.37, .76), (h+4.73, 1.1)], 16)
    m.post(BLACK, 0, 0, [(h+3.74, 1.17), (h+4.81, 1.17)], 16)
    m.box(metal, (.51*s, 0, h+5.23), (5.16, 3.13, 1.4), 1.04, .41, 3)
    m.pipe(metal, .51, [(2.41*s, 0, h+5.14), (3.81*s, 0, h+5.06),
                        (4.72*s, 0, h+4.86), (5.26*s, 0, h+4.21),
                        (5.26*s, 0, h+3.61)], 12)
    m.post(BLACK, 5.26*s, 0, [(h+3.51, .33), (h+3.76, .33)], 10)


def swing_top(m, h, seal):
    # La staffa di arresto scende dietro il collo. Gli occhielli sono
    # attraversati dal filo del tappo in porcellana.
    m.post(seal, 0, 0, [(h, 2.11), (h+.64, 2.11)], 20)
    m.post(IVORY, 0, 0, [(h+.46, 1.97), (h+.81, 1.97), (h+2.04, 1.61),
                          (h+2.47, 1.19)], 20)
    for s in (-1, 1):
        m.collar(SILVER, (s*2.39, .17, h-2.53), (1, 0, 0), .86, .49, .43, 14)
        m.rod(SILVER, (s*1.41, 0, h-2.53), (s*2.42, 0, h-2.53), .26, 8)
        m.pipe(SILVER, .16, [(s*2.42, -.5, h-2.73), (s*2.57, -.46, h-.14),
                           (s*2.11, 0, h+1.36), (s*1.47, 0, h+1.52)], 8)
        m.rod(SILVER, (s*2.41, .61, h-2.81), (s*2.11, 1.81, h-5.77), .21, 8)
    m.rod(SILVER, (-2.23, 1.81, h-5.77), (2.23, 1.81, h-5.77), .26, 8)


def tap(m, z, metal, s):
    # Curva a grande raggio, guarnizioni e ugello. Il foro terminale
    # è più stretto della bussola e resta in ombra.
    m.pipe(metal, .71, [(s*1.71, 0, z), (s*3.46, 0, z),
                        (s*4.74, 0, z-.27), (s*5.41, 0, z-1.11),
                        (s*5.67, 0, z-2.37), (s*5.67, 0, z-3.63)], 12)
    m.rod(BLACK, (s*2.57, 0, z), (s*3.14, 0, z), .91)
    m.rod(SILVER, (s*2.11, 0, z), (s*2.71, 0, z), 1.21, 6)
    m.post(DARK, s*5.67, 0, [(z-4.11, .77), (z-3.81, .94), (z-3.14, .94)], 14)
    m.post(BLACK, s*5.67, 0, [(z-4.22, .47), (z-4.06, .47)], 10)


def seltzer(m, j):
    # Seltz blu cobalto con calza a losanghe dietro il vetro e finestra
    # per la carta sul davanti. La leva è incernierata fra le due orecchie.
    glass(m, COBALT, [(2.14, 1.16), (1.34, 3.74), (0, 4.77), (0, 5.12),
                      (.34, 5.41), (1.1, 5.63), (2, 5.74), (21.16, 5.74),
                      (22.61, 5.49), (24.13, 4.84), (25.41, 3.7),
                      (26.41, 2.64), (27, 2.34), (29, 2.34)], 40)
    for h in (1.23, 5.47, 16.83, 21.41):
        m.rim(SILVER, 0, 0, h, 5.77, .31, 24, 6)
    for k in range(7):
        a = 1.03+k*(tau-2.06)/6
        m.rod(SILVER, (5.82*sin(a), -5.82*cos(a), 1.2),
              (5.82*sin(a), -5.82*cos(a), 21.4), .16, 6)
    # Gli incroci della gabbia lasciano scoperta l'etichetta.
    for s in (-1, 1):
        for k in range(3):
            a = 1.03+k*.67
            for sign in (-1, 1):
                m.pipe(SILVER, .12, [(s*5.87*sin(t), -5.87*cos(t), 5.47+n*2.84)
                       for n in range(5) for t in (a+.33+sign*.16*(n-2),)], 6)
    m.label(j, 0, -5.74, 11.16, 8.67, 5.74)
    glint(m, -.61, [(17.87, 5.74), (21.16, 5.74), (22.61, 5.49),
                    (24.13, 4.84), (25.41, 3.7)], IVORY)
    m.post(BLACK, 0, 0, [(26.8, 2.67), (27.74, 2.67)])
    m.post(SILVER, 0, 0, [(27.27, 3.04), (27.81, 3.19), (28.61, 3.19),
                           (29.16, 2.73), (32.6, 2.73), (33.4, 2.41),
                           (34.26, 1.81), (34.41, .96)], 24)
    m.wrap(GOLD, 0, 0, 28.37, 3.26, 2.87, .46)
    m.wheel(GOLD, 0, -2.13, 31.83, 1.41, 1.04)
    m.wheel(BLACK, 0, -3.1, 31.83, .91, .21, 14)
    m.pin(0, -3.31, 31.83, .67)
    tap(m, 31.41, SILVER, -1)
    for s in (-1, 1):
        m.box(DARK, (1.67, s*1.03, 34.21), (2.31, .71, 3.74), .26, .21)
    m.wheel(GOLD, 1.61, 1.83, 35.1, .61, 3.66, 12)
    m.pipe(SILVER, .61, [(0, 0, 34.16), (.51, 0, 35.31), (1.73, 0, 35.41),
                         (3.84, 0, 34.31), (4.72, 0, 32.84), (5.46, 0, 29.41)], 10)
    m.tube(NUT, [(5.11, 0, 31.44, .81), (5.6, 0, 28.41, .97),
                 (5.47, 0, 27.41, .71)], 12)


def bitters(m, j):
    # Amaro con vetro scuro e base rettangolare a taglio diamante.
    decanter(m, AMBER, [(1.26, 2.46, 1.76, .64), (0, 4.37, 3.04, .74),
                         (0, 5.36, 3.67, 1.16), (.61, 5.81, 4.34, 1.27),
                         (1.1, 5.81, 4.34, 1.27), (1.61, 5.64, 4.21, 1.27),
                         (3.1, 5.87, 4.54, 1.43), (18.31, 5.87, 4.54, 1.43),
                         (19.64, 5.68, 4.31, 1.54), (20.41, 4.77, 3.97, 1.53),
                         (20.96, 3.19, 2.91, 2.21), (21.86, 2.37, 2.37, 2.1),
                         (22.46, 2.14, 2.14, 1.97), (27.14, 2.14, 2.14, 1.97)])
    m.label(j, 0, -4.54, 10.83, 8.51)
    for k in range(5):
        m.front(AMBER, (k-2)*1.78, -4.54, 4.41, 1.11, 1.11, .33, .16, .11, 45)
    reflection(m, [(-4.81, -4.47, 3.37), (-4.81, -4.47, 9.91), (-4.81, -4.47, 13.41)])
    reflection(m, [(4.61, -4.52, 16.73), (4.61, -4.52, 18.31), (4.41, -4.26, 19.64)])
    m.post(GOLD, 0, 0, [(23.63, 2.31), (24.13, 2.41), (26.54, 2.41), (27.36, 2)])
    m.wrap(BLACK, 0, 0, 24.7, 2.46, 2.11, .61)
    m.post(NUT, 0, 0, [(27.21, 1.83), (28.31, 2.31), (29.01, 3.27),
                       (31.46, 3.27), (32.13, 2.49), (32.36, 1.33)], 24)
    m.rim(GOLD, 0, 0, 29.3, 3.23, .19, 20, 6)
    m.front(RED, 0, -2.31, 26.36, 1.43, 4.13, .46)
    m.wheel(RED, 0, -2.3, 25.11, 1.41, .63, 18)
    m.wheel(GOLD, 0, -2.87, 25.11, .81, .21, 12)


def grenadine(m, j):
    glass(m, RUBY, [(1.61, 1.71), (.81, 3.47), (0, 4.21), (0, 4.41),
                    (.36, 4.63), (1.61, 4.76), (2.37, 4.4, .27), (4.17, 4.4, .29),
                    (4.7, 4.64), (18.77, 4.64), (19.71, 4.61), (20.93, 4.27),
                    (22.41, 3.53), (24.07, 2.34), (25.13, 1.84),
                    (26.41, 1.68), (31.76, 1.68), (32.84, 1.87)], 36)
    m.label(j, 0, -4.64, 11.64, 8.04, 4.64)
    glint(m, -1.16, [(6.33, 4.64), (10.91, 4.64), (18.77, 4.64),
                     (19.71, 4.61), (20.93, 4.27), (22.41, 3.53)])
    glint(m, .72, [(26.71, 1.68), (29.41, 1.68), (30.91, 1.68)])
    m.wrap(GOLD, 0, 0, 5.13, 4.72, 4.53, .41)
    m.wrap(IVORY, 0, 0, 28.81, 1.79, 1.47, 2.37)
    m.rim(GOLD, 0, 0, 30, 1.76, .16, 16, 6)
    pump(m, 32.17, GOLD, 1)


def mint(m, j):
    glass(m, EMERALD, [(2.13, 1.44), (.76, 3.83), (0, 4.31), (0, 5.27),
                       (.41, 5.71), (1.17, 5.86), (1.81, 5.27), (2.86, 5.21, .29),
                       (4.56, 5.61, .39), (5.81, 5.94), (15.83, 5.94),
                       (16.71, 5.61, .33), (17.91, 5.03, .31), (18.87, 4.16, .31),
                       (19.61, 2.56), (20.37, 1.77), (21, 1.61), (25.21, 1.61),
                       (25.47, 2.04), (26.26, 2.04)], 32)
    m.label(j, 0, -5.94, 10.96, 8.87, 5.94)
    glint(m, 1.1, [(7.01, 5.94), (8.64, 5.94), (14.91, 5.94)], IVORY)
    swing_top(m, 26.16, RED)


def lemonade(m, j):
    # Gassosa in vetro azzurro. Il collo svasato conserva due tacche di stampo.
    glass(m, SKY, [(1.71, 1.44), (.71, 3.21), (0, 4.02), (0, 4.57),
                   (.47, 4.89), (1.36, 4.91), (1.81, 4.67), (3.61, 4.23),
                   (5.21, 4.43), (6.14, 4.84), (16.61, 4.84),
                   (17.76, 5.11), (19.17, 5.01), (20.41, 4.61),
                   (22.31, 3.61), (24, 2.41), (25.76, 1.87),
                   (29.1, 1.74), (30.71, 1.86), (31.14, 1.63), (32.47, 1.63)], 32)
    m.label(j, 0, -4.84, 11.33, 8.11, 4.84)
    glint(m, -.7, [(16.61, 4.84), (17.76, 5.11), (19.17, 5.01),
                   (20.41, 4.61), (22.31, 3.61), (24, 2.41)], IVORY)
    glint(m, 1.18, [(6.71, 4.84), (10.21, 4.84), (15.41, 4.84)])
    for h, r in ((2, 4.64), (4.31, 4.37), (17.74, 5.11), (28.41, 1.77)):
        m.rim(SKY, 0, 0, h, r, .17, 20, 6)
    crown(m, 31.91, 1.76, TEAL)


def aperitif(m, j):
    # Caraffa bassa con spigoli molati e tappo sfaccettato.
    decanter(m, RUBY, [(1.61, 1.96, 2.13, .63), (0, 4.71, 3.61, .81),
                        (0, 5.56, 4.61, .87), (.51, 6.12, 4.99, 1.07),
                        (1.31, 6.12, 4.99, 1.07), (1.73, 5.84, 4.74, 1.07),
                        (2.73, 5.84, 4.74, 1.07), (3.37, 6.11, 5, 1.61),
                        (15.66, 6.11, 5, 1.61), (16.33, 6.16, 5.11, 1.6),
                        (17.41, 6.16, 5.11, 1.6), (19.74, 3.21, 2.69, 1.54),
                        (20.13, 2.23, 2.23, 1.97), (22.41, 2.23, 2.23, 1.97)], 2)
    m.label(j, 0, -5, 10.41, 8.87)
    for s in (-1, 1):
        reflection(m, [(5.41*s, -4.67, 4.13), (5.41*s, -4.67, 11.81),
                       (5.41*s, -4.67, 15.14)], IVORY)
    m.post(BLACK, 0, 0, [(21.21, 2.47), (22.63, 2.47), (22.86, 2.11)])
    m.rim(GOLD, 0, 0, 22.14, 2.41, .23, 16, 6)
    m.post(GOLD, 0, 0, [(22.74, 1.63), (24.61, 1.63)])
    glass(m, RUBY, [(23.91, 1.33), (25.01, 2.31, .46), (26.61, 3.41, .41),
                    (28.63, 2.41, .34), (29.01, 1.36)], 16)


def citron(m, j):
    # Cedrata con spalle a gradini. La parte centrale liscia riceve la carta.
    glass(m, AMBER, [(1.31, .87), (.71, 2.64), (0, 3.64), (0, 4.07),
                     (.46, 4.44), (1.14, 4.44), (2.31, 4.16),
                     (3.17, 4.04, .27), (5.71, 4.41, .26), (6.44, 4.51),
                     (17.41, 4.51), (18.71, 4.41), (19.16, 4.47), (19.76, 4.11),
                     (20.36, 4.13), (20.97, 3.81), (21.47, 3.81), (22.06, 3.47),
                     (24.47, 2.54), (25.61, 2.11), (26.81, 1.81), (30.91, 1.81),
                     (31.46, 2.07), (31.81, 2.07), (32.07, 1.87), (33.61, 1.87)], 28)
    m.label(j, 0, -4.51, 11.76, 7.64, 4.51)
    glint(m, -1.11, [(8.67, 4.51), (11.36, 4.51), (16.71, 4.51)])
    glint(m, -.61, [(22.06, 3.47), (24.47, 2.54), (25.61, 2.11), (26.81, 1.81)], IVORY)
    m.post(TEAL, 0, 0, [(27.76, 1.86), (30.71, 1.86)], 24)
    m.wrap(GOLD, 0, 0, 30.27, 1.93, 1.81, .33)
    crown(m, 33.14, 2.01, GOLD, 15)


def soda(m, j):
    # Secondo sifone. Corpo schiacciato con due cinture cromate, maniglia
    # a ponte laterale e testa smaltata con cartuccia avvitata sul retro.
    decanter(m, SKY, [(2.13, 1.7, 1.51, 1.11), (0, 3.63, 3.17, 1.87),
                       (0, 4.37, 3.81, 2.33), (.43, 4.91, 4.23, 2.71),
                       (1.91, 5.31, 4.44, 3.14), (3.17, 5.51, 4.61, 1.61),
                       (18.67, 5.51, 4.61, 1.61), (20.14, 5.46, 4.47, 2.1),
                       (21.71, 5.21, 4.27, 2.76), (23.31, 4.36, 3.76, 3.11),
                       (24.47, 3.16, 2.97, 2.47), (25.11, 2.26, 2.26, 2.11),
                       (26.71, 2.26, 2.26, 2.11)], 5)
    m.label(j, 0, -4.61, 11.27, 7.73)
    for h in (4.11, 17.41):
        m.box(SILVER, (0, 0, h), (11.33, 9.54, 1.46), 1.74, .36, 3)
        m.box(TEAL, (0, 0, h), (11.41, 9.66, .53), 1.77, .14, 3)
    reflection(m, [(-4.81, -4.31, 5.11), (-4.81, -4.31, 10.77),
                   (-4.81, -4.31, 15.87)], IVORY)
    reflection(m, [(1.81, -4.5, 19.81), (1.81, -4.27, 21.71),
                   (1.41, -3.76, 23.31), (1.01, -2.91, 24.47)])
    m.post(DARK, 0, 0, [(24.91, 2.53), (25.94, 2.73), (29, 2.43)], 24)
    glass(m, SILVER, [(26.11, 2.89, .22), (27.51, 2.89, .22),
                       (28.21, 2.51), (29, 2.51)], 36)
    m.post(TEAL, 0, 0, [(28.61, 2.54), (29.14, 2.81), (32.71, 2.81),
                        (33.54, 2.4), (34.13, 1.76)], 24)
    m.rim(SILVER, 0, 0, 29.41, 2.81, .17, 16, 6)
    m.collar(SILVER, (0, -2.76, 31.7), (0, 1, 0), 1.3, .81, .61, 16)
    m.wheel(RED, 0, -2.41, 31.7, .87, .87, 12)
    tap(m, 31.3, DARK, 1)
    m.tube(SILVER, [(0, 1.74, 30.41, 1.43), (0, 4, 29.47, 1.41),
                    (0, 5.41, 27.66, 1.41), (0, 5.41, 22.76, 1.43),
                    (0, 5.41, 21.76, .77)], 14)
    m.post(SILVER, 0, 5.41, [(20.67, .81), (22.01, .81)])
    m.post(BLACK, 0, 0, [(33.71, 1.39), (35.21, 1.39), (35.84, 1.71)])
    m.box(SILVER, (-.91, 0, 36.1), (6.44, 2.14, 1.46), .81, .51, 3)
    m.pipe(SILVER, .61, [(-3.43, 0, 36.1), (-4.83, 0, 35.41),
                         (-5.77, 0, 33.41), (-5.77, 0, 28.41)], 10)
    m.box(TEAL, (-5.77, 0, 29.14), (1.81, 2.81, 5.37), .77, .56)
    m.pin(-3.01, -1.03, 36.1, .52, -11)


def herbal(m, j):
    # Elisir d'erbe. Tallone e spalla a coste, collo nastrato e tappo
    # in noce, con un anello metallico articolato.
    glass(m, EMERALD, [(2.61, 1.41), (.74, 3.43), (0, 4.21), (0, 4.69),
                       (.47, 5.06), (1.43, 5.14), (2.26, 4.93, .26),
                       (4.14, 4.83, .31), (5.43, 4.91), (18.41, 4.91),
                       (19.31, 4.91, .21), (20.37, 5.34, .27),
                       (21.71, 5.16, .24), (22.84, 4.04, .33),
                       (23.73, 2.37), (24.73, 1.91), (29.66, 1.91)], 36)
    m.label(j, 0, -4.91, 12.06, 8.67, 4.91)
    glint(m, 1.22, [(6.33, 4.91), (11.73, 4.91), (15.84, 4.91)])
    m.post(GOLD, 0, 0, [(25.16, 2.04), (28.11, 2.04), (29.31, 2.54),
                        (29.97, 2.54), (30.21, 1.71)], 24)
    m.wrap(DARK, 0, 0, 27.01, 2.11, 1.87, 1.61)
    m.post(NUT, 0, 0, [(30.06, 1.61), (30.87, 2.51), (31.46, 2.81),
                       (32.67, 2.81), (33.41, 2.04), (33.61, 1.31)], 20)
    m.rim(GOLD, 0, 0, 32, 2.77, .21, 16, 6)
    m.collar(GOLD, (0, 0, 35.16), (0, 1, 0), 2.43, 1.8, .74, 24)


def almond(m, j):
    # Orzata. Fiaschetta bassa a gradoni con erogatore laterale.
    decanter(m, COBALT, [(1.11, 1.88, 1.49, .81), (0, 4.74, 3.43, .81),
                          (0, 5.54, 4.21, 1.31), (.67, 5.84, 4.67, 1.31),
                          (1.11, 5.84, 4.67, 1.31), (1.87, 5.54, 4.51, 1.14),
                          (3.57, 5.71, 4.73, 1.21), (15.94, 5.71, 4.73, 1.21),
                          (16.41, 5.81, 4.77, 1.37), (17.41, 5.81, 4.77, 1.37),
                          (17.76, 4.36, 3.73, 1.33), (18.71, 4.36, 3.73, 1.33),
                          (19.21, 2.61, 2.51, 1.91), (19.74, 2.61, 2.51, 1.91),
                          (20.47, 1.91, 1.91, 1.64), (22.74, 1.91, 1.91, 1.64)])
    m.label(j, 0, -4.73, 10.84, 8.53)
    for k in range(-4, 5):
        m.front(COBALT, k*1.04, -4.71, 4.74, .61, 2.31, .41, .28, .14)
    reflection(m, [(-4.83, -4.66, 5.77), (-4.83, -4.66, 9.74),
                   (-4.83, -4.66, 14.19)], IVORY)
    pump(m, 22.23, SILVER, -1)


def chinotto(m, j):
    # Chinotto a collo lungo e strozzatura alla base della campana.
    glass(m, AMBER, [(2.1, .84), (.61, 3.13), (0, 3.81), (0, 4.71),
                     (.73, 5.07), (1.41, 5.17), (2.47, 5.07),
                     (4.11, 4.61), (4.81, 4.64), (5.14, 4.94),
                     (16.71, 4.94), (17.21, 4.77), (18.81, 4.73),
                     (20.71, 4.41), (22.36, 3.51), (23.91, 2.43),
                     (25.61, 1.87), (27.13, 1.61), (31.61, 1.61)], 32)
    m.label(j, 0, -4.94, 10.84, 8.64, 4.94)
    glint(m, -1.17, [(6.46, 4.94), (9.21, 4.94), (13.81, 4.94)])
    glint(m, -.61, [(18.81, 4.73), (20.71, 4.41), (22.36, 3.51), (23.91, 2.43)], IVORY)
    m.post(RED, 0, 0, [(25.64, 1.98), (27.27, 1.71), (30.36, 1.71)], 24)
    m.wrap(GOLD, 0, 0, 29.81, 1.79, 1.61, .46)
    swing_top(m, 31.53, BLACK)


def bottles(m):
    # Una sola fila, sfalsata di pochi centimetri. L'estrazione in piano
    # libera anche le teste dei sifoni sotto la mensola a quota 184,45.
    row = ((seltzer, 191, 441), (bitters, 205, 439.5), (grenadine, 219, 443),
           (mint, 232.5, 441), (lemonade, 246, 438), (aperitif, 260, 441),
           (citron, 274, 443.7), (soda, 288, 440.5), (herbal, 302.5, 444),
           (almond, 316, 440), (chinotto, 329, 442))
    drinks = (("il sifone di seltz", 1.36, 5.79), ("l'amaro", 1.04, 4.93),
              ("la granatina", .83, 4.62), ("lo sciroppo di menta", .91, 5.82),
              ("la gassosa", .72, 4.8), ("l'aperitivo", .86, 5.07),
              ("la cedrata", .62, 4.49), ("il sifone di soda", 1.24, 4.9),
              ("l'elisir alle erbe", .84, 4.92), ("l'orzata", .79, 4.91),
              ("il chinotto", .68, 4.81))
    for j, (make, x, y) in enumerate(row):
        start = len(m.vertices)
        make(m, j)
        place(m, start, x, y, BOTTLE_SHELF)
        name, kg, radius = drinks[j]
        mark(m, start, name, "Glass", kg, "bottle", radius=radius, pull=(0, 38, 0))


def coffee_caddy(m, index, slot, height):
    # Due formati di scatole sullo stesso ripiano. Le basi delle maniglie
    # si appoggiano al coperchio di noce.
    h = height - 7
    if index % 2:
        decanter(m, slot, [(0, 9.41, 8.31, 1.91), (.77, 10.36, 9.31, 2.21),
                            (1.41, 10.36, 9.31, 2.21), (2.27, 10.11, 9.17, 2.11),
                            (h-1, 10.11, 9.17, 2.11), (h, 9.73, 8.71, 1.87),
                            (h+1, 9.31, 8.34, 1.67)])
        m.box(NUT, (0, 0, h+1.83), (21.37, 19.7, 3.17), 2.31, .76, 4)
        m.box(GOLD, (0, 0, h+1.61), (21.51, 19.91, .61), 2.31, .27, 4)
        m.box(DARK, (0, 0, 1.71), (20.87, 18.96, .67), 2.34, .27, 4)
        m.label(12+index, 0, -9.17, 13.77, 15.11)
        front = -9.47
    else:
        glass(m, slot, [(0, 9.74), (.71, 10.61), (1.34, 10.61), (2.1, 10.41),
                        (h-1.11, 10.41), (h-.48, 10.23), (h+.11, 9.87),
                        (h+1.36, 9.87)])
        m.post(NUT, 0, 0, [(h+.43, 10.14), (h+1.01, 10.97), (h+2.67, 10.97),
                            (h+3.41, 10.13)], 32)
        m.wrap(GOLD, 0, 0, h+1.41, 11.07, 10.77, .63, 32)
        m.rim(DARK, 0, 0, 1.64, 10.51, .28, 28, 6)
        m.label(12+index, 0, -10.41, 13.76, 14.66, 10.41)
        front = -10.53
    # Chiusura a leva e gancio sotto il bordo del coperchio.
    m.front(DARK, 0, front, h-.13, 4.77, 4.71, .91, .63, .21)
    for s in (-1, 1):
        m.front(GOLD, 1.71*s, front-.51, h-.21, .71, 3.91, .46, .26, .17)
        m.pin(s*1.67, front-.73, h-1.41, .31)
        m.box(GOLD, (s*4.41, 0, h+3.81), (2.71, 3.63, 1.01), .71, .31)
        m.rod(GOLD, (s*4.41, 0, h+3.91), (s*4.41, 0, h+5.86), .61, 10)
    m.rod(SILVER, (-2.21, front-.81, h+.57), (2.21, front-.81, h+.57), .47, 10)
    m.front(GOLD, 0, front-1, h-.41, 2.37, 3.63, .67, .56, .26)
    m.rod(NUT, (-4.74, 0, h+5.77), (4.74, 0, h+5.77), .91, 14)
    m.rod(GOLD, (-4.13, 0, h+5.77), (4.13, 0, h+5.77), 1.04, 14)


def dry_jar(m, index, slot):
    # Biscotterie larghe in smalto con coperchio di legno cerchiato.
    # L'impugnatura a fungo non si sovrappone al ripiano superiore.
    h = (16.71, 17.27, 16.71, 17.27)[index]
    r = (11.41, 10.96, 11.41, 10.96)[index]
    glass(m, slot, [(0, r-1.21), (.71, r-.21), (1.51, r), (h-.61, r),
                    (h, r-.33), (h+.47, r-1.31), (h+1.31, r-1.31)])
    m.rim(GOLD, 0, 0, 1.57, r-.06, .33, 24, 6)
    m.post(DARK, 0, 0, [(h+.27, r-1.04), (h+1.14, r-.61)], 24)
    m.post(NUT, 0, 0, [(h+.76, r-.21), (h+1.21, r+.33), (h+2.31, r+.33),
                       (h+2.87, r-.41), (h+3.14, r-2.71)], 28)
    m.rim(GOLD, 0, 0, h+1.67, r+.33, .21, 28, 6)
    m.post(GOLD, 0, 0, [(h+3, 1.61), (h+3.61, 1.61), (h+4.16, 2.31),
                        (h+4.66, 1.71)], 16)
    for s in (-1, 1):
        m.pipe(GOLD, .53, [(s*(r-.41), 0, 14), (s*(r+2.14), 0, 13.71),
                          (s*(r+2.74), 0, 12.61), (s*(r+2.74), 0, 9.41),
                          (s*(r+2.13), 0, 8.31), (s*(r-.37), 0, 8.21)])
        for k in (8.21, 14):
            m.rod(DARK, (s*(r-.41), 0, k), (s*(r+.41), 0, k), 1.11)
    m.label(11, 0, -r, 10.91, 10.17, r)


def pouch(m, flavor, slot, clip, height):
    # Busta di miscela sottovuoto con soffietto laterale, pieghe dei lembi,
    # saldatura zigrinata e fermaglio a molla.
    loops = []
    for z, w, d, tuck in ((0, 5.86, 3.47, 1.11), (.87, 6.81, 4.13, .57),
                          (3.61, 6.81, 4.34, .83), (16.64, 6.81, 4.34, .87),
                          (height-4.81, 6.44, 3.76, 1.21),
                          (height-2.31, 6.34, 1.41, 1.91), (height-1, 6.73, .41, 1.41),
                          (height, 6.71, .36, 1.07)):
        edge = w-1.47
        loops.append([(x, y, z) for x, y in (
            (-edge, -d), (edge, -d), (w, -.8*d), (w-tuck, 0),
            (w, .8*d), (edge, d), (-edge, d), (-w, .8*d), (-w+tuck, 0), (-w, -.8*d))])
    m.loft(slot, loops, False)
    m.label(12+flavor, 0, -4.34, 11.03, 9.86)
    for s in (-1, 1):
        # Nervature della piega sui due fianchi.
        m.pipe(slot, .14, [(s*6.71, -3.27, 1.16), (s*6.81, -3.47, 3.61),
                          (s*6.81, -3.47, 16.64), (s*6.44, -3, height-4.81),
                          (s*6.34, -1.11, height-2.31)], 6)
    for k in range(-8, 9):
        m.front(slot, .74*k, -.37, height-.51, .26, .91, .24)
    m.front(clip, 0, -.51, height-.51, 4.27, 1.77, 1.21, .46, .21)
    m.rod(GOLD, (-2.21, 0, height), (2.21, 0, height), .27, 10)
    m.pipe(GOLD, .16, [(-1.41, 0, height), (-1.11, 0, height+1.23),
                       (-.71, 0, height+1.47), (.71, 0, height+1.47),
                       (1.11, 0, height+1.23), (1.41, 0, height)], 6)


def place(m, start, x, y, z, angle=0):
    if angle:
        m.yaw(start, 0, 0, angle)
    for v in m.vertices[start:]:
        v.x += x
        v.y += y
        v.z += z


def tins(m):
    # Marchi allineati tra scorta in sacchetto e miscela in uso.
    finishes = (TEAL, RUST, IVORY, SEA)
    for i, h in enumerate((31.46, 34.67, 32.41, 35.17)):
        start = len(m.vertices)
        coffee_caddy(m, i, finishes[i], h)
        place(m, start, -121+i*25, 444.5+.81*(i%2), 174)
        mark(m, start, "il barattolo di caffè " + BLENDS[i], "Metal", 1.19,
             "box" if i%2 else "cylinder", pull=(0, 41, 0))
    for i, h in enumerate((23.41, 25.11, 24.41, 26.14, 23.61, 25.67)):
        flavor = i % 4
        start = len(m.vertices)
        pouch(m, flavor, finishes[flavor], GOLD if i%2 else DARK, h)
        place(m, start, -124+16.44*i, 438+1.23*(i%3), 219, (2, -3, 1, 0, -5, 3)[i])
        mark(m, start, "la miscela " + BLENDS[flavor], "Food", .51, "hull", pull=(0, 43, 0))
    for i, c in enumerate((RUST, TEAL, RED, SEA)):
        start = len(m.vertices)
        dry_jar(m, i, c)
        place(m, start, 196+31*i, 443.41+.41*(i%2), 228)
        mark(m, start, "la biscottiera", "Metal", 1.02, "cylinder", radius=11.2, pull=(0, 48, 0))


def orange_half(m, x, y, z, tilt):
    # Buccia, albedo, spicchi incassati singolarmente e filamenti chiari.
    # Il semisfero si appoggia sul tagliere dopo la rotazione della polpa.
    start = len(m.vertices)
    m.post(PEEL, 0, 0, [(-5.18, 1.03), (-4.94, 1.94), (-4.26, 3.17),
                        (-3.21, 4.24), (-2.06, 4.81), (-.81, 5.17),
                        (0, 5.19), (.09, 4.83), (-.04, 4.31)], 36)
    m.post(IVORY, 0, 0, [(-.31, 4.73), (.11, 4.79)], 36)
    for k in range(11):
        a = tau*k/11 + .33
        r = 4.42+.08*sin(4*k)
        rings = []
        for h, f in ((.04, .98), (.2, 1), (.29, .96)):
            shape = ((-.16, .63), (-.23, 1.73), (-.26, r-.33),
                     (-.17, r), (.04, r+.04), (.21, r), (.26, r-.31),
                     (.23, 1.71), (.16, .63), (0, .54))
            rings.append([((s-2.41)*f+2.41, b*f) for b, s in shape])
            rings[-1] = [(d*cos(a+b), d*sin(a+b), h) for d, b in rings[-1]]
        m.loft(PULP, rings)
        if k%3 == 2:
            m.tube(IVORY, [(d*cos(a), d*sin(a), .29, w)
                           for d, w in ((1.73, .084), (2.1, .21), (2.41, .11))], 8)
        m.rod(HONEY, (2.9*cos(a+.14), 2.9*sin(a+.14), .29),
              (3.97*cos(a+.12), 3.97*sin(a+.12), .29), .084, 6)
    for v in m.vertices[start:]:
        v.y, v.z = v.y*cos(tilt)-v.z*sin(tilt), v.y*sin(tilt)+v.z*cos(tilt)
    place(m, start, x, y, z-min(v.z for v in m.vertices[start:]))
    mark(m, start, "la mezza arancia", "Food", .094, "hull")


def fruit(m):
    # Tagliere di noce fra spremiagrumi e macinacaffè. Le fibre chiare
    # degli spicchi restano visibili da davanti al banco.
    board = len(m.vertices)
    m.box(NUT, (-88, 429, 95.81), (19.41, 43.61, 1.62), 3.61, .47, 5)
    for side in (-1, 1):
        m.box(IVORY, (-88+7.13*side, 429, 96.47), (.46, 41.71, .4), .21, .11)
    mark(m, board, "il tagliere", "Wood", .76, "tray", surface=96.62, pull=(0, 28, 0))
    orange_half(m, -90.41, 414.03, 96.62, .97)
    orange_half(m, -85.13, 425.31, 96.62, .3)
    for i, (x, y, r) in enumerate(((-92.39, 435.91, 5.41), (-84.23, 445.51, 5.07))):
        fruit_start = len(m.vertices)
        m.post(PEEL, x, y, [(96.62+r*h, r*w) for h, w in (
            (0, .33), (.09, .54), (.26, .76), (.51, .93), (.87, 1.02), (1.24, .97),
            (1.51, .83), (1.71, .64), (1.83, .4), (1.84, .23), (1.74, .11))], 24)
        z = 96.62+r*1.77
        m.post(STEM, x, y, [(z-.21, 1.21), (z+.41, .71), (z+1, .31)], 10)
        for j in range(2):
            start = len(m.vertices)
            m.loft(LEAF, [[(u, b*s, h+t*s) for b, t in
                          ((-1, -.21), (0, -.16), (1, -.21), (1, -.06), (0, .21), (-1, -.06))]
                          for u, h, s in ((0, 0, .66), (2.1, 1.41, 1.81), (4.17, 1.61, 2.14),
                                         (6.21, .71, 1.42), (7.61, -.67, .31))])
            m.pipe(STEM, .123, [(0, 0, .09), (2.1, 0, 1.76), (4.17, 0, 2.06),
                                (6.21, 0, 1.01), (7.61, 0, -.61)], 6)
            place(m, start, x, y, z+.47, (13, -68, 173, 117)[i*2+j])
        mark(m, fruit_start, "l'arancia", "Food", .19 if not i else .166, "ellipsoid")
    # Rigalimoni con manico smaltato e testina dentata d'acciaio.
    start = len(m.vertices)
    x = -81.81
    m.tube(TEAL, [(x, 408.11, 97.66, .71), (x, 408.81, 97.66, 1.04),
                  (x, 415.37, 97.66, 1.04), (x, 416.21, 97.66, .91)], 14)
    m.rod(GOLD, (x, 415.41, 97.66), (x, 416.13, 97.66), 1.11, 14)
    m.rod(SILVER, (x, 416.04, 97.66), (x, 418.71, 97.04), .41, 10)
    m.box(SILVER, (x, 419.21, 96.92), (3.41, 2.81, .61), .61, .21, 3)
    for i in range(-2, 3):
        m.collar(SILVER, (x+i*.61, 420.61, 97.19), (0, 0, 1), .31, .17, .46, 10)
    place(m, start, 0, 0, 96.62-min(v.z for v in m.vertices[start:]))
    mark(m, start, "il rigalimoni", "Metal", .056, "hull")


def milk_jug(m, h, slot):
    # La porcellana del beccuccio si allunga anche sul rovescio del labbro.
    loops = []
    for z, r, flare in ((0, 4.13, 0), (.06, 4.61, 0), (.24, 6.13, 0),
                        (.44, 6.37, 0), (.57, 5.86, 0), (.76, 3.93, 0),
                        (.87, 3.14, .14), (.96, 3.83, .67), (1, 4.16, 1),
                        (1, 3.73, 1), (.96, 3.41, .67), (.86, 2.71, .14), (.67, 3.61, 0)):
        ring = []
        for i in range(24):
            a = tau*i/24
            lip = max(0, -cos(a))**10*flare
            ring.append((r*cos(a)-1.81*lip, r*sin(a), z*h+.81*lip))
        loops.append(ring)
    m.loft(IVORY, loops)
    m.wrap(slot, 0, 0, h*.39, 6.51, 6.11, 2.01)
    m.rim(GOLD, 0, 0, h*.29, 6.23, .17, 24, 6)
    m.pipe(slot, .71, [(3.46, 0, .81*h), (6.14, 0, .81*h), (8.37, 0, .74*h),
                       (9.16, 0, .61*h), (8.41, 0, .49*h), (5.7, 0, .41*h)], 10)


def teapot(m):
    m.post(TEAL, 0, 0, [(0, 4.81), (.61, 5.41), (1.41, 5.06), (3.17, 6.64),
                         (5.81, 7.61), (8.11, 7.77), (11.24, 6.83), (13.47, 5.23),
                         (14.31, 5.11), (14.47, 5.54)], 28)
    m.rim(GOLD, 0, 0, 14.41, 5.51, .33, 24, 6)
    m.rim(IVORY, 0, 0, 8.11, 7.74, .36)
    m.post(IVORY, 0, 0, [(14.31, 5.13), (15.71, 3.74), (16.21, 1.67)], 24)
    m.post(GOLD, 0, 0, [(16, .81), (17, .81), (17.63, 1.36), (18.16, 1.03)], 14)
    m.tube(TEAL, [(-5.71, 0, 6.81, 2.76), (-8.01, 0, 8.81, 2.21),
                  (-9.41, 0, 11.63, 1.47), (-10.21, 0, 13.41, 1.11),
                  (-11.81, 0, 14.21, 1.14), (-12.61, 0, 14.41, 1.38)], 14)
    m.rod(DARK, (-12.41, 0, 14.33), (-12.71, 0, 14.41), .84)
    m.pipe(NUT, .96, [(6, 0, 11.74), (8.31, 0, 12.77), (10.47, 0, 12.61),
                      (11.64, 0, 11.13), (11.83, 0, 8.81), (10.37, 0, 6.14),
                      (6, 0, 4.37)], 12)


def sugar_bowl(m):
    m.post(IVORY, 0, 0, [(0, 4.91), (.53, 5.31), (1.41, 5.31),
                          (4.11, 7.13), (6.73, 7.31), (9.17, 6.61),
                          (9.71, 6.87)], 24)
    m.rim(GOLD, 0, 0, 9.71, 6.81, .31, 24, 6)
    m.post(RUST, 0, 0, [(9.61, 6.74), (10.31, 6.74), (12.31, 3.21), (12.71, 1.61)])
    m.post(NUT, 0, 0, [(12.41, 1.41), (13.11, 1.16), (14.01, 1.87),
                        (14.47, 1.13)], 16)
    m.tube(SILVER, [(4.61, -3.76, 9.47, .31), (6.73, -4.37, 13.71, .33),
                    (7.07, -4.41, 14.91, .61), (7.37, -4.51, 15.81, .51)])


def utensils(m):
    # Portamestoli a bordo ripiegato con cucchiai lunghi e frusta a filo.
    x, y = 316, 412
    start = len(m.vertices)
    m.post(TEAL, x, y, [(95, 5.37), (96.21, 5.61), (109.41, 5.61), (110, 5.41),
                        (110, 5.03), (96.36, 5.03)], 24)
    for h in (96.43, 109.41):
        m.rim(SILVER, x, y, h, 5.61, .24, 24, 6)
    for i, t in enumerate((.11, 1.36, 3.26, 4.77)):
        tip = 117.41+i*.76
        u, v = x+5.41*cos(t), y+5.41*sin(t)
        m.rod(NUT if i==3 else SILVER, (x, y, 95.81), (u, v, tip), .41, 8)
        m.loft(NUT if i==3 else SILVER, [[(u+1.46*r*cos(a), v-d, tip+1.67+2.36*r*sin(a))
                                          for a in (tau*k/16 for k in range(16))]
                                          for r, d in ((.41, -.71), (1, 0),
                                                       (.97, .21), (.46, -.41))])
    m.rod(NUT, (x, y, 96), (x, y, 115), .87)
    m.post(GOLD, x, y, [(113, 1.01), (115.33, 1.01)])
    for i in range(4):
        t = i*pi/4
        m.pipe(SILVER, .16, [(x+b*cos(t), y+b*sin(t), z) for z, b in (
            (115, .37), (119, 1.71), (122, 2.16), (124.63, 1.47), (125.41, 0),
            (124.63, -1.47), (122, -2.16), (119, -1.71), (115, -.37))], 6)
    mark(m, start, "il portamestoli", "Ceramic", .65, "cylinder", radius=5.59)


def porcelain(m):
    # Le quattro pile si possono disfare fino all'ultimo piattino.
    # Il piano d'appoggio di ciascuno coincide con il piede del successivo.
    for k in range(4):
        x, y = 189+19*k, 435.2
        for j in range(5+k%2):
            start = len(m.vertices)
            z=190+1.26*j
            m.post(IVORY,x,y,[(z,4.21),(z+.47,6.34),(z+1.87,8.77),
                        (z+2.01,8.63),(z+1.32,5.82),(z+1.26,4.)],24)
            mark(m, start, "il piattino", "Ceramic", .17, "plate",
                 radius=8.67, surface=z+1.26, pull=(0, 36, 0))
        for i in range((2, 1, 3, 2)[k]):
            start = len(m.vertices)
            m.mug(x,y,z+1.26+6.08*i,TEAL if (k+i)%2 else IVORY,(17*k,171-13*k,17)[i])
            mark(m, start, "la tazza da tè", "Ceramic", .156, "cylinder",
                 radius=4.18, pull=(0, 36, 0))
    # I due bricchi alti affiancano le biscottiere. Ognuno può scorrere in avanti
    # senza attraversare le stoviglie vicine.
    for i, (x, z, h, slot) in enumerate(((310, 228, 23.31, TEAL),
                                         (263, 190, 20.74, RUST),
                                         (328, 228, 24.14, SEA),
                                         (283, 190, 17.36, RUST))):
        start = len(m.vertices)
        milk_jug(m, h, slot)
        place(m, start, x, 438, z, (-7, 0, 9, -17)[i])
        mark(m, start, "il bricco", "Ceramic", .51, "cylinder", radius=6.22, pull=(0, 49, 0))
    start = len(m.vertices)
    sugar_bowl(m)
    place(m, start, 303, 438, 190)
    mark(m, start, "la zuccheriera", "Ceramic", .35, "cylinder", radius=7.12, pull=(0, 36, 0))
    start = len(m.vertices)
    teapot(m)
    place(m, start, 324, 438, 190, 16)
    mark(m, start, "la teiera", "Ceramic", .72, "hull", pull=(0, 39, 0))


def sink(m):
    # Lavello con gocciolatoio a coste e rubinetto a collo di cigno.
    x=249
    m.box(SILVER,(x,430,95.67),(95,47,1.47),3.41,.46,4)
    m.box(DARK,(x-15,430,96.37),(57,41,.86),5.41,.27,5)
    m.box(BLACK,(x-15,430,96.91),(51,36,.44),4.21,.17,4)
    m.post(SILVER,x-15,430,[(97.01,4.81),(97.33,4.81)],18)
    for k in range(7):
        a=k*tau/7
        m.post(BLACK,x-15+2.84*cos(a),430+2.84*sin(a),[(97.18,.83),(97.46,.83)],8)
    for k in range(7):
        m.box(SILVER,(x+18+k*4,430,96.36),(1.67,35,1.26),.81,.31)
    for dx in (-29,-15,-1):
        m.post(SILVER,x+dx,458,[(95,4.21),(96,4.31),(97.42,3.45),(102.36,2.41)])
        if dx!=-15:
            m.rod(GOLD,(x+dx-4,458,102.4),(x+dx+4,458,102.4),1.31)
            m.rod(GOLD,(x+dx,454,102.4),(x+dx,462,102.4),1.31)
            m.post(RED if dx==-29 else SEA,x+dx,458,[(103.41,1.53),(104.04,1.32)],12)
    m.pipe(SILVER,1.41,[(234,458,102),(234,458,120)]+
           [(234,447+11*cos(a),121+11*sin(a)) for a in (pi*k/16 for k in range(17))]
           +[(234,436,115)],14)
    m.post(GOLD,234,436,[(113.87,2.41),(117,2.14)])
    m.rim(DARK, 234, 430, 97.31, 4.71, .21, 20, 6)
    m.collar(SILVER, (234, 430, 97.31), (0, 0, 1), 5.87, 5.13, .57, 28)
    for i in range(4):
        start = len(m.vertices)
        z = 95 + (i+.5)*3.21
        m.box(FELT if i%2 else WEAVE,(316,437,z),(25,32,3.11),2.71,1.26,4)
        for x, w in ((310, 1.63), (311.84, .61)):
            m.box(PAPER, (x, 436.91, z), (w, 32.17, 3.21), .27, .14)
        m.front(FELT if i%2 else WEAVE, 319, 420.91, z,
                12.31, .71, .61, .31, .16)
        m.yaw(start, 316, 437, (-2, 1.61, -.41, 3)[i])
        mark(m, start, "lo strofinaccio", "Fabric", .14, "hull")
    utensils(m)


def press(m):
    # Spremiagrumi a leva con bicchiere e vaschetta di raccolta.
    x=-114
    m.box(DARK,(x,432,97.33),(31,39,4.64),3.61,.81)
    m.box(RED,(x,432,99.81),(30,37,2.51),3.61,.81)
    for s in (-1,1):
        m.rod(SILVER,(x+s*8,444,100),(x+s*8,444,151),1.86,16)
    m.box(RED,(x,442,147),(23,11,8),2.44,.61)
    m.box(DARK,(x,444,118),(20,6.14,4.27),1.16,.41)
    m.box(DARK,(x,434,118),(15,24,3),1.16,.41)
    m.post(SILVER,x,426,[(117,4),(118,5),(122,11),(123.51,11.41),
                        (123.61,10.64),(119.51,5.73)])
    # Spremitore metallico a coste bombate, imbuto con asole di drenaggio.
    start = len(m.vertices)
    glass(m, SILVER, [(119.11, 5.61), (122.21, 5.41, .47), (124.41, 4.77, .44),
                       (126.31, 3.97, .43), (128.01, 2.67, .37),
                       (128.91, 1.36), (129.11, .71)], 28)
    place(m, start, x, 426, 0)
    m.rod(SILVER,(x-6,426,143.41),(x+6,426,143.41),1.51)
    m.post(RED,x,426,[(134,10.77),(136,10.51),(141,7.33),(143,3.8),(144,2)])
    m.rod(GOLD,(x-11,445,149),(x+11,445,149),2.41,18)
    for s in (-1,1):
        m.rod(SILVER,(x+s*5,445,149),(x+s*5,418,141),1.26)
    m.rod(BLACK,(x-8,418,141),(x+8,418,141),2.14,16)
    m.rod(GOLD,(x,426,142),(x,426,144),2.11)
    for s in (-1,1):
        for h in (103,116,143):
            m.rim(GOLD,x+s*8,444,h,1.97,.41,14)
        m.rod(GOLD,(x+s*6.11,418,141),(x+s*7.31,418,141),2.27,16)
    m.post(SILVER,x,426,[(113.77,1.31),(117.81,2.11)],16)
    m.rim(GOLD,x,426,134.31,10.76,.41,24)
    m.rim(SILVER, x, 426, 123.27, 11.31, .26, 28, 6)
    for k in range(18):
        t = k*tau/18
        m.rod(DARK, (x+7.61*cos(t), 426+7.61*sin(t), 120.91),
              (x+9.84*cos(t), 426+9.84*sin(t), 122.97), .31, 7)
    for s in (-1, 1):
        m.rod(DARK, (x+11*s, 445, 149), (x+12.31*s, 445, 149), 2.13, 6)
        m.rod(SILVER, (x+12.21*s, 445, 149), (x+12.61*s, 445, 149), 1.26)
        m.pin(x+8*s, 436.57, 147, 1.01, 44*s)
        m.front(DARK, x+s*9.67, 413.63, 99.87, 5.31, 1.11, .87, .46, .21)
    for k in range(-4, 5):
        m.rod(DARK, (x+k*1.16, 418, 141), (x+.41+k*1.16, 418, 141), 2.24, 16)
    # La goccia rimane sull'ugello. La polpa e la schiuma seguono il bicchiere.
    m.post(PULP, x, 426, [(112.43, .23), (112.91, .54), (113.51, .41),
                          (114.04, .24)], 10)
    start = len(m.vertices)
    m.post(IVORY,x,426,[(101.065,4.61),(112,5.61),(112.31,5.31),(102,4.21)])
    m.post(PULP,x,426,[(106.41,4.91),(110.61,5.27)],14)
    m.rim(TEAL, x, 426, 111.41, 5.54, .23, 24, 6)
    m.rim(GOLD, x, 426, 103.13, 4.81, .21, 20, 6)
    for k in range(9):
        a = tau*k/9
        m.post(IVORY, x+4.41*cos(a), 426+4.41*sin(a), [(110.51, .26),
               (110.64, .29), (110.77, .13)], 8)
    mark(m, start, "la spremuta", "Ceramic", .39, "cylinder", radius=5.41, pull=(0, 29, 0))
    fruit(m)


def drying(m):
    # Due tazze capovolte e posate nello scolapiatti.
    for i,slot in enumerate((TEAL,IVORY)):
        start=len(m.vertices)
        m.mug(274,419+13*i,0,slot,13+17*i)
        for v in m.vertices[start:]:
            v.y,v.z=2*(419+13*i)-v.y,103.07-v.z
        mark(m, start, "la tazzina", "Ceramic", .135, "cylinder", radius=4.18)
    for j in range(3):
        start = len(m.vertices)
        x=282.83+j*4
        m.rod(SILVER,(x,416,97.26),(x+.54,430,97.26),.31,8)
        m.loft(SILVER, [[(x+.54+b*cos(t), 431.67+1.57*b*sin(t), h)
                         for t in (tau*k/16 for k in range(16))]
                        for h, b in ((96.97, .61), (97.31, 1.13), (97.67, 1.44),
                                     (97.77, 1.31), (97.21, .53))])
        m.box(SILVER, (x, 416, 97.27), (1.13, 3.81, .61), .51, .21)
        place(m, start, 0, 0, 96.99-min(v.z for v in m.vertices[start:]))
        mark(m, start, "il cucchiaino", "Metal", .032, "hull")
    m.rim(DARK,234,436,115.34,2.31,.31,16)
    for x in (220,248):
        m.rim(GOLD,x,458,97.24,3.63,.37,16)
    # Flacone a pompa per il sapone.
    start = len(m.vertices)
    m.post(TEAL,188,434,[(95,4.71),(95.71,5.13),(108,5.13),
           (109.41,4.14),(111,2.16),(113,2.16)])
    m.post(GOLD,188,434,[(112,2.51),(114,2.51),(114.61,1.21),(117,.91)])
    m.rod(SILVER,(187,434,116.7),(194,434,116.7),.81)
    m.post(SILVER,194,434,[(115,.61),(117,.61)])
    mark(m, start, "il sapone", "Plastic", .42, "bottle", radius=5.06)


def build(name):
    m=Stock()
    bottles(m)
    tins(m)
    porcelain(m)
    sink(m)
    drying(m)
    press(m)
    return m.assemble(name)


if __name__ == "__main__":
    export_static(__file__,build)
