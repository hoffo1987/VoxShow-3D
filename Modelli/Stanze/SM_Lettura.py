"""Piantana da lettura, studio. Quote in cm e riferimenti in docs/arte/piantana.md."""

import sys
from math import cos, sin, tau
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model
from cordone import add_cord
from paralume import FOLDS, LIT, METALS, atlas_uv, generate


class Lamp(Model):
    """Le regioni del campionario diventano tre soli slot, anche con presa e cordone."""

    def __init__(self):
        super().__init__()
        self.uv = {}

    def wrap(self, slot, rings, rows, repeats=1, closed=False):
        first = len(self.faces)
        self.loft(slot, rings, closed=closed)
        n = len(rings[0])
        per_turn = n // repeats
        for row, (v, w) in enumerate(zip(rows, rows[1:])):
            for i in range(n):
                u = (i % per_turn)/per_turn
                end = u + 1/per_turn
                self.uv[first+row*n+i] = [(u, v), (end, v), (end, w), (u, w)]

    def turn(self, slot, profile, n=64, xy=(0, 0), **kwargs):
        rings = [[(xy[0]+r*cos(tau*j/n), xy[1]+r*sin(tau*j/n), z)
                  for j in range(n)] for z, r in profile]
        if "rows" in kwargs:
            self.wrap(slot, rings, **kwargs)
        else:
            self.loft(slot, rings, **kwargs)

    def complete(self, name):
        def slot(key):
            if key in LIT:
                return "MI_Opale"
            return "MI_Ottone" if key in METALS else "MI_Noce"

        regions = [key for key, _ in self.surface]
        self.surface = [(slot(key), smooth) for key, smooth in self.surface]
        obj = self.finish(name, 185000)
        data = obj.data
        data.materials["MI_Noce"].name = "MI_Piantana"
        data.materials["MI_Ottone"].name = "MI_OttoneLettura"
        data.materials["MI_Opale"].name = "MI_Paralume"
        uv = data.uv_layers.active.data
        for face, key in zip(data.polygons, regions):
            coords = self.uv.get(face.index)
            if coords is None:
                # Taglio piano per le parti massicce. La vena del piede continua
                # sulla calotta. Proiezione locale dei minuti raccordi metallici.
                axis = max(range(3), key=lambda k: abs(face.normal[k]))
                i, j = ((1, 2), (0, 2), (0, 1))[axis]
                span = 37 if key == "foot" else 24 if key == "stem" else 96
                center = face.center*100 if key != "foot" else Vector()
                # Una proiezione comune sui pezzi contigui tiene uniti i graffi.
                if key != "foot":
                    center = Vector((0, -72 if center.y < -41 else 0, 0))
                coords = [(.5+(self.vertices[p][i]-center[i])/(172 if i == 1 else span),
                           .5+(self.vertices[p][j]-center[j])/span if j == 1 else .018+self.vertices[p][j]/172)
                          for p in face.vertices]
            for corner, (u, v) in zip(face.loop_indices, coords):
                uv[corner].uv = atlas_uv(key, u, v)
        return obj


def base(m):
    # Feltro rientrante, zavorra scura, piatto con bordo a toro e incisioni a filo.
    m.turn("ink", [(0, 14.83), (.035, 15.18), (.32, 15.22), (.37, 15.14)], 112)
    m.turn("bronze", [(.27, 15.62), (.31, 16.04), (.39, 16.24), (.72, 16.31), (.88, 16.12)], 112)
    m.turn("foot", [(.67, 16), (.68, 16.83), (.76, 17.34), (.91, 17.72),
                    (1.09, 17.92), (1.29, 18), (2.12, 18), (2.43, 17.97),
                    (2.72, 17.82), (3.03, 17.51), (3.33, 17.02), (3.56, 16.44),
                    (3.74, 15.6), (3.86, 14.68), (3.96, 13.41), (4.11, 10.1),
                    (4.21, 8.32), (4.34, 6.85), (4.53, 5.3), (4.67, 4.43)], 144)
    for z, r, h in ((1.38, 18.035, .105), (1.64, 18.037, .058),
                    (3.902, 14.21, .078), (3.952, 13.51, .069)):
        m.collar("brass", (0, 0, z), (0, 0, 1), r, r-.21, h, 144)
    m.turn("bronze", [(4.32, 5.7), (4.46, 5.95), (4.62, 5.94), (4.7, 5.88)])
    m.turn("brass", [(4.62, 5.65), (4.72, 5.91), (4.84, 5.91), (4.96, 5.8),
                     (5, 5.58), (5.16, 5.39), (5.48, 4.83), (5.94, 4.25),
                     (6.6, 3.68), (7.41, 3.18), (8.23, 2.85), (9.17, 2.63),
                     (9.75, 2.58), (10.45, 2.58), (10.58, 2.5)], 88)
    m.collar("teal", (0, 0, 9.91), (0, 0, 1), 2.604, 2.52, .48, 64)
    for z in (9.63, 10.19):
        m.collar("brass", (0, 0, z), (0, 0, 1), 2.66, 2.52, .115, 64)


