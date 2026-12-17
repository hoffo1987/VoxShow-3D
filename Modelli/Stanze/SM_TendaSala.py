"""Tende fonoassorbenti della sala. Velluto pesante su binario, orli piombati."""

import sys
from math import cos, sin, tau, dist, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


cloth = "MI_Petrolio"
track = "MI_Metallo"


def panels(m, uv_map, face, width, length, across, down, leading=0):
    """I bordi ripiegati e la tasca della zavorra appartengono al telo."""
    us = [0, .38, 1.22, 2.43, 2.88, 3.32, 4.1]
    us += [i*width/across for i in range(1, across) if 5 < i*width/across < width-5]
    us += [width-4.1, width-3.32, width-2.88, width-2.43, width-1.22, width-.38, width]
    vs = [0, .65, 1.55, 4.35, 8.19, 8.7, 9.31, 10.1]
    vs += [i*length/down for i in range(1, down) if 11 < i*length/down < length-10]
    vs += [length-8.15, length-7.45, length-6.82, length-1, length]

    rows = []
    for v in vs:
        front, back = [], []
        for u in us:
            x, y, z = face(u/width, v/length)
            edge = min(u, width-u)
            # Impunture continue a 29 mm dal bordo e a 87 mm da terra.
            pressed = .21*exp(-((edge-2.88)/.34)**2)
            pressed += .19*exp(-((v-8.7)/.34)**2)+.17*exp(-((v-length+7.45)/.34)**2)
            # Piega doppia sulla cimosa e tasca continua della catena di piombatura.
            hem = .42*(edge < 3.32)+.54*(v < 9.31)+.44*(v > length-7.9)
            roll = .62*exp(-((v-1.55)/1.63)**2)+.32*exp(-((edge-1.22)/1.05)**2)
            rounded = min(1., .49+min(edge, v, length-v)*.99)
            depth = (.38+hem*.85+roll)*rounded
            front.append((x, y+.37-depth+pressed, z))
            back.append((x, y+.37+depth, z))
        rows.append(front+back[::-1])

    # Trama continua anche dentro le gole. Campionamento in centimetri di stoffa
    # lungo l'ampiezza media di ogni piega. Una ripetizione corrisponde a 24 cm.
    warp = [0.]
    for i in range(len(us)-1):
        warp.append(warp[-1]+sum(dist(p[i], p[i+1]) for p in rows)/(24*len(rows)))
    weft = [0.]
    for lower, upper in zip(rows, rows[1:]):
        weft.append(weft[-1]+sum(dist(a, b) for a, b in zip(lower, upper))/(24*len(lower)))
    uv_map.append((len(m.faces), warp, weft))
    m.loft(cloth, rows)
    # Chiudere con quadrilateri anche dove l'orlo cambia profondità ad ogni piega.
    caps = m.faces[-2:]
    del m.faces[-2:], m.surface[-2:]
    for ring in caps:
        for i in range(len(us)-1):
            m.face((ring[i], ring[i+1], ring[-2-i], ring[-1-i]), cloth)

    if leading:
        # Profilo cucito all'interno del canale sul lato di manovra e all'orlo zavorrato.
        # I vertici sono gli stessi della faldatura per non staccare il cordone nelle gole.
        k = 3 if leading > 0 else len(us)-4
        m.tube(cloth, [(row[k][0], row[k][1]-.041, row[k][2], .195)
                       for row in rows], 6)
        hemline = rows[4][:len(us)]
        m.loft(cloth, [[(x, y-.071+.165*cos(j*tau/6), z+.165*sin(j*tau/6))
                        for j in range(6)] for x, y, z in hemline])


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
        # Due guide rigide e una linguetta appoggiata sulla testa del telo.
        m.rod(track, (u, y, top+4.6), (u, y, top+2.54), .76, 8)
        m.rod(track, (u, y, top+2.86), (u, v+.4, h+.11), .79, 7)
        m.box(track, (u, v+.39, h-.68), (2.76, 1.85, 3.1), .51, steps=1)


def drop(m, uv_map, side):
    """L'orlo appesantito mantiene il piombo delle pieghe, più morbide a terra."""
    width, length = 229, 760

    def fold(u, t):
        k = u if side > 0 else 1-u
        loose = 1-t
        # La fettuccia cucita sotto il binario raccoglie la testa. La stessa piega
        # si allarga scendendo, con un leggero scarto fra l'onda esterna e la gola.
        lead = exp(-k*17)
        toe = exp(-t*18)
        crown = exp(-loose*8.6)
        phase = 8.46*k+.117*sin(16*k+side*.64)+.056*sin(37*k+side*.37)
        phase += loose*(.185*sin(9*k+2.7*t)+.079*cos(22*k+4*t+side))
        phase += .037*sin(21*k+9*t+side)*sin(t*tau*.5)
        a = tau*phase
        fullness = 1+.106*cos(15*k+2*t)+.083*sin(8*t+23*k+side)
        x = 592+width*k+loose*(3.25*sin(8*k+1.6*t+side)+2.4*cos(2*t+side))
        x += (.79+.24*crown)*sin(2*a+.25)+.49*sin(a)
        # Dorso ampio, ritorno più chiuso. L'orlo anteriore è girato sul rovescio.
        angle = a+.21*sin(a+.45)+.11*sin(12*k+3*t+side)
        y = -42+fullness*((15.72-1.5*crown)*cos(angle)-1.9*cos(2*angle+.24))
        y += (1.35+1.96*crown)*sin(3*a+.37)+.79*sin(11*k+4*t)*cos(2*a)
        y += loose*(3.3*sin(10*k+6*t+side)+1.4*cos(18*k-11*t))
        y += 3.24*toe*sin(21*k+side+14*t)-4.5*lead
        y += 1.62*toe*sin(2*a-35*t+.47)+1.28*crown*sin(3*a+17*t)
        z = 1.19+length*t+(.54*sin(a+.35)+.28*sin(27*k+side)+.18*cos(2*a))*loose**8
        z -= 1.4*sin(a)**2*t**5
        return side*x, y, z

    panels(m, uv_map, fold, width, length, 165, 21, side)
    rail(m, side*706.5, -42, 238, 761.12, [fold(i/17, 1) for i in range(18)])


def header(m, uv_map):
    """Fascia diritta su un binario separato, davanti ai due teli."""
    width, length = 1636, 80

    def fold(u, t):
        # Mantovana a gruppi di pieghe continue col bordo inferiore leggermente cedevole.
        wave = 41*u+.14*sin(16*u)+.094*sin(62*u)+.058*(1-t)*cos(u*77+t*4)
        a = tau*wave
        x = width*(u-.5)+.92*sin(2*a)
        y = -85+(6.94*cos(a)-1.16*cos(2*a+.28))*(1+.14*sin(55*u+2*t))
        y += .72*sin(3*a+1.7*t)+.6*sin(8*t+61*u)*(1-t)
        sag = .92*sin(31*u)+.36*cos(57*u)+.57*cos(a)
        return x, y, 686+length*t+sag*(1-t)**2

    panels(m, uv_map, fold, width, length, 533, 4)
    rail(m, 0, -85, width+7, 766, [fold(i/41, 1) for i in range(42)])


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
