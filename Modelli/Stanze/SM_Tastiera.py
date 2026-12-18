"""Tastiera senza fili ISO italiana, tasti scolpiti e comando di montaggio."""

import sys
from math import cos, radians, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import AMBER, COPPER, DARK, GOLD, PAPER, RUBBER, STEEL, TEAL
from tasti import LEFT, RIGHT, ROWS, UNIT, WHEEL, keys, uv
from terminale import CAPS, Terminal, generate


PITCH = 2.5
C, S = cos(radians(PITCH)), sin(radians(PITCH))
AXIS = (0, -S, C)
BASE = 1.159
TILT = (PITCH, 0, 0)


def point(x, y, z):
    return x, C*y-S*z, BASE+S*y+C*z


class Keyboard(Terminal):
    def __init__(self):
        super().__init__()
        self.printed = {}

    def sticker(self, first, projection):
        for i in range(first, len(self.vertices)):
            self.printed[i] = uv(*projection(*self.vertices[i]))

    def complete(self, name, limit):
        obj = super().complete(name, limit)
        mesh = obj.data
        layer = mesh.uv_layers.active.data
        for loop in mesh.loops:
            pos = self.printed.get(loop.vertex_index)
            if pos is not None:
                layer[loop.index].uv = pos
        return obj


def arc(x, y, r, quarter, steps=5):
    for j in range(steps+1):
        a = (quarter+j/steps)*tau/4
        yield x+r*cos(a), y+r*sin(a)


def round_rect(w, d, r, steps=5):
    for i, (sx, sy) in enumerate(((1,1), (-1,1), (-1,-1), (1,-1))):
        yield from arc(sx*(w-r), sy*(d-r), r, i, steps)


def return_shape(w, d, r, inset):
    """Le due file condividono un solo stampo con la rientranza accanto a ù."""
    yield from arc(w-r, d-r, r, 0)
    yield from arc(-w+r, d-r, r, 1)
    yield from arc(-w+r, inset+r, r, 2)
    inner = -w+UNIT*.25
    yield from reversed(list(arc(inner-.114, inset-.114, .114, 0)))
    yield from arc(inner+r, -d+r, r, 2)
    yield from arc(w-r, -d+r, r, 3)


def cap(m, x, y, row, units, text, base):
    is_return = text == "Invio"
    space = text == "spazio"
    width = units*UNIT/2
    depth = UNIT if is_return else UNIT/2
    # Fila numerica e barra hanno un angolo proprio. La sommità si scava
    # nel mezzo sulla normale del tasto. La barra ha invece dorso convesso.
    slope = 0 if is_return else (.076, .042, .014, -.013, -.056, -.076)[row]
    top = (1.092, 1.095, 1.056, 1.069, 1.093, 1.113)[row]
    if is_return:
        top = 1.073
    if space:
        top = 1.041
    rings = []
    for gap, radius, h, k in ((.086,.164,.361,0), (.062,.176,.385,0),
                              (.065,.177,.462,.03), (.189,.23,top-.115,.88),
                              (.224,.221,top-.049,.96), (.266,.175,top-.012,1),
                              (.317,.137,top,1)):
        w, d = width-gap, depth-gap
        outline = list(return_shape(w,d,radius,gap) if is_return else round_rect(w,d,radius))
        rings.append([point(x+u,y+v,h+slope*v*k) for u, v in outline])
    cx, cy = (.167, .484) if is_return else (0.,0.)
    for scale in (.874,.683,.471,.255,.111):
        h = top+(.081 if space else -.086)*(1-scale**2)
        pts = [(cx+scale*(u-cx),cy+scale*(v-cy)) for u, v in outline]
        rings.append([point(x+u,y+v,h+slope*v) for u, v in pts])
    start = len(m.vertices)
    m.loft(CAPS, rings)
    m.surface[-2] = (RUBBER, False)
    m.surface[-1] = (CAPS, True)
    m.sticker(start, lambda a,b,c: (a, b*C+(c-BASE)*S))
    if text in ("F", "J"):
        # Il rilievo si afferra sul labbro anteriore della conca.
        m.tube(PAPER,[(*point(x+u,y-.497,top-.034),r)
                      for u,r in ((-.267,.012),(-.239,.041),(.239,.041),(.267,.012))],10)
    # Sedi e steli. Sotto i copritasti larghi si vedono anche gli stabilizzatori.
    m.box(DARK, point(x,y,.294), (1.424,1.395,.281), .126, .053, 2, TILT)
    if units >= 2 or is_return:
        for side in (-1,1):
            u,v = (x+.126,y+side*.988) if is_return else (x+side*(4.97 if space else 1.196),y)
            m.box(RUBBER, point(u,v,.314), (.648,.744,.246), .126, .054, 2, TILT)
            m.rod(STEEL,point(u-.209,v-.24,.254),point(u+.209,v-.24,.254),.049,8)