def shaft(m):
    # Sei filetti incassati seguono il rigonfiamento del fuso di noce.
    profile = [(10.29, 2.39), (10.82, 2.42), (13, 2.45), (19, 2.61), (27, 2.94),
               (34, 3.34), (40, 3.59), (44, 3.65), (48, 3.58), (54, 3.36),
               (60, 3.03), (69, 2.44), (77, 1.99), (81, 1.83), (83.18, 1.78)]
    m.turn("stem", profile, 96, rows=[(z-10)/74 for z, _ in profile])
    for i in range(6):
        a = (i+.27)*tau/6
        m.tube("brass", [((r-.055)*cos(a), (r-.055)*sin(a), z, .094) for z, r in profile], 10)
    m.turn("brass", [(82.85, 1.82), (82.93, 1.98), (83.1, 2.12), (83.22, 2.12),
                     (83.34, 2.02), (83.53, 2.02), (85.37, 2.02), (85.6, 1.99),
                     (85.83, 1.84), (86.04, 1.51), (86.11, 1.31), (86.21, 1.24),
                     (86.52, 1.24), (86.63, 1.17)])
    for z in (83.43, 85.48, 86.38):
        r = 1.26 if z > 86 else 2.035
        m.collar("bronze", (0, 0, z), (0, 0, 1), r, r-.095, .09, 64)
    m.turn("brass", [(86.49, 1.058), (86.68, 1.056), (86.78, 1.012), (124.9, 1.012)],
           48, rows=[0, .003, .005, 1])
    # Rotella godronata. La gola è lavorata nel profilo e il centro è smaltato.
    m.rod("bronze", (-1.71, 0, 84.45), (-2.82, 0, 84.45), .52, 28)
    rings = []
    for d, r, tooth in ((2.48, .81, 0), (2.58, 1.13, 0), (2.71, 1.22, .026),
                        (2.78, 1.24, .061), (3.4, 1.24, .061), (3.52, 1.22, .018),
                        (3.62, 1.12, 0), (3.626, .946, 0), (3.568, .888, 0), (3.57, .81, 0)):
        rings.append([(-d, (r+tooth*(-1)**i)*cos(i*tau/96), 84.45-(r+tooth*(-1)**i)*sin(i*tau/96))
                      for i in range(96)])
    m.loft("brass", rings)
    m.tube("teal", [(-x,0,84.45,r) for x,r in ((3.54,.8),(3.62,.805),(3.68,.74),(3.725,.46))], 40)
    m.rod("brass", (-3.69,0,84.45), (-3.78,0,84.45), .245, 32)


def binding(m, z, outer, height, bottom):
    """Il nastro fascia entrambi i lati del cerchio. Due cordoncini coprono la cucitura."""
    edge = height/2
    inner = outer-1.42
    shape = [(-edge, outer-.22), (-edge+.056, outer-.09), (-edge+.16, outer-.02),
             (-edge+.29, outer), (edge-.29, outer), (edge-.16, outer-.02),
             (edge-.056, outer-.09), (edge, outer-.22), (edge, inner+.18), (edge-.07, inner+.04),
             (edge-.18, inner), (-edge+.18, inner), (-edge+.07, inner+.04), (-edge, inner+.18)]
    m.turn("ribbon" if bottom else "teal", [(z+h, r) for h,r in shape], 192,
           rows=[0,.03,.072,.118,.882,.928,.97,1,.97,.94,.90,.10,.06,.03,0], repeats=6, closed=True)
    for sign in (-1, 1):
        m.turn("thread", [(z+sign*(edge-.198)+.091*sin(i*tau/8), outer-.035+.091*cos(i*tau/8))
                          for i in range(8)], 192, rows=[i/8 for i in range(9)], repeats=12, closed=True)
    # Cerchio di filo d'ottone e controbordo interno.
    m.turn("brass", [(z+.166*sin(i*tau/8), inner+.058+.166*cos(i*tau/8)) for i in range(8)],
           144, closed=True)


