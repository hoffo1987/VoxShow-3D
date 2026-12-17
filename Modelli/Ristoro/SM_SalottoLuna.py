"""Luna. Divano a quattro posti su una scocca a raggio costante."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from salotto import NUT, WOOD, DARK, RUST, TEAL, HONEY, BONE
from salotto import leg, wire, scatter, cushion


def platform(m):
    # Le testate tornano sotto la scocca a formare una presa sul fianco.
    def strip(slot, y, z, width, height, length, r):
        cross = []
        a, b = width/2-r, height/2-r
        for k, (u, v) in enumerate(((a, b), (-a, b), (-a, -b), (a, -b))):
            for j in range(4):
                t = (k+j/3)*pi/2
                cross.append((u+r*cos(t), v+r*sin(t)))
        xs = [(length*(j-30)/30, 1, 1) for j in range(61)]
        end = [(length+2.33, .98, .83), (length+4.16, .95, .41)]
        xs = [(-x, u, v) for x, u, v in end[::-1]] + xs + end
        m.loft(slot, [[(x, y+u*p, z+v*q) for p, q in cross] for x, u, v in xs])
    strip(DARK, -1.6, 12.62, 69, 3.26, 135, 1.12)
    strip(NUT, -1, 15.91, 77, 5.12, 144, 2.26)
    strip(WOOD, -1, 17.71, 77.3, .64, 144.23, .28)
    strip(RUST, -.3, 22.42, 80.4, 9.16, 145, 3.91)
    wire(m, RUST, [(5*i, 39.89, 24.44) for i in range(-29, 30)], .41)
    for x in (-132, -49, 49, 132):
        s = 1 if x > 0 else -1
        for f in (-1, 1):
            leg(m, x, f*29-1, -s*3.4, -f*2.7, 12.82, 3.72)


def back(m):
    # Le impunture affondano nella pelle dello schienale e sfumano
    # nel profilo arrotondato del bordo superiore.
    profile = [(-37, 20, 0), (-22, 20, 0), (-18, 22, 0), (-16.4, 25, 0),
               (-14.6, 34, 0), (-14.4, 41, .15), (-14.21, 44, .44),
               (-14.07, 49, .88), (-14.48, 57, 1), (-15.41, 66, 1),
               (-16.26, 74, .96), (-17.32, 79, .69), (-18.64, 81, .59),
               (-21.24, 83, .4), (-24.41, 84.26, .29), (-29.17, 84.84, .16),
               (-33.14, 84.66, .067), (-37.28, 83.12, 0), (-39.21, 81, 0),
               (-40.55, 78, 0), (-41.26, 74, 0), (-41.48, 62, 0),
               (-41.28, 49, 0), (-40.26, 31, 0), (-39.81, 24, 0)]
    rows = []
    top, band, lower = [], [], []
    for i in range(-77, 78):
        x = i*1.875
        seam = exp(-((x+7.5)%15-7.5)**2/3.91)
        roll = cos(x*tau/15)
        peak = 6.78*cos(x*pi/180) + .71*cos(x*.068)
        pts = [(x, y-(seam*2.63+.42*roll)*f,
                z+peak*((z-20)/65)**2-seam*f*max(0, (z-73)*.21))
               for y, z, f in profile]
        rows.append(pts)
        top.append(pts[15])
        band.append(pts[20])
        lower.append(pts[6])
    for s in (-1, 1):
        for dx, k in ((3.1, .968), (5.8, .887), (7.4, .731), (8.6, .48), (9.21, .22)):
            row = [(s*(145+dx), -28+(y+28)*k, 48+(z-48)*k) for y, z, _ in profile]
            if s > 0:
                rows.append(row)
            else:
                rows.insert(0, row)
    m.loft(RUST, rows)
    for line in (top, lower, band):
        wire(m, RUST, line, .39)
    for x in range(-120, 121, 15):
        for z, y in ((53, -17.32), (70, -18.86)):
            z += 6.78*cos(x*pi/180)*((z-20)/65)**2
            m.tube(RUST, [(x, y-1.6, z, .77), (x, y+.42, z, 1.21),
                          (x, y+.79, z, .97)], 12)


def arm(m, s):
    sections = []
    for j in range(40):
        t = j/39
        y = -29+72*t
        depth = max(.08, sqrt(max(0, 1-max(0, (t-.856)/.144)**2)))
        high = 58.77 + 15.41*(1-t)**4 + 2.41*sin(t*pi)
        line = []
        for i in range(32):
            a = tau*i/32
            r = (abs(sin(a))**3.25 + abs(cos(a))**3.25)**(-1/3.25)
            x = s*(143.25+3.26*cos(t*pi*.5))+11.66*r*cos(a)*depth
            z = (high+20)/2-(high-20)/2*r*sin(a)*depth
            line.append((x, y, z))
        sections.append(line)
    m.loft(RUST, sections)
    for i in (0, 16):
        wire(m, RUST, [line[i] for line in sections], .39)
    wire(m, RUST, [line[24] for line in sections], .435)


def build(name):
    m = Model()
    platform(m)
    back(m)
    for s in (-1, 1):
        arm(m, s)
    for x in (-99, -33, 33, 99):
        def seat(u, v, h):
            return x+u, 13.11+v, 35.1+h+.041*v + .0021*u*u
        cushion(m, RUST, seat, 32.98, 31.7, 10.02, power=7.5,
                n=60, buttons=((-13, -10), (13, -10)), pull=1.53)
    scatter(m, TEAL, TEAL, -106, 1, 64.7, 43, 42, 13, -13, .33)
    scatter(m, HONEY, BONE, -83, 13, 57.4, 42, 26, -9, 9, 2.1)
    scatter(m, BONE, BONE, 105, .69, 64.4, 42, 44, -15, 16, 3.1)
    scatter(m, TEAL, TEAL, 72, 10, 58.4, 37, 28, 6, -6, 1.7)
    # La curva comune mantiene le sedute tangenti alla scocca.
    for p in m.vertices:
        t = p.x/217
        p.x, p.y = (217-p.y)*sin(t), 217-(217-p.y)*cos(t)
    return m.finish(name, 65000)


if __name__ == "__main__":
    export_static(__file__, build)