def chassis(m):
    # La metà inferiore è un cuneo. Lo spessore dei due piedi rimane identico.
    shell = []
    for w,d,r,z,tilted in ((17.78,5.91,.612,.134,False), (17.903,6.033,.735,.174,False),
                           (18.178,6.308,.819,.372,False), (18.205,6.335,.821,.437,False),
                           (18.205,6.335,.821,-.276,True), (18.139,6.269,.755,-.224,True)):
        shell.append([(a,b,BASE+b*S/C+z/C if tilted else z)
                      for a,b in round_rect(w,d,r,10)])
    m.loft(DARK, shell)
    m.box(RUBBER,point(0,0,-.191), (36.22,12.41,.138), .749,.04,9,TILT)
    m.box(GOLD,point(0,0,-.131), (36.624,12.81,.079), .831,.026,10,TILT)
    m.box(TEAL,point(0,0,.036), (36.806,13.07,.293), .868,.081,10,TILT)
    m.box(RUBBER,point(0,0,.168), (35.56,12.36,.104), .503,.044,8,TILT)
    # Finestra fresata. Il bordo lascia libero il fondo della matrice.
    rim = ((18.391,6.526,.873,.131), (18.41,6.55045,.885,.199),
           (18.41,6.55045,.885,.361), (18.386,6.512,.861,.407),
           (18.329,6.455,.804,.441), (18.29,6.416,.765,.449),
           (17.763,6.138,.444,.449), (17.683,6.058,.364,.396),
           (17.671,6.046,.352,.344), (17.671,6.046,.352,.131))
    walls = [[point(u,v,z) for u,v in round_rect(w,d,r,12)] for w,d,r,z in rim]
    start = len(m.faces)
    m.loft(TEAL, walls, closed=True)
    for k in range(len(rim)):
        for edge in range(len(walls[0])):
            m.surface[start+k*len(walls[0])+edge] = (GOLD if k == 4 else TEAL,k not in (5,9))
    def rail(x,y,w,d):
        m.box(TEAL,point(x,y,.307),(w,d,.279),.102,.04,3,TILT)
    rail(LEFT+15.19*UNIT,0,.537,12.22)
    rail(-3.167,3.81,29.194,.377)
    rail(RIGHT+1.5*UNIT,3.81,6.079,.377)
    rail(LEFT+1.2*UNIT,5.044,.631,2.118)
    for i in (5.55,9.85):
        rail(LEFT+i*UNIT,5.044,.429,2.118)
    for j in (.5, 2.5):
        rail(RIGHT+j*UNIT,-3.08,1.79,1.82)
    # Il bordo posteriore rientra sotto la presa. Rimane uno spazio reale
    # fra i cursori sporgenti e il limite della collisione originale.
    for p in m.vertices:
        if p[1] > 6.12:
            p[1] = 6.12+.48*(p[1]-6.12)


