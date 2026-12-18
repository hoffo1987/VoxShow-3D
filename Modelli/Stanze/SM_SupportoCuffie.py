"""Supporto da tavolo per le cuffie. Quote in cm dal piano dei tre piedini.

Riferimenti di costruzione di sella, alzata e piedini
https://wooaudio.com/hps-photos/
https://mezeaudio.com/products/manta
"""

from math import atan2, cos, pi, sin, sqrt, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model
from microfonia import finish_audio, export_audio

CAST, BRASS, STEEL = "MI_Ghisa", "MI_Tornito", "MI_Cromo"
RUBBER, ENAMEL, COPPER = "MI_Gomma", "MI_SmaltoPetrolio", "MI_LaccaRame"
WOOD, IVORY = "MI_NoceLeggio", "MI_Tampografia"
UP = (0, 0, 1)


def turn(m, slot, profile, sides=80, x=0, y=0):
    """Sezione chiusa di un pezzo tornito, dal bordo esterno alla ripresa interna."""
    circle = [(cos(i*tau/sides), sin(i*tau/sides)) for i in range(sides)]
    m.loft(slot, [[(x+r*c, y+r*s, z) for c, s in circle] for z, r in profile], closed=True)


def socket(m, x, y, z, radius, side=1):
    """Cava esagonale con fondo scuro e imbocco smussato, anche sotto il basamento."""
    rings = []
    for h, r, hexagonal in ((-.32,.92,False), (-.09,1,False), (.014,.969,False),
                             (.11,.844,False), (.11,.601,False), (.06,.55,True),
                             (-.16,.55,True), (-.19,.416,False)):
        section = []
        for j in range(24):
            a = tau*j/24
            mask = cos(pi/6)/cos((j%4-2)*tau/24) if hexagonal else 1.
            section.append((x+radius*r*mask*cos(a), y+side*radius*r*mask*sin(a),
                            z+side*radius*h))
        rings.append(section)
    m.loft(STEEL, rings)
    m.surface[-1] = (RUBBER, False)
    m.surface[-50:-2] = [(CAST, False)]*24+[(RUBBER, False)]*24


def foot(m, x, y):
    # Le due labbra elastiche e la loro gola tengono la vite sollevata dal piano.
    turn(m, RUBBER, ((.025,.766),(.089,.83),(.225,.83),(.283,.788),(.312,.717),
                     (.312,.176),(.235,.176),(.205,.331),(.067,.37),(.009,.405),
                     (0,.496),(.036,.533),(.036,.596),(0,.634),(0,.713)),48,x,y)
    turn(m, CAST, ((.268,.748),(.311,.854),(.362,.854),(.407,.786),
                   (.407,.162),(.268,.162)),48,x,y)
    m.rod(BRASS, (x,y,.163), (x,y,.236), .312, 28)
    socket(m, x, y, .153, .237, -1)


def emblem(m):
    # Targa a filo nella faccia superiore, visibile fra le due imbottiture.
    y = -5.468
    turn(m, BRASS, ((2.311,1.4),(2.363,1.4),(2.388,1.376),(2.394,1.35),
                    (2.394,1.274),(2.351,1.24),(2.311,1.24)),88,0,y)
    m.rod(ENAMEL, (0,y,2.326), (0,y,2.379), 1.277, 80)
    m.collar(BRASS, (0,y,2.381), UP, 1.178, 1.148, .012, 84)
    for i, size in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
        m.box(BRASS, ((i-3)*.249,y,2.388), (.133,1.21*size,.036), .063,.013,4)


def plinth(m):
    # Il piatto si innesta su una zavorra di ghisa rientrante rispetto al bordo.
    turn(m, CAST, ((.298,7.36),(.313,7.56),(.372,7.695),(.464,7.769),
                   (.546,7.774),(.592,7.724),(.648,7.43),(.648,.485),
                   (.306,.485),(.306,2.61),(.357,2.686),(.357,5.201),
                   (.307,5.282)),160)
    turn(m, BRASS, ((.218,1.353),(.235,1.379),(.32,1.379),(.32,.43),(.218,.43)),56)
    socket(m, 0, 0, .185, .756, -1)
    for i in range(3):
        a = pi/2+i*tau/3
        foot(m, 6.379*cos(a), 6.379*sin(a))
        socket(m, 4.12*cos(a), 4.12*sin(a), .324, .262, -1)

    # Il profilo tornito accoglie il filetto in ottone sopra la gola scura.
    turn(m, WOOD, ((.549,7.711),(.565,7.961),(.637,8.118),(.762,8.258),
                   (.898,8.329),(.937,8.323),(.964,8.285),(1.041,8.285),
                   (1.092,8.382),(1.149,8.403),(1.194,8.315),(1.379,8.315),
                   (1.418,8.403),(1.632,8.403),(1.79,8.366),(1.945,8.293),
                   (2.117,8.146),(2.247,7.918),(2.301,7.738),(2.348,7.386),
                   (2.353,7.071),(2.353,1.981),(.549,1.981)),160)
    turn(m, BRASS, ((1.142,8.319),(1.159,8.375),(1.189,8.41),(1.365,8.41),
                    (1.397,8.38),(1.408,8.321)),160)
    turn(m, CAST, ((.959,8.259),(.973,8.313),(1.035,8.313),(1.054,8.265)),144)
    emblem(m)


