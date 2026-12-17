"""Falegnameria delle soste. Le quote (x, profondità dalla parete, z) sono in centimetri."""

import sys
from math import cos, sin, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model


WALNUT, WOOD, GOLD, DARK = "MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo"
BLACK, GLOW, TEAL = "MI_Schermo", "MI_Opale", "MI_Petrolio"
PAPER, OCHRE, RED = "MI_Avorio", "MI_Ocra", "MI_InOnda"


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
        self.tube(GOLD, [(x, -d+.12, z, .77), (x, -d-.15, z, .77), (x, -d-.30, z, .57)], 10)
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

    def canopy(self, x, z, width, depth, r):
        """Cappello in noce, gola d'ottone e diffusore sotto il bordo anteriore."""
        self.slab(WALNUT, x, depth*.5, z, width, depth, 6, r, .85, 7)
        self.rim(GOLD, x, depth*.5, z-.85, width+.22, depth-.04, r+.11,
                 .32, .93, 7, horizontal=True)
        self.slab(DARK, x, depth-6, z-3.42, width-2*r, 7, .95, 3.2, .28)
        self.slab(GLOW, x, depth-6, z-4, width-2*r-2, 5, .61, 2.4, .23, 6)