def dial(m):
    """Manopola di ricerca con zigrinatura in rilievo."""
    x,y = WHEEL, ROWS[5]
    m.collar(DARK,point(x,y,.365),AXIS,.978,.846,.219,72)
    m.collar(GOLD,point(x,y,.482),AXIS,.969,.883,.046,72)
    m.rod(RUBBER,point(x,y,.2),point(x,y,.611),.807,64)
    # La diagonale di ogni quadrilatero unisce i due punti bassi. Ciascun
    # picco ora ha quattro faccette, fra loro si leggono i tagli incrociati.
    sides = 88
    rings = []
    for j in range(10):
        ring = []
        for i in range(sides):
            a = i*tau/sides
            r = .819 if (i+j)%2 and j not in (0,9) else .772
            ring.append(point(x+r*cos(a), y+r*sin(a), .513+.054*j))
        rings.append(ring)
    first = len(m.faces)
    m.loft(GOLD,rings,False)
    for k in range(sides*9):
        a,b,c,d = m.faces[first+k]
        if (k+k//sides)%2:
            a,b,c,d = b,c,d,a
        m.faces[first+k] = (a,b,c)
        m.face((a,c,d),GOLD)
    m.tube(GOLD,[(*point(x,y,z),r) for z,r in
                 ((.986,.748),(1.017,.789),(1.063,.786),(1.113,.74),(1.13,.685))],64)
    m.rod(DARK,point(x,y,1.123),point(x,y,1.144),.644,64)
    m.collar(STEEL,point(x,y,1.147),AXIS,.58,.561,.017,64)
    m.rod(TEAL,point(x,y,1.137),point(x,y,1.157),.538,64)
    m.rod(PAPER,point(x-.099,y+.218,1.158),point(x-.211,y+.439,1.158),.047,12)
    for j in range(13):
        a = (j-6)*.398
        m.rod(PAPER,point(x+.926*sin(a),y+.926*cos(a),.499),
              point(x+.926*sin(a),y+.926*cos(a),.522), .031 if j%3 else .042,8)


def indicators(m):
    x,y = RIGHT+1.5*UNIT, ROWS[2]
    m.box(TEAL,point(x,y,.309),(6.13,1.841,.27),.196,.06,4,TILT)
    m.box(GOLD,point(x,y,.439),(5.49,1.416,.137),.278,.056,6,TILT)
    start = len(m.vertices)
    m.box(CAPS,point(x,y,.503),(5.29,1.263,.084),.235,.032,5,TILT)
    m.sticker(start, lambda a,b,c: (a, b*C+(c-BASE)*S))
    for j in range(3):
        p = x+1.128+j*.505
        m.collar(STEEL,point(p,y+.174,.561),AXIS,.149,.112,.053,16)
        m.tube(AMBER if j==0 else TEAL,[(*point(p,y+.174,z),r) for z,r in
                                       ((.522,.116),(.573,.112),(.604,.081),(.615,.046))],16)


def socket(m):
    # I due selettori e la presa guardano il monitor. L'asse X si inverte
    # quando si legge dal retro, la scritta rimane rivolta verso l'alto.
    start = len(m.vertices)
    x0 = -12.64
    rear = (90,0,180)
    m.box(GOLD,(x0,6.454,1.21),(6.81,1.343,.195),.274,.035,6,rear)
    first = len(m.vertices)
    m.box(CAPS,(x0,6.543,1.21),(6.661,1.202,.09),.26,.036,5,rear)
    m.sticker(first,lambda a,b,c: (x0-a,7.813+c-1.21))
    for x,shift in ((x0+2.172,.475),(x0,.38)):
        m.box(RUBBER,(x,6.598,1.071),(1.538,.484,.063),.183,.027,4,rear)
        m.box(DARK,(x+shift,6.661,1.071),(.663,.407,.162),.116,.065,4,rear)
        for i in (-1,0,1):
            m.box(STEEL,(x+shift+i*.131,6.745,1.071),(.056,.297,.036),.023,.011,2,rear)
    x = x0-2.124
    m.box(RUBBER,(x,6.595,1.071),(1.277,.594,.095),.276,.028,5,rear)
    # Le quattro sezioni chiudono la parete del connettore, lasciando
    # in vista la linguetta e i contatti dorati nel vano.
    m.loft(STEEL,[[(x+u,y,1.071-v) for u,v in round_rect(w,d,r,8)]
                  for w,d,r,y in ((.52,.211,.201,6.635),(.52,.211,.201,6.708),
                                  (.477,.17,.16,6.708),(.477,.17,.16,6.635))],closed=True)
    m.box(DARK,(x,6.661,1.071),(.712,.092,.084),.039,.021,4,rear)
    for i in range(12):
        m.box(GOLD,(x+(i-5.5)*.05,6.672,1.119),(.029,.044,.014))
    for p in m.vertices[start:]:
        p[1] -= .203


def underside(m):
    for sign in (-1,1):
        for side in (-1,1):
            x,y = side*13.9,sign*5.12
            m.box(GOLD,(x,y,.121),(4.85,1.16,.093),.509,.033,6)
            m.box(RUBBER,(x,y,.067),(4.61,.995,.134),.465,.056,7)
            for i in range(-9,10):
                m.box(DARK,(x+i*.204,y,.005),(.074,.686,.009),.033,steps=2)
        for row in (-1,1):
            # Teste delle viti incassate sul fondo.
            for x in (sign*16.981,sign*8.46):
                y = row*4.77
                m.rod(RUBBER,(x,y,.157),(x,y,.101),.27,24)
                m.tube(STEEL,[(x,y,h,r) for h,r in
                              ((.119,.21),(.089,.218),(.065,.179))],24)
                m.rod(DARK,(x,y,.074),(x,y,.061),.112,6)
        for j in range(8):
            m.box(RUBBER,(sign*(10.42+j*.531),0,.136),(.244,2.03,.076),.119,.035,5)
    m.box(TEAL,(0,.07,.131),(17.4,6.193,.089),.598,.038,6)
    m.box(DARK,(0,.07,.105),(17.08,5.886,.086),.521,.038,6)
    m.box(GOLD,(0,0,.073),(15.14,2.465,.072),.278,.024,6)
    first = len(m.vertices)
    m.box(CAPS,(0,0,.047),(14.937,2.266,.069),.226,.022,6)
    m.sticker(first, lambda x,y,z: (x,-7.89-y))
    for side in (-1,1):
        m.box(RUBBER,(side*7.85,-1.92,.067),(.782,.461,.057),.203,steps=5)
        m.box(TEAL,(side*7.85,-1.92,.035),(.499,.362,.06),.124,.024,4)
        for i in (-1,0,1):
            m.box(DARK,(side*7.85+.129*i,-1.92,.006),(.053,.21,.011),.023,steps=2)
    for i in range(4):
        m.box(STEEL,(0,1.796+i*.195,.065),(2.81,.107,.079),.044,.023,4)


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder, "keys")
    m = Keyboard()
    chassis(m)
    for button in keys():
        cap(m,*button)
    dial(m)
    indicators(m)
    socket(m)
    underside(m)
    m.collision((0,0,1.3),(36.82,13.12,2.6))
    return m.complete(name,330000)


if __name__ == "__main__":
    export_model(__file__,build,with_textures=True)
