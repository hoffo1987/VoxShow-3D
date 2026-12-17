"""Banco dell'accoglienza con registro, campanello e biglietti. Quote in cm."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


WOOD, DARK, BRASS = "MI_Noce", "MI_Metallo", "MI_Ottone"
STONE, PAPER, TEAL, RED = "MI_Ceramica", "MI_Avorio", "MI_Smalto", "MI_Argilla"
CORNERS = ((74, 13.5), (-74, 13.5), (-74, -13.5), (74, -13.5))
TOP = 104.


def rim(z, radius, steps=12):
    return [(x+radius*cos(a), y+radius*sin(a), z)
            for i, (x, y) in enumerate(CORNERS)
            for a in ((i+j/steps)*pi/2 for j in range(steps+1))]


def flutes():
    # Una doga ogni 4,1 cm circa. Il passo cambia di poco sui fianchi per
    # portare sempre un giunto all'inizio e alla fine del quarto di cerchio.
    section = ((0, 17.76), (.07, 17.89), (.18, 18.52),
               (.5, 18.85), (.82, 18.52), (.93, 17.89))
    for i, (x, y) in enumerate(CORNERS):
        for j in range(7):
            for d, r in section:
                a = (i+(j+d)/7)*pi/2
                yield x+r*cos(a), y+r*sin(a), cos(a), sin(a)
        if i == 0:
            # Dietro il piano, il ritmo delle doghe si interrompe alle due
            # spallette. La cassa retrocede per ospitare sportelli e cassetti.
            for u, v in ((74,31.26), (73.75,28.42), (-73.75,28.42)):
                yield u, v, 0, 1
            continue
        end_x, end_y = CORNERS[(i+1) % 4]
        count = 36 if y == end_y else 6
        angle = (i+1)*pi/2
        for j in range(count):
            for d, r in section:
                t = (j+d)/count
                yield x+(end_x-x)*t+r*cos(angle), y+(end_y-y)*t+r*sin(angle), cos(angle), sin(angle)


def cabinet(m):
    def band(slot, *profile):
        m.loft(slot, [rim(*p) for p in profile])

    # Battuta arretrata per i piedi e due fasce tornite a protezione delle doghe.
    band(DARK, (0, 13.7), (.75, 14.1), (9.1, 14.1))
    band(BRASS, (1.72, 14), (2, 14.38), (8.53, 14.38), (8.71, 14))
    band(WOOD, (8.8, 14), (9.42, 17.97), (9.98, 18.78), (10.7, 19.08),
         (12.52, 19.08), (12.78, 18.87))
    band(BRASS, (12.7, 18.86), (12.94, 19.14), (13.47, 19.14), (13.73, 18.91))
    # Dorso e labbri sono chiusi. Le scanalature sono nel profilo e producono
    # vere ombre radenti anche sulla curva all'estremità del banco.
    edge = list(flutes())
    start = len(m.faces)
    m.loft(WOOD, [[(x-d*nx, y-d*ny, z) for x, y, nx, ny in edge]
                  for z, d in ((13.5, 0), (93.9, 0), (93.9, .7), (13.5, .7))], closed=True)
    band(BRASS, (93.67, 18.92), (93.9, 19.14), (94.62, 19.14), (94.85, 18.92))
    band(WOOD, (94.8, 18.95), (95.11, 19.13), (96.37, 19.13),
         (97.05, 18.82), (97.44, 17.83), (98.91, 17.83))
    band(BRASS, (98.28, 17.8), (98.61, 20.83), (99.25, 21), (99.53, 20.84))
    # Raccordo del bordo sotto il piano. I centri degli archi coincidono
    # con quelli del mobile anche nel tratto a sbalzo.
    band(STONE, (99.42, 20.74), (99.58, 21.64), (99.86, 22.35),
         (100.32, 22.79), (100.98, 23), (103.39, 23), (103.8, 22.8), (TOP, 22.39))
    # Bordo riportato in due gole e filetto sotto la pietra.
    for z, outer, h in ((2.67,14.4,.21),(7.91,14.4,.16),(95.72,19.16,.22)):
        band(DARK, (z,outer-.16), (z+.04,outer), (z+h,outer), (z+h+.04,outer-.16))
    band(BRASS, (97.69,17.81),(97.76,18.05),(98.12,18.05),(98.2,17.81))
    return start, len(edge)


def cupboards(m):
    # Le ante in noce lasciano una fuga perimetrale sulla cassa rientrante.
    uprights = []

    def face(slot, x, y, z, width, height, depth, bevel=0):
        m.box(slot, (x,y,z), (width,height,depth), bevel,
              min(depth*.38,bevel*.6), steps=2, rotation=(90,0,0))
        if slot == WOOD and height > width:
            uprights.extend((len(m.faces)-2, len(m.faces)-1))

    def pull(x, z):
        # Due borchie fissano il ponte ricurvo della maniglia.
        for sign in (-1, 1):
            u = x+sign*7.5
            m.rod(DARK, (u,31.92,z), (u,32.24,z), 1.59, 16)
            m.tube(BRASS, [(u,y,z,r) for y,r in
                          ((32.21,1.48),(32.53,1.48),(32.91,.89),(33.75,.71))], 16)
        m.tube(BRASS, [(x+dx,y,z,.71) for dx,y in
                      ((-7.5,33.5),(-7.49,34.2),(-7.13,34.95),(-6.34,35.28),
                       (6.34,35.28),(7.13,34.95),(7.49,34.2),(7.5,33.5))], 16)
        m.rod(WOOD, (x-4.82,35.28,z), (x+4.82,35.28,z), .86, 16)

    face(DARK, 0,28.64,53.7,147.44,79.8,.72)
    for x in (-49.2,49.2):
        face(WOOD, x,30.46,53.7,47.78,78.92,3.12,.63)
        # Traverse a vena orizzontale e pannello incassato fra i montanti.
        for s in (-1,1):
            face(WOOD, x+s*21.4,32.31,53.7,4.6,78.71,.69,.21)
            face(WOOD, x,32.31,53.7+s*36.76,37.94,5.19,.69,.21)
            face(BRASS, x+s*18.62,32.09,53.7,.26,67.18,.22)
            face(BRASS, x,32.09,53.7+s*33.46,36.98,.26,.22)
        pull(x,77.3)
        m.rod(BRASS, (x,31.97,70.2), (x,32.48,70.2), 1.42, 18)
        m.rod(DARK, (x,32.46,70.2), (x,32.56,70.2), .97, 16)
        face(BRASS, x,32.59,70.2,.26,1.25,.12)
    for i, z in enumerate((27.18,53.7,80.22)):
        face(WOOD, 0,30.46,z,49.16,25.86,3.12,.76)
        pull(0,z+4.6)
        face(BRASS, 0,32.28,z-4.46,12.7,4.54,.6,.54)
        face(PAPER, 0,32.6,z-4.46,10.12,2.95,.13)
        for k in range(i+1):
            face(TEAL, (k-i/2)*1.51,32.68,z-4.46,.75,1.89,.12)
        for u in (-5.71,5.71):
            m.rod(DARK,(u,32.52,z-4.46),(u,32.72,z-4.46),.32,10)
            face(BRASS,u,32.73,z-4.46,.43,.09,.08)
    return uprights


def place(m, first, center, tilt=0, yaw=0):
    rotation = Euler((tilt*pi/180, 0, yaw*pi/180)).to_matrix()
    m.vertices[first:] = [Vector(center) + rotation @ p for p in m.vertices[first:]]


def signature(m, sign, y, index):
    # Inchiostro a tratto continuo, con un'iniziale alta che si abbassa
    # nelle ultime lettere. Le due facciate hanno mani diverse.
    phase = index*2.7 + sign*.44
    length = 6.12+1.18*sin(phase)
    line = []
    for k in range(25):
        t = k/24
        x = sign*13.02 + (t-.5)*length
        z = (.76-.44*t)*sin(t*(15+index%4*3)+phase) + .21*sin(12*t+phase)
        line.append((x+.21*z, y+z, 2.163, .061))
    m.tube(TEAL,line,6)
    if index % 3:
        m.tube(DARK, [(x,y+v,2.167,.048) for x,v in
                      ((sign*13-2.53,-.94),(sign*13-.3,-.87),(sign*13+2.85,-.68))], 5)


def register_book(m):
    first = len(m.vertices)
    m.box(TEAL, (0, 0, .28), (47, 32, .56), 1.21, .18, 4)
    m.rod(TEAL, (0, -15.62, 1.02), (0, 15.62, 1.02), .92, 24)
    # Le pagine si alzano ai lati della legatura. Le righe di stampa
    # iniziano dopo la curva e restano aderenti alla carta.
    for sign in (-1, 1):
        profile = [(sign*x, h) for x, h in ((.22, 1.94), (.8, 2.19), (1.59, 2.34),
                                           (2.37, 2.31), (4.11, 2.14), (22.52, 2.14))]
        m.loft(PAPER, [[(x, -15.31, .54), (x, 15.31, .54), (x, 15.31, h), (x, -15.31, h)]
                       for x, h in sorted(profile)])
        # Fascicoli sfalsati e angolari sottili ribattuti sulla copertina.
        for i, h in enumerate((.76,1.02,1.41,1.81)):
            m.box(PAPER, (sign*12.01,0,h), (21.44,30.81+.08*(i%2),.145), .46, .06)
        for side in (-1,1):
            m.box(BRASS,(22.77*sign,14.08*side,.56),(1.43,3.6,.18),.33,.06)
            m.box(BRASS,(21*sign,15.62*side,.54),(3.51,.64,.19),.23,.06)
            m.rod(DARK,(23.04*sign,14.47*side,.63),(23.04*sign,14.47*side,.72),.14,10)
        m.box(RED, (13.19*sign, 12.59, 2.17), (17.43, .52, .08))
        for x in (8, 17.84):
            m.box(RED, (x*sign, -.79, 2.17), (.095, 25.76, .07))
        for j in range(9):
            y = 11.84-3.18*j
            m.box(DARK, (13.19*sign, y, 2.16), (17.43, .078, .06))
            if j < (7 if sign < 0 else 3):
                m.rod(TEAL, (6.2*sign, y-1.6, 2.12), (6.2*sign, y-1.6, 2.2), .58, 10)
                signature(m,sign,y-1.6,j)
                for k in range((j+2)%4+1):
                    m.box(DARK, ((18.7+k*.74)*sign,y-1.57,2.162), (.32,.95-.19*(k%2),.07))
    for i in range(3):
        m.box((RED, TEAL, BRASS)[i], (23.14, 8-i*5, 1.8-.3*i), (2.6, 3.4, .14), .41)
    # Il segnalibro lascia il taglio del libro e si adagia sul piano.
    m.loft(RED, [[(x,y,h+d) for x,d in ((-4.47,0),(-3.17,0),(-3.17,.085),(-4.47,.085))]
                  for y,h in ((-14.8,.82),(-15.53,.81),(-15.94,.73),(-16.34,.4),
                              (-16.63,.11),(-16.98,.01),(-18.91,0))])
    place(m, first, (1, -8, TOP), yaw=-8)

    # Due ghiere dello stesso diametro tengono la penna sul piano.
    first = len(m.vertices)
    def turn(slot, profile):
        m.tube(slot, [(0, y, .663, r) for y, r in profile], 24)
    turn(TEAL, [(-7.56,.33),(-7.34,.49),(-5.77,.57),(2.21,.6),(2.32,.56)])
    turn(BRASS, [(-7.78,.16),(-7.66,.35),(-7.48,.41)])
    turn(DARK, [(2.28,.6),(2.62,.63),(6.96,.63),(7.46,.55),(7.62,.41)])
    for y in (-5.82, 2.51):
        turn(BRASS, [(y-.28,.54),(y-.21,.66),(y+.21,.66),(y+.28,.57)])
        turn(DARK, [(y-.05,.663),(y+.05,.663)])
    turn(BRASS, [(6.83,.64),(7.04,.64)])
    m.tube(BRASS, [(0, y, z, r) for y, z, r in ((3.42,1.29,.135),(3.42,1.42,.155),
                 (3.61,1.53,.105),(6.71,1.53,.105),(6.92,1.43,.14),(6.92,1.19,.14))], 10)
    place(m, first, (30, -12, TOP), yaw=-16)


def bell(m):
    # Il battente è separato dalla calotta da una boccola scura.
    def turn(slot, profile, n=32):
        m.tube(slot, [(58, -14, TOP+z, r) for z, r in profile], n)

    turn(DARK, [(0, 7.3), (.33, 7.78), (.92, 7.78), (1.38, 7.21),
                (1.65, 6.85), (1.88, 5.84), (2.21, 4.93)])
    turn(BRASS, [(.88, 7.76), (1, 7.83), (1.25, 7.64), (1.29, 7.2)])
    # La corona risvolta verso l'interno. La fessura sul piedistallo
    # rimane davvero aperta e si vede il perno del martelletto.
    turn(DARK, [(2.13,3.8),(2.32,2.38),(3.1,2.38)])
    turn(BRASS, [(3.01,1.53),(3.29,1.36),(3.76,1.14),(7.41,1.14)], 24)
    turn(DARK, [(7.26,.72),(8.11,.72)], 20)
    shell = ((2.34,6.42),(2.35,6.71),(2.51,6.85),(2.69,6.8),(2.91,6.51),
             (3.77,6),(5.28,5.48),(6.35,4.8),(7.16,3.72),(7.61,2.37),
             (7.73,1.1),(7.71,.89),(7.3,.89),(7.24,2.32),(6.73,3.61),
             (5.66,4.93),(3.63,5.71),(2.83,6.07))
    m.loft(BRASS, [[(58+r*cos(i*tau/64),-14+r*sin(i*tau/64),TOP+z)
                    for i in range(64)] for z,r in shell], closed=True)
    turn(DARK, [(7.66,1.27),(7.93,1.35),(8.11,.96)], 32)
    turn(BRASS, [(8,.54),(9.41,.54),(9.66,.82),(10,1.45),(10.22,1.67),
                 (10.56,1.67),(10.82,1.36),(10.89,.94)], 40)
    turn(TEAL, [(10.84,1.02),(10.95,.94),(11.03,.39)], 32)
    for i in range(32):
        a = tau*i/32
        x,y = 58+1.663*cos(a), -14+1.663*sin(a)
        m.rod(BRASS,(x,y,TOP+10.25),(x,y,TOP+10.53),.046,6)
    for i in range(8):
        a = tau*i/8
        x,y = 58+6.32*cos(a), -14+6.32*sin(a)
        m.rod(BRASS,(x,y,TOP+1.68),(x,y,TOP+1.92),.28,12)
        m.box(DARK,(x,y,TOP+1.92),(.42,.075,.05),rotation=(0,0,i*37))


def cassette(m):
    # Prova su nastro lasciata alla reception. Due bobine con quantità
    # diverse di nastro, mozzi dentati e riferimenti per il trascinamento.
    start = len(m.vertices)
    m.box(DARK,(0,0,.68),(13.24,8.48,1.36),.47,.14,4)
    m.box(TEAL,(0,.6,1.36),(12.48,6.29,.17),.47,.063)
    m.box(PAPER,(0,.6,1.45),(12.04,5.89,.065),.21)
    m.box(RED,(0,2.61,1.493),(11.81,1.25,.079),.18)
    for i in range(11):
        h = (.28,.4,.61,.9,.57,.21,.38,.72,.69,.41,.19)[i]
        m.box(PAPER,(-4.98+i*.42,2.61,1.551),(.19,h,.064))
    for i in range(3):
        m.box(DARK,(3.86+i*.48,2.61,1.55),(.19,.62,.052))
    m.box(DARK,(0,.11,1.49),(9.14,3.15,.12),1.52)
    m.box(TEAL,(0,.11,1.55),(3.68,1.88,.085),.24)
    for x in range(-3,4):
        m.box(PAPER,(x*.4,.66,1.6),(.07,.58 if x%3 else .89,.06))
    for sign, radius in ((-1,1.43),(1,1.16)):
        x = sign*2.94
        m.rod(WOOD,(x,.11,1.52),(x,.11,1.635),radius,36)
        m.collar(PAPER,(x,.11,1.68),(0,0,1),1.02,.68,.14,32)
        m.rod(DARK,(x,.11,1.6),(x,.11,1.66),.72,22)
        for k in range(6):
            a = tau*k/6+sign*.17
            m.box(PAPER,(x+.589*cos(a),.11+.589*sin(a),1.7),(.32,.23,.123),
                  .073,rotation=(0,0,a*360/tau))
    # Testina, fori di allineamento e quattro viti in battuta.
    m.box(DARK,(0,-3.49,1.39),(9.9,1.4,.33),.32,.08)
    for x in (-3.82,-2.14,2.14,3.82):
        m.collar(BRASS,(x,-3.51,1.574),(0,0,1),.29,.165,.086,14)
    for x in (-6.14,6.14):
        for y in (-3.78,3.78):
            m.rod(BRASS,(x,y,1.31),(x,y,1.5),.229,14)
            m.box(DARK,(x,y,1.51),(.36,.085,.043),rotation=(0,0,x*11+y))
    place(m,start,(-36.5,-14.5,TOP),yaw=14)


def tickets(m):
    # Tre mazzetti appoggiati allo schienale, talloncino forato e bobina.
    m.box(WOOD, (48, 15, TOP+1), (42, 15, 2), 1.1, .26)
    m.box(WOOD, (48, 15.58, TOP+5), (41, 1.77, 8.6), .6, .17, rotation=(-19, 0, 0))
    m.box(BRASS, (48, 9.18, TOP+2.7), (41.3, 1.86, 2.26), .78, .24)
    for i, slot in enumerate((TEAL, RED, TEAL)):
        first = len(m.vertices)
        m.box(PAPER, (0, 0, 0), (11.54, 14.2, 3.6), .46, .14)
        m.box(slot, (0, 4.88, 1.83), (11.54, 2.44, .1))
        m.box(slot, (0, -3.72, 1.83), (10.36, .35, .1))
        m.rod(slot, (0, .53, 1.79), (0, .53, 1.91), 2.55, 24)
        for j in range(5):
            a = tau*j/5
            x, y = 1.51*sin(a), .53+1.51*cos(a)
            m.rod(PAPER, (x, y, 1.89), (x, y, 1.97), .68, 10)
        for j in range(-4, 5):
            m.box(slot, (1.19*j, -4.74, 1.83), (.66, .18, .1))
        # Le tre mazzette toccano il ripiano anche dopo la rotazione
        # della carta. Si misura lo spigolo raccordato, non il volume di ingombro.
        for j in range(5):
            m.box(PAPER, (0,0,-1.34+.59*j),(11.61,14.23,.085),.45)
        place(m, first, (35+13*i,14.12,0), tilt=71)
        stack = m.vertices[first:]
        lift = TOP+2-min(p.z for p in stack)
        for p in stack:
            p[2] += lift
        # L'ultimo foglio poggia sul legno inclinato anche al variare dello smusso.
        a = 19*pi/180
        back = max((p[1]-15.58)*cos(a)-(p[2]-TOP-5)*sin(a) for p in stack)
        for p in stack:
            p[1] += (-1.77/2-back)/cos(a)


def build(name):
    m = Model()
    first, count = cabinet(m)
    register_book(m)
    uprights = cupboards(m)
    cassette(m)
    bell(m)
    tickets(m)

    # Due convessi seguono i raccordi, senza angoli invisibili alla quota
    # delle ginocchia. Gli oggetti sul banco restano scenografici.
    for index, profile in enumerate((((0, 14), (10, 19), (98.8, 19)), ((98.8, 22.8), (TOP, 22.8)))):
        hull = Model()
        hull.loft(WOOD, [rim(z, r, 5) for z, r in profile])
        hull.finish(f"UCX_{name}_{index:02}", 160).data.materials.clear()

    obj = m.finish(name, 40000)
    # La venatura corre verticalmente sulle doghe, senza ripartire agli
    # angoli. Sviluppo della circonferenza sul secondo asse della texture.
    uv = obj.data.uv_layers.active
    for index in uprights:
        face = obj.data.polygons[index]
        for corner, vert in zip(face.loop_indices, face.vertices):
            x, _, z = m.vertices[vert]
            uv.data[corner].uv = (z/100, x/100)
    v = 0.
    for face in obj.data.polygons[first:first+count]:
        i, j, k, h = face.vertices
        end = v + (m.vertices[j]-m.vertices[i]).length/100
        for corner, vert, t in zip(face.loop_indices, (i, j, k, h), (v, end, end, v)):
            uv.data[corner].uv = (m.vertices[vert].z/100, t)
        v = end
    return obj


if __name__ == "__main__":
    export_static(__file__, build)