def shade(m):
    # Le pinces sono leggermente asimmetriche. Verso l'orlo il sarto
    # raccoglie la seta, la pancia della piega resta più libera a metà altezza.
    n = FOLDS*10
    rings = []
    heights = (122.31, 122.8, 123.27, 123.91, 124.88, 126.61, 129.6, 134, 139.8,
               145, 150.4, 154.6, 157.35, 158.83, 159.65, 160.12, 160.58, 161.1)
    for z in heights:
        v = (z-heights[0])/(heights[-1]-heights[0])
        ease = sin(tau*v/2)
        depth = min(1., .17+min(v,1-v)*17)
        ring = []
        for j in range(n):
            angle = tau*j/n
            phase = FOLDS*angle
            a = angle+.0033*sin(13*angle)+.0027*sin(7*angle+.64)
            a += ease*(.004*sin(6*angle+v*3)+.003*cos(9*angle-v))
            a += .0028*sin(phase+.71*v)
            pinch = .95+.061*sin(31*angle+.74)+.07*cos(9*angle-v*4)
            fold = .55*cos(phase)+.07*cos(3*phase)+.097*sin(2*phase)
            r = 24.92-7.06*v+ease*(.57+.092*sin(15*angle+v*6)) + depth*fold*pinch
            ring.append((r*cos(a), r*sin(a), z))
        rings.append(ring)
    # Il risvolto chiuso sotto il nastro collega fodera liscia e pieghe esterne.
    rows = [(z-heights[0])/(heights[-1]-heights[0]) for z in heights]
    for v,z,r in ((.98,160.97,16.98),(.024,122.41,23.98)):
        rows.append(v)
        rings.append([(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)])
    first = len(m.faces)
    m.wrap("silk", rings, rows+[0], closed=True)
    # Sostituisci il pannello posteriore rettilineo con la vera fodera.
    for i in range(first+len(heights)*n, first+(len(heights)+1)*n):
        m.surface[i] = ("lining", True)
    binding(m, 122.16, 25.49, 2.32, True)
    binding(m, 161.09, 18.42, 1.62, False)


