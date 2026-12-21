"""Braccioli della regia. Cuscinetti, gusci curvi e snodi in centimetri."""

from math import cos, exp, pi, sin, tau

from mathutils import Vector
from regia import DARK, GOLD, RUBBER, STEEL, TEAL, WOOD

LEATHER = "MI_PelleSedia"
THREAD = "MI_FiloSedia"
TRIM = "MI_BordoSedia"
RUN = 11.25


def arc(y):
    """Freccia dell'appoggio, comune al legno, all'imbottitura e alla staffa."""
    return -.006*(y-4)**2


def outline(radius, half, straight, end):
    """Contorno antiorario con raccordi semicircolari e passo fisso sui fianchi."""
    for side in (1,-1):
        for i in range(straight):
            yield side*radius, 1+side*half*(2*i/straight-1)
        for i in range(end):
            a = pi*i/end
            yield side*radius*cos(a), 1+side*(half+radius*sin(a))


def skin(x,u,y,r):
    """Cedevolezza al centro e piccole pieghe di trazione nella zona dei risvolti."""
    t = y-1
    compression = .106*exp(-((t-.8)/6.7)**2-(u/1.82)**2)
    roll = exp(-((r-2.638)/.309)**2)
    crease = 0
    for j in range(7):
        line = t+9.34-3.137*j+.69*sin(2.94*j+x+.345*u)+.682*(r-2.304)
        crease += .024*exp(-(line/.498)**2)-.049*exp(-(line/.231)**2)
    return .07147-compression+roll*(crease+.014*sin(7.7*t+.82*u))


def shell(m,slot,x,profile,half,straight=18,end=16,bands=()):
    # Le sezioni intermedie rendono continua la curvatura anche sulle facce
    # orizzontali. Sul tratto centrale le chiusure sono strisce di quad.
    if slot==GOLD:
        m.loft(slot,[[(x+u,y,z+arc(y)) for u,y in outline(r,half,straight,end)]
                     for r,z in profile],closed=True)
        return
    first = len(m.vertices)
    count = 2*(straight+end)
    for r,z in profile:
        for u,y in outline(r,half,straight,end):
            wr = skin(x,u,y,r) if slot==LEATHER and z>65 else 0
            m.vertices.append(Vector((x+u,y,z+arc(y)+wr)))
    for k in range(len(profile)-1):
        a = first+k*count
        material = TRIM if k in bands else slot
        for i in range(count):
            j = (i+1)%count
            m.face((a+i,a+j,a+count+j,a+count+i),material,True)
    for top in (False,True):
        a = first+count*(len(profile)-1) if top else first
        far = 2*straight+end
        def close(indices):
            m.face((a+i for i in (indices if top else reversed(indices))),slot,True)
        for i in range(straight):
            close((i,i+1,far-i-1,far-i))
        close(tuple(range(straight,straight+end+1)))
        close((*range(far,count),0))


def welt(m,x):
    rings = []
    for i in range(8):
        a = tau*i/8
        rings.append([(x+u,y,64.673+arc(y)+.087*sin(a))
                      for u,y in outline(3.043+.078*cos(a),RUN,37,18)])
    m.loft(TRIM,rings,closed=True)


def seam(m,x,r,h):
    """Percorso a passo costante. Entrambe le estremità del punto rientrano nella pelle."""
    length = 2*RUN+pi*r
    n = round(length/.581)
    for sign in (-1,1):
        def point(d,dz,thickness):
            if d<2*RUN:
                u,y = sign*r,1+sign*(d-RUN)
            else:
                a = (d-2*RUN)/r
                u,y = sign*r*cos(a),1+sign*(RUN+r*sin(a))
            return x+u,y,h+arc(y)+skin(x,u,y,r)+dz,thickness
        for j in range(n):
            m.tube(THREAD,[point((j+t)*length/n,dz,thickness) for t,dz,thickness in (
                (.108,-.038,.021),(.239,.026,.034),(.661,.026,.034),(.794,-.038,.021))],5)


def pad(m,x):
    """Laminato di noce con due strati scuri in costa e guarnizione sotto la pelle."""
    shell(m,WOOD,x,((.19,62.03),(2.561,62.03),(2.897,62.085),(3.093,62.234),
                    (3.219,62.469),(3.25,62.681),(3.25,62.728),(3.242,62.742),
                    (3.242,62.804),(3.25,62.818),(3.25,62.914),(3.242,62.928),
                    (3.242,62.991),(3.25,63.005),(3.25,63.767),(3.197,63.971),
                    (3.111,64.078),(2.954,64.15),(.19,64.15)),RUN,bands=(7,11))
    shell(m,GOLD,x,((3.059,63.973),(3.186,64.035),(3.196,64.163),(3.143,64.231),
                    (3.043,64.25),(2.73,64.239)),RUN)
    shell(m,RUBBER,x,((.41,64.184),(3.014,64.184),(3.103,64.253),
                      (3.043,64.346),(.41,64.369)),RUN)
    # I due piccoli avvallamenti in sommità portano il filo, anche sulle testate.
    shell(m,LEATHER,x,((.16,64.308),(2.729,64.308),(2.912,64.395),(2.988,64.506),
                       (3.017,64.706),(3.056,64.838),(3.07,65.094),(3.037,65.369),
                       (2.969,65.604),(2.848,65.824),(2.718,65.962),(2.524,66.083),
                       (2.411,66.118),(2.282,66.083),(2.161,66.146),(2.071,66.152),
                       (1.944,66.109),(1.803,66.191),(1.51,66.231),(1.113,66.252),
                       (.694,66.259),(.376,66.26),(.153,66.26)),RUN,64,22)
    welt(m,x)
    seam(m,x,1.944,66.109)
    seam(m,x,2.282,66.083)


