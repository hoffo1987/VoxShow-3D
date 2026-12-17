"""Luna. Divano a quattro posti su una scocca a raggio costante."""
import sys
from math import cos, sin, tau, pi, exp, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import Model, export_static
from loose import mark
from salotto import NUT, WOOD, DARK, RUST, TEAL, HONEY, BONE
from salotto import leg, wire, scatter, cushion, rotate, tack, BLACK, BRASS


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
               (-13.27, 49, .88), (-13.38, 53, 1), (-13.87, 57, 1), (-14.81, 66, 1),
               (-15.52, 70, 1),
               (-16.26, 74, .96), (-17.32, 79, .69), (-18.64, 81, .59),
               (-21.24, 83, .4), (-24.41, 84.26, .29), (-29.17, 84.84, .16),
               (-33.14, 84.66, .067), (-37.28, 83.12, 0), (-39.21, 81, 0),
               (-40.55, 78, 0), (-41.26, 74, 0), (-41.48, 62, 0),
               (-41.28, 49, 0), (-40.26, 31, 0), (-39.81, 24, 0)]
    rows = []
    top, band, lower = [], [], []
    for i in range(-77, 78):
        x = i*1.875
        seam = exp(-((x+7.5)%15-7.5)**2/5.91)
        roll = cos(x*tau/15)
        peak = 6.78*cos(x*pi/180) + .71*cos(x*.068)
        pts = []
        for y, z, f in profile:
            tuft = exp(-((z-53)/3)**2)+exp(-((z-70)/3)**2)
            pull = f*(seam*(2.61+2.18*tuft)+roll*(.74+.21*cos(z*.41)))
            pts.append((x, y-pull, z+peak*((z-20)/65)**2-seam*f*max(0, (z-73)*.21)))
        rows.append(pts)
        top.append(pts[17])
        band.append(pts[22])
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
        for z, y in ((53, -18.62), (70, -20.51)):
            z += 6.78*cos(x*pi/180)*((z-20)/65)**2
            m.tube(RUST, [(x, y-1.6, z, .79), (x, y+.29, z, 1.31),
                          (x, y+.68, z, 1.21), (x, y+.92, z, .87)], 12)


def arm(m, s):
    sections = []
    for j in range(40):
        t = j/39
        y = -29+72*t
        depth = max(.024, sqrt(max(0, 1-max(0, (t-.856)/.144)**2)))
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
    # Un solo giro continuo, senza interruzione sulla punta del bracciolo.
    welt = [r[0] for r in sections]+[r[16] for r in reversed(sections)]
    wire(m, RUST, welt, .44)
    wire(m, RUST, [line[24] for line in sections], .435)
    tack(m, RUST, [line[23] for line in sections], .21)
    tack(m, RUST, [line[25] for line in sections], .21)


