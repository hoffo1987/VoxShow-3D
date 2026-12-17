"""Tende fonoassorbenti della sala. Velluto pesante su binario, orli piombati."""

import sys
from math import cos, sin, tau, dist, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


cloth = "MI_Petrolio"
track = "MI_Metallo"


def panels(m, uv_map, face, width, length, across, down):
    """I bordi ripiegati e la tasca della zavorra appartengono al telo."""
    us = [0, .47, 1.15, 2.45, 2.88, 3.32, 4.1]
    us += [i*width/across for i in range(1, across) if 5 < i*width/across < width-5]
    us += [width-4.1, width-3.32, width-2.88, width-2.45, width-1.15, width-.47, width]
    vs = [0, .58, 1.45, 5.6, 8.25, 8.7, 9.15, 9.75]
    vs += [i*length/down for i in range(1, down) if 11 < i*length/down < length-10]
    vs += [length-8.5, length-7.9, length-7.45, length-7, length-1, length]

    rows = []
    for v in vs:
        front, back = [], []
        for u in us:
            x, y, z = face(u/width, v/length)
            edge = min(u, width-u)
            # Impunture continue a 29 mm dal bordo e a 87 mm da terra.
            pressed = .21*exp(-((edge-2.88)/.34)**2)
            pressed += .19*exp(-((v-8.7)/.34)**2)+.17*exp(-((v-length+7.45)/.34)**2)
            hem = .29*(edge < 3.32)+.48*(v < 9.15)+.37*(v > length-7.9)
            roll = .41*exp(-((v-1.45)/1.36)**2)
            front.append((x, y+pressed-hem*.65-roll, z))
            back.append((x, y+.74+hem+roll, z))
        rows.append(front+back[::-1])

    # Trama continua anche dentro le gole. Campionamento in centimetri di stoffa
    # lungo l'ampiezza media di ogni piega. Una ripetizione corrisponde a 24 cm.
    warp = [0.]
    for i in range(len(us)-1):
        warp.append(warp[-1]+sum(dist(p[i], p[i+1]) for p in rows)/(24*len(rows)))
    uv_map.append((len(m.faces), warp, [v/24 for v in vs]))
    m.loft(cloth, rows)
    # Chiudere con quadrilateri anche dove l'orlo cambia profondità ad ogni piega.
    caps = m.faces[-2:]
    del m.faces[-2:], m.surface[-2:]
    for ring in caps:
        for i in range(len(us)-1):
            m.face((ring[i], ring[i+1], ring[-2-i], ring[-1-i]), cloth)


def rail(m, x, y, span, top, anchors):
    """Canalina di alluminio brunito, guide di scorrimento e linguette di sospensione."""
    m.box(track, (x, y, top+8.1), (span, 8.4, 1.8), .65, .21)
    # Staffe a passo regolare, fissate all'intradosso a quota 771 cm in sala.
    brackets = max(3, round(span/132)+1)
    upper = 771/.985
    for i in range(brackets):
        cx = x+(span-12)*(i/(brackets-1)-.5)
        m.box(track, (cx, y, upper-.61), (9.5, 11.6, 1.22), .74, .22)
        m.box(track, (cx, y, (upper+top+7.8)*.5), (4.1, 5.3, upper-top-9.8), .6)
    for sign in (-1, 1):
        m.box(track, (x, y+sign*3.7, top+5.25), (span, 1, 4.3), .32, .14)
        m.box(track, (x, y+sign*2.7, top+3.45), (span, 2.64, .79), .31, .12)
        m.box(track, (x+sign*(span/2-1), y, top+5.7), (2, 8.6, 6.2), .6, .2)
    for u, v, h in anchors:
        m.box(track, (u, y, top+4.8), (3.3, 5.3, 2.1), .59)
        m.tube(track, [(u, y, top+4.5, .82), (u, y, top+2.7, .82),
                       (u, v+.5, h+.5, .99), (u, v+.5, h-2.4, .94)], 7)


def drop(m, uv_map, side):
    """L'orlo appesantito mantiene il piombo delle pieghe, più morbide a terra."""
    width, length = 229, 760

    def fold(u, t):
        k = u if side > 0 else 1-u
        loose = 1-t
        phase = 8.5*k+.087*sin(13*k+side*.81)+.033*sin(28*k+side*.22)
        phase += loose*(.14*sin(9*k+3*t)+.06*cos(22*k+5*t+side))
        a = tau*phase
        fullness = 1+.115*cos(11*k+2*t)+.07*sin(8*t+18*k+side)
        # Pieghe a S, cimose rientranti e piccole increspature alla base.
        x = 592+width*k+loose*(3.25*sin(8*k+1.6*t+side)+2.4*cos(2*t+side))
        x += 1.4*sin(2*a+.25)
        y = -42+fullness*(14.3*cos(a)-2.5*cos(2*a+.22)+1.4*sin(3*a))
        y += loose*(3.8*sin(10*k+6*t+side)+1.4*cos(18*k-11*t))
        y += 3.2*exp(-t*27)*sin(21*k+side)
        z = 1.12+length*t+(.61*sin(a+.35)+.25*sin(27*k+side))*loose**8
        z -= 1.3*(sin(a)**2)*t**5
        return side*x, y, z

    panels(m, uv_map, fold, width, length, 144, 24)
    rail(m, side*706.5, -42, 238, 761.12, [fold(i/17, 1) for i in range(18)])


def header(m, uv_map):
    """Fascia diritta su un binario separato, davanti ai due teli."""
    width, length = 1636, 80

    def fold(u, t):
        a = tau*(45*u+.085*sin(17*u)+.04*sin(68*u)+.027*(1-t)*cos(u*77+t*6))
        x = width*(u-.5)+.72*sin(2*a)
        y = -85+(6.85*cos(a)-1.2*cos(2*a))*(1+.11*sin(55*u+2*t))
        return x, y, 686+length*t+.49*cos(a)*(1-t)

    panels(m, uv_map, fold, width, length, 540, 4)
    rail(m, 0, -85, width+7, 766, [fold(i/45, 1) for i in range(46)])


def build(name):
    m = Model()
    uv_map = []
    for side in (-1, 1):
        drop(m, uv_map, side)
        # La pedana è ellittica. Un riscontro nero ne completa la superficie
        # sotto l'ultimo tratto dell'orlo, dove l'ellisse si ritira verso il muro.
        height = 48/.985
        m.box("MI_Tela", (side*749, -47, -height/2), (157, 67, height), 2.4, .58, 4)
    header(m, uv_map)
    m.collision((0, -85, 728), (1620, 21, 78))
    model = m.finish(name, 104000)
    coords = model.data.uv_layers[0].data
    for start, warp, weft in uv_map:
        for j, (bottom, top) in enumerate(zip(weft, weft[1:])):
            for side, row in enumerate((warp, warp[::-1])):
                index = start+(2*j+side)*len(warp)
                for i, (a, b) in enumerate(zip(row, row[1:])):
                    loops = model.data.polygons[index+i].loop_indices
                    for loop, point in zip(loops, ((a, bottom), (b, bottom), (b, top), (a, top))):
                        coords[loop].uv = point
    return model


if __name__ == "__main__":
    export_static(__file__, build)