def ferrule(m):
    # Ghiera con presa a losanghe fra i due bordi lisci.
    turn(m, CAST, ((9.679,1.005),(9.728,1.208),(9.787,1.26),(11.289,1.26),
                   (11.413,1.155),(11.524,.942),(11.524,.676),(9.679,.676)))
    for z in (9.874,11.148):
        turn(m, BRASS, ((z-.096,1.242),(z-.071,1.307),(z-.048,1.335),
                        (z+.058,1.335),(z+.083,1.286),(z+.094,1.24)))
    rings = []
    for i in range(15):
        z = 9.939+i*(1.14/14)
        row = []
        for j in range(104):
            a = tau*j/104
            r = 1.283+.062*((i+j)%2 and i not in (0,14))
            row.append((r*cos(a),r*sin(a),z))
        rings.append(row)
    first = len(m.faces)
    m.loft(BRASS, rings, False)
    # La diagonale passa fra le due punte della losanga. Le facce della
    # prima e dell'ultima costa terminano sotto le battute lisce.
    for index in range(first,len(m.faces)-2):
        a,b,c,d = m.faces[index]
        i,j = divmod(index-first,104)
        if (i+j)%2 == 0:
            a,b,c,d = b,c,d,a
        m.faces[index] = (a,b,c)
        m.face((a,c,d),BRASS)
    turn(m, RUBBER, ((11.443,1.012),(11.531,.957),(11.603,.804),
                     (11.616,.735),(11.551,.654),(11.443,.654)))


def post(m):
    turn(m, CAST, ((.621,1.966),(2.295,1.967),(2.312,2.738),(2.361,2.906),
                   (2.414,2.967),(2.481,2.967),(2.567,2.913),(2.734,2.583),
                   (2.81,2.216),(2.933,1.873),(3.102,1.589),(3.389,1.361),
                   (3.615,1.287),(3.755,1.274),(3.834,1.176),(3.834,.829),
                   (.621,.829)))
    for i in range(3):
        a = -pi/2+i*tau/3
        x, y = 2.532*cos(a), 2.532*sin(a)
        m.rod(RUBBER,(x,y,2.614),(x,y,2.778),.24,24)
        socket(m,x,y,2.783,.207)
    turn(m, BRASS, ((3.579,1.238),(3.61,1.312),(3.799,1.312),(3.847,1.252),
                    (3.862,1.135),(3.813,1.103),(3.579,1.103)))
    m.tube(ENAMEL, [(0,0,z,r) for z,r in ((3.469,1.127),(3.86,1.189),
            (4.064,1.099),(4.248,1.094),(9.526,1.094),(9.735,1.184),
            (10.02,1.126))], 80)
    for z in (4.321,9.418):
        m.collar(BRASS,(0,0,z),UP,1.103,1.065,.047,72)
    # Striscia di riscontro per l'apertura della ghiera.
    m.collar(CAST,(0,0,9.069),UP,1.109,1.074,.527,88)
    for i in range(-10,11):
        a = i*tau/56
        x,y = 1.109*sin(a),-1.109*cos(a)
        m.rod(COPPER if i==0 else IVORY,(x,y,8.876),(x,y,9.268 if i%5==0 else 9.088),.018,8)
    ferrule(m)
    m.box(COPPER,(0,-1.336,9.874),(.067,.119,.039),.028,.013,3,(90,0,0))
    m.rod(STEEL, (0,0,11.31), (0,0,30.839), .711, 72)
    # Tacche a passo di 5 mm. Il riferimento del fermo è rosso.
    for i in range(15):
        z = 11.947+i*.5
        delta = .378 if i%2==0 else .178
        m.tube(COPPER if i==0 else CAST,
               [(.713*sin(a),-.713*cos(a),z,.015)
                for a in ((j-3)*delta/3 for j in range(7))],6)
    # Il collarino si allarga sotto la sella per distribuire il peso.
    turn(m, ENAMEL, ((29.87,.851),(29.942,.973),(30.29,.973),(30.434,1.05),
                     (30.63,1.232),(30.835,1.529),(31.101,1.963),
                     (31.264,2.027),(31.38,1.951),(31.468,1.833),
                     (31.468,.691),(29.87,.691)))
    turn(m, BRASS, ((29.878,.898),(29.947,1.003),(30.164,1.003),
                    (30.219,.986),(30.236,.936),(29.878,.748)))


def arch(x):
    # Le due coste dell'archetto toccano la sella a circa 6,5 mm dall'asse.
    return 25.19+8.013*sqrt(1-(x/7.64)**2)