def strap(m,slot,side,path,stretch,axis):
    """Sezione ellittica rastremata lungo l'arco di fusione."""
    n = 20
    first = len(m.vertices)
    m.tube(slot,[(side*x,y,z,r) for x,y,z,r in path],n)
    for i,p in enumerate(path):
        c = side*p[0] if axis==0 else p[axis]
        for j in range(n):
            v = m.vertices[first+i*n+j]
            v[axis] = c+(v[axis]-c)*stretch


def pivot(m,side):
    """Due guance, boccola in ottone, rosetta indicizzata e testa a brugola."""
    def at(x):
        return side*x,5.9,54
    def axis(slot,profile,n=40):
        m.tube(slot,[(*at(x),r) for x,r in profile],n)
    axis(DARK,((25.869,1.797),(25.973,2.11),(26.188,2.274),(26.528,2.312),
               (27.446,2.312),(27.534,2.202),(28.477,2.202),(28.621,2.311),
               (29.502,2.311),(29.635,2.226),(29.691,2.121)))
    for a in (27.508,28.535):
        m.collar(RUBBER,at(a),(side,0,0),2.309,2.116,.104,40)
    for a in (26.072,29.683):
        m.collar(GOLD,at(a),(side,0,0),2.144,1.667,.173,48)
    axis(TEAL,((29.59,1.648),(29.794,1.696),(29.854,1.56)))
    m.collar(STEEL,at(29.894),(side,0,0),1.142,.869,.134,40)
    axis(DARK,((29.804,.909),(30.066,.899),(30.169,.791)),32)
    # La svasatura dell'incavo è tornita, la chiave prende sulle sei facce interne.
    m.collar(STEEL,at(30.174),(side,0,0),.648,.432,.084,6)
    m.rod(RUBBER,at(30.153),at(30.179),.424,6)
    m.rod(DARK,at(25.882),at(25.727),1.023,24)
    m.rod(STEEL,at(25.752),at(25.709),.594,6)
    for j in range(-4,5):
        a = j*.213
        def mark(r):
            return side*29.774,5.9+r*sin(a),54+r*cos(a)
        m.rod(DARK,mark(1.751 if j%2==0 else 1.908),mark(2.058),.034,6)
    m.rod(GOLD,(side*29.854,5.9,55.221),(side*29.854,5.9,55.526),.063,8)


def mount(m,side):
    """Presa sul meccanismo inferiore, tirante posteriore e piastra sotto il guscio."""
    x = side*28
    strap(m,DARK,side,((15,4,38,1.517),(19.4,4,38.022,1.485),
          (22.539,4,38.261,1.492),(24.417,4.012,38.669,1.507),
          (25.887,4.045,39.429,1.527),(26.904,4.132,40.551,1.549),
          (27.619,4.327,42.115,1.532),(27.946,4.692,44.067,1.483),
          (28,5.424,48.624,1.365),(28,5.774,51.356,1.367),
          (28,5.885,52.447,1.421)),1.294,1)
    # Boccola di presa e fermo sull'asse di fissaggio.
    for slot,d,r,l in ((RUBBER,19.347,2.116,.679),(STEEL,19.781,2.007,.349),
                       (DARK,20.301,2.035,.749),(GOLD,20.779,1.916,.256)):
        m.collar(slot,(side*d,4,38.061),(side,0,0),r,1.303,l,32)
    strap(m,DARK,side,((28,5.947,55.554,1.411),(28,6.212,56.864,1.314),
          (28,6.521,58.136,1.286),(28,6.645,59.15,1.368),
          (28,6.471,60.071,1.44),(28,5.744,61.403,1.543)),1.344,1)
    pivot(m,side)
    strap(m,DARK,side,((28,8.118,61.916,1.218),(27.911,11.06,61.738,1.134),
          (27.593,13.711,61.346,1.127),(27.067,15.766,60.697,1.133),
          (26.286,17.509,59.542,1.145),(25.452,18.781,58.093,1.141),
          (24.179,19.59,55.776,1.14),(22.783,19.929,53.562,1.129),
          (21.071,20,51.778,1.171),(19.087,20,50.636,1.228),
          (16.381,20,50.126,1.25),(12.715,20,50,1.251),(5,20,50,1.225)),1.083,1)
    for slot,d,r,l in ((DARK,7.23,1.64,2.334),(GOLD,8.434,1.58,.184),
                       (RUBBER,8.686,1.477,.33)):
        m.collar(slot,(side*d,20,50),(side,0,0),r,1.125,l,32)
    # La piastra segue il noce. Le viti si raggiungono dal basso.
    shell(m,RUBBER,x,((.13,61.842),(2.317,61.842),(2.441,61.924),
                      (2.441,62.051),(2.339,62.118),(.13,62.118)),9.47,12,10)
    shell(m,DARK,x,((.13,61.294),(2.123,61.294),(2.267,61.359),
                    (2.324,61.478),(2.324,61.799),(2.237,61.892),
                    (.13,61.892)),9.43,12,10)
    start = len(m.vertices)
    m.box(DARK,(x,5.693,61.19),(3.546,6.585,.611),1.648,.217,4)
    for y in (-8.433,-2.899,.799):
        m.collar(STEEL,(x,y,61.255),(0,0,1),.581,.294,.155,20)
        m.rod(DARK,(x,y,61.251),(x,y,61.112),.411,20)
        m.rod(RUBBER,(x,y,61.127),(x,y,61.107),.237,6)
    for v in m.vertices[start:]:
        v.z += arc(v.y)


def arms(m):
    for side in (-1,1):
        mount(m,side)
        pad(m,side*28)
