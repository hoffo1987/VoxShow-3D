"""Falegnameria delle soste. Le quote (x, profondità dalla parete, z) sono in centimetri."""

import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model


WALNUT, WOOD, STEEL, DARK = "MI_Noce", "MI_Legno", "MI_Alluminio", "MI_Metallo"
BLACK, GLOW, TEAL = "MI_Schermo", "MI_Opale", "MI_Petrolio"
PAPER, OCHRE, RED = "MI_Avorio", "MI_Ocra", "MI_InOnda"


MESH = "MI_Risvolto"


class Joinery(Model):
    def slab(self, mat, x, d, z, width, depth, height, radius=0, roll=0, steps=3, yaw=0):
        self.box(mat, (x, -d, z), (width, depth, height), radius, roll, steps, (0, 0, yaw))

    def panel(self, mat, x, d, z, width, depth, height, radius=0, roll=0, steps=3, tilt=0):
        self.box(mat, (x, -d, z), (width, height, depth), radius, roll, steps, (90, tilt, 0))

    def rail(self, mat, a, b, radius, sides=10):
        self.rod(mat, (a[0], -a[1], a[2]), (b[0], -b[1], b[2]), radius, sides)

    def wire(self, mat, path, radius, sides=8):
        self.tube(mat, [(x, -d, z, radius) for x, d, z in path], sides)

    def dial(self, mat, x, d, z, r, length, sides=24):
        self.rail(mat, (x, d, z), (x, d+length, z), r, sides)

    def screw(self, x, d, z, angle=28):
        self.tube(STEEL, [(x, -d+.12, z, .77), (x, -d-.15, z, .77), (x, -d-.30, z, .57)], 10)
        self.panel(DARK, x, d+.32, z, .93, .08, .14, tilt=angle)

    def turn(self, mat, x, d, profile, n=24):
        """Tornitura verticale, compresi i risvolti interni dei recipienti."""
        self.loft(mat, [[(x+r*cos(2*pi*j/n), -d+r*sin(2*pi*j/n), z)
                         for j in range(n)] for z, r in profile])

    def rim(self, mat, x, d, z, w, h, radius, band, depth=.55, steps=8, horizontal=False):
        """Cornice forata. Raggio esterno costante, sezione uguale anche nei quadranti."""
        rings = []
        for inset, shift in [(0, 0), (0, depth), (band, depth), (band, 0)]:
            ring = []
            for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for j in range(steps+1):
                    a = (i+j/steps)*pi*.5
                    u = sx*(w*.5-radius)+(radius-inset)*cos(a)
                    v = sy*(h*.5-radius)+(radius-inset)*sin(a)
                    p = (x+u, -d+v, z+shift) if horizontal else (x+u, -d-shift, z+v)
                    ring.append(p)
            rings.append(ring)
        start = len(self.faces)
        self.loft(mat, rings, closed=True)
        for k in (1, 3):
            for i in range(len(ring)):
                self.surface[start+k*len(ring)+i] = (mat, False)

    def tag(self, x, d, z, width, height, ink=BLACK):
        """Etichetta metallica porta-indice, con cartoncino e due righe d'inventario."""
        self.panel(STEEL, x, d+.24, z, width, .59, height, .43, .14)
        self.panel(PAPER, x, d+.56, z, width-.86, .16, height-.76, .12)
        for k, scale in enumerate((.71, .47)):
            self.panel(ink, x+(scale-.74)*width*.5, d+.67, z+(.14-.29*k)*height,
                       width*scale, .1, height*.072)

    def hinge(self, x, d, z, r):
        self.dial(BLACK, x, d, z, r, 1.7)
        self.dial(STEEL, x, d+1.6, z, r*.75, .59)
        self.dial(DARK, x, d+2.18, z, r*.43, .35, 8)
        self.screw(x, d+2.54, z)

    def handle(self, x, d, z, span):
        """Maniglia a ponte con basette e fissaggi indipendenti."""
        for s in (-1, 1):
            u = x+s*span/2
            self.panel(BLACK, u, d+.26, z, 3.4, .68, 4.3, .64, .18)
            self.dial(STEEL, u, d+.5, z, .93, 3.58, 12)
        self.rail(DARK, (x-span/2-1.6, d+4.11, z), (x+span/2+1.6, d+4.11, z), 1.12, 14)

    def shelf(self, x, z, width, depth, offset=0, thickness=3):
        """Mensola a muro, compresi i tiranti e le viti inferiori delle squadrette."""
        self.slab(WOOD, x, offset+depth*.5, z, width, depth, thickness, .91, .39)
        for s in (-1, 1):
            u, h = x+width*.414*s, z-thickness*.5-.45
            self.panel(DARK, u, offset+.62, h-8, 3.91, 1.24, 16.91, .71, .23)
            self.slab(DARK, u, offset+.45*depth, h, 3.91, .89*depth, .91, .82, .17)
            self.rail(DARK, (u, offset+1, h-12), (u, offset+.69*depth, h), .87)
            self.screw(u, offset+1.23, h-14.68)

    def bezel(self, mat, x, z, profile, n=24):
        """Tornitura con asse orizzontale, quote (profondità, raggio) dal muro."""
        self.loft(mat, [[(x+r*cos(2*pi*j/n), -d, z+r*sin(2*pi*j/n))
                         for j in range(n)] for d, r in profile])

    def piping(self, mat, path, radius, sides=6):
        """Bordino chiuso su una curva tridimensionale, senza fondelli sovrapposti."""
        points = [(x, -d, z) for x, d, z in path]
        def unit(p):
            length = sum(t*t for t in p)**.5
            return tuple(t/length for t in p)
        def cross(a, b):
            return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
        rings = []
        # Asse poco inclinato rispetto alla normale media della curva.
        normal = unit(tuple(sum(cross(p, points[(i+1)%len(points)])[k]
                                for i, p in enumerate(points)) for k in range(3)))
        for i, p in enumerate(points):
            tangent = unit(tuple(a-b for a, b in zip(points[(i+1)%len(points)], points[i-1])))
            v = unit(cross(tangent, normal))
            u = cross(v, tangent)
            rings.append([tuple(p[k]+radius*(u[k]*cos(t)+v[k]*sin(t)) for k in range(3))
                          for t in (2*pi*j/sides for j in range(sides))])
        self.loft(mat, rings, closed=True)

    def knob(self, x, d, z, radius, angle, mat=DARK, count=18):
        """Manopola godronata, ghiera di battuta e tacca di lettura."""
        self.bezel(STEEL, x, z, [(d-.15, radius*1.22), (d+.31, radius*1.22),
                                 (d+.67, radius*1.05)])
        length = 1.18*radius
        self.bezel(mat, x, z, [(d+.61, radius), (d+length+.4, radius),
                               (d+length+.68, .87*radius)])
        for j in range(count):
            a = 2*pi*j/count
            self.dial(BLACK, x+radius*.98*sin(a), d+.74, z+radius*.98*cos(a),
                      radius*.073, length-.34, 6)
        a = angle*pi/180
        self.panel(PAPER, x+radius*.52*sin(a), d+length+.73, z+radius*.52*cos(a),
                   radius*.153, .15, radius*.57, tilt=angle)