def cradle(m):
    # I tre pezzi condividono la curvatura. La rastrematura evita spigoli
    # contro la pelle alle estremità della sella.
    def pad(slot, half, section):
        rings = []
        for i in range(-32,33):
            t = i*pi/64
            x = half*sin(t)
            roll = max(0,abs(x)-half+.56)
            trim = .56-sqrt(max(0,.56**2-roll**2))
            bevel = max(0,abs(x)-half+.108)
            ease = .108-sqrt(max(0,.108**2-bevel**2))
            h = sum(z for _,z in section)/len(section)
            rings.append([(x, y*(1-trim/2.85), arch(x)+z+ease*(h-z)*1.95)
                          for y,z in section])
        m.loft(slot,rings)

    m.box(CAST, (0,0,31.613), (4.52,4.412,.752), .739,.26,7)
    for x in (-1.949,1.949):
        for y in (-1.802,1.802):
            m.rod(RUBBER,(x,y,31.173),(x,y,31.445),.226,24)
            socket(m,x,y,31.154,.192,-1)

    pad(ENAMEL,4.273,((-2.49,-1.356),(2.49,-1.356),(2.622,-1.323),
                      (2.721,-1.226),(2.743,-1.151),(2.743,-.811),
                      (2.689,-.731),(2.561,-.701),(-2.561,-.701),(-2.689,-.731),
                      (-2.743,-.811),(-2.743,-1.151),(-2.721,-1.226),(-2.622,-1.323)))
    pad(BRASS,4.291,((-2.652,-.955),(2.652,-.955),(2.751,-.926),(2.766,-.891),
                     (2.766,-.829),(2.729,-.791),(2.572,-.766),(-2.572,-.766),
                     (-2.729,-.791),(-2.766,-.829),(-2.766,-.891),(-2.751,-.926)))
    pad(RUBBER,4.334,((-2.594,-.801),(2.594,-.801),(2.708,-.745),
                      (2.792,-.665),(2.822,-.581),(2.816,-.369),
                      (2.774,-.226),(2.712,-.152),(2.602,-.093),(2.33,-.039),
                      (1.934,-.012),(1.2,-.004),(0,0),(-1.2,-.004),
                      (-1.934,-.012),(-2.33,-.039),(-2.602,-.093),
                      (-2.712,-.152),(-2.774,-.226),(-2.816,-.369),
                      (-2.822,-.581),(-2.792,-.665),(-2.708,-.745)))
    for sign in (-1,1):
        m.tube(CAST, [(x,sign*2.801,arch(x)-.626,.046)
                      for x in ((j-36)*.108 for j in range(73))], 10)
        # Ogni punto di filo entra nella piega della pelle alle due estremità.
        for j in range(-11,11):
            path = []
            for t,depth in ((.126,2.77),(.23,2.821),(.417,2.827),(.696,2.821),(.807,2.771)):
                x = (j+t)*.345
                path.append((x,sign*depth,arch(x)-.432,.027))
            m.tube(IVORY,path,8)
        # La stessa cucitura attraversa i fianchi ripiegati sotto la sella.
        h = arch(4.334)
        for j in range(-6,6):
            path = []
            for t,depth in ((.126,4.291),(.23,4.331),(.417,4.338),
                            (.696,4.331),(.807,4.291)):
                path.append((sign*depth,(j+t)*.345,h-.413,.027))
            m.tube(IVORY,path,8)
        m.rod(CAST,(sign*4.324,-2.059,h-.582),(sign*4.324,2.059,h-.582),.046,12)


def walnut_uv(mesh):
    # La testa e il taglio di costa sono due zone dello stesso campione
    # di noce. La cucitura della proiezione cilindrica resta sul retro.
    grain = mesh.materials.find(WOOD)
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        if face.material_index != grain:
            continue
        top = abs(face.normal.z) > .67
        for i in face.loop_indices:
            x,y,z = mesh.vertices[mesh.loops[i].vertex_index].co
            if top:
                uv[i].uv = (.5+x/.47,.5+y/.36)
            else:
                angle = atan2(x,-y)
                if face.center.x < 0 and angle > pi/2:
                    angle -= tau
                if face.center.x > 0 and angle < -pi/2:
                    angle += tau
                uv[i].uv = (.5+.96*angle/tau, .5+(z-.014)/.42)


def build(name):
    m = Model()
    plinth(m)
    post(m)
    cradle(m)
    obj = finish_audio(m,name,95000)
    walnut_uv(obj.data)

    # La base mantiene una collisione circolare. Il volume centrale lascia
    # liberi i due padiglioni ai lati della colonna.
    for i, shape in enumerate(("base","column","saddle")):
        hull = Model()
        if shape == "saddle":
            hull.box(CAST,(0,0,32.13),(8.42,5.47,2.15))
        else:
            lo,hi,r = (0,2.35,8.4) if shape=="base" else (2.35,31.08,1.22)
            hull.rod(CAST,(0,0,lo),(0,0,hi),r,24)
        hull.finish(f"UCX_{name}_{i:02}",96).data.materials.clear()

    return obj


if __name__ == "__main__":
    export_audio(__file__,build)