def monitors(m):
    # La cuffia è appoggiata sulla seconda seduta, con i due padiglioni
    # contrapposti. L'archetto ha un secondo nastro elastico all'interno.
    start = len(m.vertices)
    for s in (-1, 1):
        for slot, profile in (
            (BLACK, ((3.87, 3.87), (4.11, 4.77), (4.61, 5.13), (5.66, 5.21), (6.14, 4.93))),
            (TEAL, ((5.83, 4.64), (6.21, 5.04), (7.21, 5.06), (7.51, 4.67))),
            (DARK, ((7.36, 4.46), (8.01, 4.37), (8.41, 3.97), (8.61, 3.43))),
            (BRASS, ((8.41, 3.91), (8.67, 3.77), (8.74, 3.51))),
            (BLACK, ((8.59, 3.34), (9.14, 3.04), (9.33, 2.71)))):
            m.tube(slot, [(s*x, -3.1, 5.11, r) for x, r in profile], 24)
        m.collar(DARK, (s*9.34, -3.1, 5.11), (s, 0, 0), 2.44, 1.83, .14, 22)
        for t in (-1, 1):
            m.rod(BRASS, (s*6.86, -3.1, 5.11+t*4.43),
                  (s*6.86, -3.1, 5.11+t*5.31), .64, 12)
            wire(m, DARK, [(s*6.86, -3.1, 5.11+t*5.21), (s*7.31, -.54, 5.11+t*4.98),
                           (s*8.46, 1.71, 5.11+t*3.17), (s*9.56, 2.57, 5.11+t*1.01)], .42)
        m.box(DARK, (s*9.46, 3.11, 5.11), (1.71, 2.81, 3.36), .74, .36)
        m.box(BRASS, (s*9.46, 3.81, 5.11), (1.81, .59, 3.43), .24, .12)
    for r, dz, w, mat in ((9.51, 0, 2.23, BLACK), (8.61, -1.23, .71, TEAL)):
        rows = []
        for i in range(32):
            a = i*pi/31
            line = []
            for j in range(10):
                u, v = cos(tau*j/10), sin(tau*j/10)
                line.append(((r+.59*u)*cos(a), 3.41+(r+.59*u)*sin(a),
                             5.11+dz+w*v-1.94*sin(a)))
            rows.append(line[::-1])
        m.loft(mat, rows)
    # Il cavo ripiega due volte su se stesso. Il jack è rimasto sul cuscino.
    lead = len(m.vertices)
    path = [(6.33, -7.33, 4.11), (6.77, -9.43, 2), (7.4, -10.14, .43)]
    for i in range(65):
        t = i*tau/32
        path.append((14.61-5.67*cos(t)-1.4*cos(2*t), -10.14+8*sin(t)+i*.054,
                     .33+.29*sin(t*.5)+.2*cos(t)))
    path += [(8.11, -3, .31), (10.91, 4.51, .28), (12.36, 6.84, .26)]
    wire(m, BLACK, path, .181)
    m.tube(BLACK, [(12.36, 6.74, .31, .33), (13.7, 9.11, .38, .47),
                   (14, 9.64, .38, .46)], 8)
    m.rod(BRASS, (14, 9.64, .38), (14.91, 11.39, .36), .223, 8)
    rotate(m, start, x=-31.71, y=16.14, z=45.08, angle=28)
    for p in m.vertices[lead:]:
        u, v = p.x+33, p.y-13.11
        r = (abs(u/32.98)**7.5+abs(v/31.7)**7.5)**(1/7.5)
        pull = sum(exp(-((u-x)**2+(v+10)**2)/24) for x in (-13, 13))
        p.z += max(0, min(1, (48-p.z)*.58))*(.041*v+.0021*u*u-1.6*r*r-1.93*pull)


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
                n=60, buttons=((-13, -10), (13, -10)), pull=2.26, phase=x)
    left = len(m.vertices)
    scatter(m, TEAL, BONE, -106, -2, 63.4, 43, 42, 13, -13, .33, thread=TEAL,
            dye=lambda i, j: HONEY if j in (9, 10) else BONE if j==12 else None)
    gold = len(m.vertices)
    scatter(m, HONEY, HONEY, -83, 13, 56.11, 42, 26, -9, 9, 2.1, buttons=((0, 0),),
            tuft=RUST, pull=3.31, thread=BONE)
    ivory = len(m.vertices)
    scatter(m, BONE, TEAL, 105, -.71, 63.31, 42, 44, -15, 16, 3.1,
            dye=lambda i, j: RUST if j in (9, 10) else HONEY if j==11 else None)
    small = len(m.vertices)
    scatter(m, TEAL, TEAL, 72, 10, 57.1, 37, 28, 6, -6, 1.7,
            buttons=((-8, 0), (8, 0)), tuft=TEAL, pull=3.14, thread=HONEY)
    phones = len(m.vertices)
    monitors(m)
    # La curva comune mantiene le sedute tangenti alla scocca.
    for p in m.vertices:
        t = p.x/217
        p.x, p.y = (217-p.y)*sin(t), 217-(217-p.y)*cos(t)
    mark(m, left, 'il cuscino petrolio', 'Fabric', .57, 'ellipsoid', end=gold)
    mark(m, gold, 'il cuscino ocra', 'Fabric', .39, 'ellipsoid', end=ivory)
    mark(m, ivory, 'il cuscino avorio', 'Fabric', .58, 'ellipsoid', end=small)
    mark(m, small, 'il cuscino piccolo', 'Fabric', .37, 'ellipsoid', end=phones)
    mark(m, phones, 'le cuffie del divano', 'Plastic', .326, 'hull')
    return m.finish(name, 78000)


if __name__ == "__main__":
    export_static(__file__, build)