def fittings(m):
    # Bussola, isolante e ghiera del portalampada.
    m.turn("bronze", [(123.35, 1.08), (123.41, 1.23), (123.5, 1.37), (124.1, 1.37),
                      (124.19, 1.26), (125.23, 1.26)])
    m.turn("brass", [(124.74, 1.37), (125.01, 1.55), (125.17, 1.85), (125.49, 2.15),
                     (125.82, 2.28), (126.02, 2.31), (126.17, 2.31), (126.28, 2.24),
                     (126.36, 2.21), (126.45, 2.28), (127.26, 2.28), (127.53, 2.22),
                     (128.08, 2.02), (128.48, 1.98), (129.94, 1.98), (130.3, 2.09),
                     (131.41, 2.09), (131.55, 2.03), (131.59, 1.91)])
    for z, r in ((126.32,2.25), (130.53,2.127), (130.85,2.127), (131.17,2.127)):
        m.collar("bronze", (0,0,z), (0,0,1), r, r-.16, .114, 56)
    m.turn("rubber", [(131.48, 1.85), (131.68, 1.92), (131.92, 1.92), (131.99, 1.83)])
    m.turn("bronze", [(131.86, 1.29), (132.79, 1.29)])
    for z in (132.1, 132.4):
        m.collar("brass", (0,0,z), (0,0,1), 1.355, 1.26, .153, 48)
    m.turn("bulb", [(132.61,1.26),(132.77,1.39),(133.07,1.51),(134.19,1.64),(134.91,1.88),
                    (135.74,2.37),(136.63,3.06),(137.53,3.69),(138.46,4.04),(139.39,4.17),
                    (140.16,4.13),(141.1,3.86),(141.95,3.39),(142.66,2.73),(143.21,1.94),
                    (143.57,1.01),(143.68,.37)], 64)
    # Supporto a U con due viti di ritenuta. I raggi si ancorano al cerchio superiore.
    for sign in (-1,1):
        m.tube("brass", [(sign*x,0,z,.236) for x,z in (
            (1,124.51),(5.16,124.51),(5.67,124.65),(6.03,124.99),(6.22,125.66),
            (6.22,128.8),(6.27,129.54),(6.51,130.3),(7.94,133.12),(8.44,134.58),
            (8.61,136.02),(8.61,149.49),(8.49,151.86),(8,154.12),(7.15,156.02),
            (5.87,157.74),(4.31,159.05),(2.36,159.94),(.59,160.26))], 12)
        m.turn("bronze", [(125.74,.33),(125.82,.419),(127.37,.419),(127.45,.34)], 28, (sign*6.22,0))
        m.rod("brass", (sign*6.22,.3,126.45), (sign*6.22,.53,126.45), .2, 20)
    for i in range(3):
        a = i*tau/3 + .44
        m.rod("brass", (cos(a),sin(a),160.53), (17.2*cos(a),17.2*sin(a),161.09), .181)
    m.turn("brass", [(159.94,1.27),(160.15,1.51),(160.77,1.51),(160.94,1.42),
                     (161.12,1.08),(161.57,.79),(161.93,.75),(162.1,.84),(162.48,1.13),
                     (162.74,1.26),(163.23,1.27),(163.49,1.15),(163.65,.91)])
    m.turn("stem", [(163.45,1.03),(163.69,1.18),(164,1.13),(164.36,.98),
                    (164.7,.74),(164.93,.44),(165,.19)], 40)


def switch(m):
    # Il guidacatena devia le sfere lontano dall'asta. Ogni collo
    # entra nelle due sfere adiacenti, senza filo sospeso.
    m.tube("bronze", [(-s/7,s,127.13,r) for s,r in (
        (1.72,.44),(2.14,.73),(2.35,.75),(2.44,.68),(2.48,.46),(2.8,.4))], 32)
    m.tube("brass", [(-s/7,s,z,r) for s,z,r in (
        (2.65,127.13,.321),(5.97,127.13,.321),(6.37,127.07,.321),(6.69,126.91,.321),
        (6.91,126.64,.321),(7,126.27,.321),(7,126.04,.398),(7,125.82,.398))], 20)
    m.turn("bronze", [(125.64,.29),(125.69,.351),(125.87,.35)], 24, (-1,7))
    m.rod("bronze", (-1,7,106.41),(-1,7,125.79), .072, 8)
    for j in range(37):
        z = 106.78+j*.52
        m.turn("brass", [(z+h,r) for h,r in ((-.188,.072),(-.147,.146),(-.078,.19),
                                             (0,.206),(.078,.19),(.147,.146),(.188,.072))], 10, (-1,7))
    handle = [(102.35,.24),(102.42,.47),(102.59,.715),(102.91,.92),(103.26,.981),
              (103.67,.961),(104.14,.866),(104.76,.683),(105.27,.536),(105.89,.457),(106.19,.47)]
    m.turn("stem", handle, 40, (-1,7), rows=[(z-102.28)/4 for z,_ in handle])
    m.turn("brass", [(105.62,.49),(105.71,.56),(105.94,.56),(106.09,.49),
                     (106.21,.35),(106.33,.291),(106.69,.265)], 32, (-1,7))
    m.turn("brass", [(102.19,.131),(102.25,.36),(102.37,.519),(102.59,.746),
                     (102.73,.849),(102.77,.84)], 40, (-1,7))
    m.collar("teal", (-1,7,103.48), (0,0,1), .993, .94, .252, 40)
    for z in (103.31,103.65):
        m.collar("brass", (-1,7,z), (0,0,1), 1.004, .92, .084, 40)


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder)
    lamp = Lamp()
    base(lamp)
    shaft(lamp)
    fittings(lamp)
    switch(lamp)
    shade(lamp)
    add_cord(lamp)
    lamp.collision((0, 0, 62), (27, 27, 124))
    lamp.collision((0, 0, 141), (40, 40, 39))
    return lamp.complete(name)


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
