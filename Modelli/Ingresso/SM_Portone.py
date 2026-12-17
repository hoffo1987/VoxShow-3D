"""Portone del foyer. Fianchi e sopraluce fissi, origine al centro della soglia."""

import sys
from math import cos, pi, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD, BRASS, BRONZE = "MI_Noce", "MI_Ottone", "MI_Metallo"
GLASS, INK = "MI_Opale", "MI_Schermo"
FRONT = (90, 0, 0)


def glazing(m, x, low, high, width, top, bottom, ribs, depth):
    """Serramento con raggi diversi in alto e in basso. Profondità positiva verso il foyer."""
    def outline(inset, relief):
        points = []
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            radius = top if sz > 0 else bottom
            cz = high-top if sz > 0 else low+bottom
            for j in range(6):
                a = (i+j/5)*pi/2
                points.append((x+sx*(width/2-radius)+(radius-inset)*cos(a),
                               -depth-relief, cz+(radius-inset)*sin(a)))
        return points

    # Guarnizione scura, fermavetro imbutito e costa interna satinata.
    m.loft(INK, [outline(-.66, -.25), outline(-.66, .32)])
    start = len(m.faces)
    profile = ((0, .28), (0, 1.08), (.36, 1.46), (1.84, 1.46), (2.18, 1.14), (2.18, .28))
    m.loft(BRASS, [outline(*p) for p in profile], closed=True)
    for k in (2, 5):
        m.surface[start+24*k:start+24*(k+1)] = [(BRASS, False)]*24

    # La lastra corre fra le due battute e affonda sotto il bordino.
    # Cinque campioni per onda. L'ultima coppia di vertici di una costa
    # è anche la prima della seguente, così il riflesso scorre senza salti.
    panes = []
    half = width/2-1.42
    for i in range(5*ribs+1):
        u = half*(2*i/(5*ribs)-1)
        y = -depth-.65+.22*cos(tau*i/5)

        def sag(r):
            d = max(0, abs(u)-width/2+r)
            return r-sqrt(max(0., (r-1.42)**2-d*d))

        a, b = low+sag(bottom), high-sag(top)
        panes.append([(x+u, y, a), (x+u, y+.28, a), (x+u, y+.28, b), (x+u, y, b)])
    start = len(m.faces)
    m.loft(GLASS, panes, False)
    for k in range(5*ribs):
        m.surface[start+4*k+3] = (GLASS, True)


def tambour(m, x, low, high, width, count, depth):
    """Canne in noce, fresate su un unico pannello con fughe scure."""
    pitch = width/count
    m.box(INK, (x, -depth, (low+high)/2), (width, .5, high-low))
    for k in range(count):
        cx = x+(k-(count-1)*.5)*pitch
        section = [(cx+.46*pitch*cos(a), -depth-.15+.94*sin(a))
                   for a in (pi+i*pi/6 for i in range(7))]
        m.loft(WOOD, [[(u, v, z) for u, v in section] for z in (low, high)])
    for z in (low, high):
        m.box(BRASS, (x, -depth-.61, z), (width+.24, 1.31, .84), .11, steps=1)


def sparkle(m, x, z, depth, width, height):
    """Bagliore a quattro punte in ottone stampato a rilievo."""
    shape = [(width*cos(t)**3, height*sin(t)**3) for t in (tau*i/20 for i in range(20))]
    m.loft(BRASS, [[(x+u*s, -depth-d, z+v*s) for u, v in shape]
                   for d, s in ((0, 1), (.48, .82))], False)


def finish(m, name):
    # Venatura del noce lungo i montanti e il canneté.
    obj = m.finish(name, 9600)
    data = obj.data
    uv = data.uv_layers.active
    for p in data.polygons:
        if data.materials[p.material_index].name == WOOD and abs(p.normal.z) < .7:
            for i in p.loop_indices:
                u, v = uv.data[i].uv
                uv.data[i].uv = (v, -u)
    return obj


def build(name):
    m = Model()
    # Vano da 204,92 × 221,6. La schiena dei montanti poggia a Y +4,5.
    m.box(WOOD, (0, -.5, 259.8), (346, 10, 76.4), .92, steps=2)
    for s in (-1, 1):
        x = s*137.73
        m.box(WOOD, (x, .85, 110.8), (70.54, 7.3, 221.6))
        for u in (107.46, 168.):
            m.box(WOOD, (s*u, -3.55, 110.8), (10, 6, 221.6), 1.29, steps=3)
            m.box(BRASS, (s*u, -6.58, 110.8), (1.49, .43, 221.6), .19, steps=1)
            for dx in (-2.47, 2.47):
                m.box(BRONZE, (s*u+dx, -6.54, 110.8), (.52, .23, 221.6))
            m.box(BRASS, (s*u, -3.68, 7.), (10, 6.62, 14), .48, steps=2)
        glazing(m, x, 50, 211.5, 48, 21, 7, 14, 2.8)
        tambour(m, x, 18.5, 46, 48, 12, 2.8)
        m.box(BRASS, (x, -3.15, 7), (50.54, 1.04, 14))
        m.box(BRONZE, (x, -3.36, 15.12), (50.54, .42, 1.02))
        # Il medaglione sembra sospeso sul vetro. I tre traversini
        # proseguono sull'anta all'altezza della presa.
        for z, h in ((108., .63), (111., 1.75), (114., .63)):
            m.box(BRASS, (x, -4.46, z), (48, .72, h))
        m.rod(BRASS, (x, -4.4, 111), (x, -5.69, 111), 10.36, 36)
        m.rod(INK, (x, -5.67, 111), (x, -5.81, 111), 9.26, 36)
        sparkle(m, x, 111, 5.79, 6.24, 8.86)

        # Le bacchette sul sopraluce divergono dalla targa come due fasci.
        glazing(m, s*117.6, 229.5, 290.5, 89.2, 10, 10, 23, 5.5)
        for k in range(-2, 3):
            m.rod(BRASS, (s*69, -7.08, 260+k*1.6), (s*161, -7.08, 260+k*10), .75, 8)
        m.box(BRASS, (s*69., -6.8, 260), (2.1, 3.8, 76), .68, steps=2)

    # La superficie utile per le lettere è X ±67 cm, Z da 222 a 298 cm.
    # Il pannello è cieco. Il piano di attacco in Blender è Y = −7,5 cm.
    m.box(INK, (0, -6.25, 260), (138, 2.5, 76))
    m.box(BRASS, (0, -5.93, 221.8), (345.4, 3.62, .4), .18, steps=1)
    return finish(m, name)


if __name__ == "__main__":
    export_static(__file__, build)
