"""Attacco dell'insegna a parete, visto da +Y. Tutte le quote sono in cm."""

from math import cos, sin, pi, asin, tau

from regia import COPPER, DARK, GOLD, PAPER, RUBBER, STEEL, TEAL, FRONT

LABEL = "MI_TargaSpia"
PLATE = (7.82,8.,10.4,5.2)  # Centro X, Z e dimensioni della superficie stampabile.


def turned(m,slot,x,z,profile,n=24):
    """Profilo esterno verso la parete, poi ritorno sul bordo interno."""
    m.loft(slot,[[(x+r*cos(a*tau/n),y,z-r*sin(a*tau/n)) for a in range(n)]
                 for r,y in profile],closed=True)


def slotted(m,x,y,z,theta,size=1.):
    """La cava scopre il fondo annerito della testa fra due lunette svasate."""
    m.tube(DARK,[(x,y+d*size,z,r*size) for d,r in
                 ((-.041,.307),(.026,.307),(.041,.254))],16)
    for sign in (-size,size):
        rings = []
        for d,r in ((.035,.279),(.095,.279),(.134,.251),(.141,.224)):
            cut = asin((.034 if d<.13 else .041)/r)
            rings.append([(x+sign*r*cos(a+theta),y+d*size,z-sign*r*sin(a+theta))
                          for a in (cut+(pi-2*cut)*j/10 for j in range(11))])
        m.loft(STEEL,rings)


def eye(m,x):
    """Piastrina stampata con asola passante e doppio smusso."""
    def edge(y,w):
        # I punti sul bordo rettilineo accompagnano la gola dell'asola
        # fino al suo diametro maggiore. I raccordi restano convessi.
        arc = [(x-w*cos(i*pi/14),y,10.08+w*sin(i*pi/14)) for i in range(15)]
        line = [8.05-2.13*(j/5)**2 for j in range(5)]
        return (arc+[(x+w,y,z) for z in line]+
                [(x+w*cos(i*pi/14),y,5.92-w*sin(i*pi/14)) for i in range(15)]+
                [(x-w,y,z) for z in reversed(line)])
    def hole(y,extra):
        r,w = .568+extra,.249+extra
        phi = asin(w/r)
        return ([(x-w*cos(j*pi/14),y,8.885+w*sin(j*pi/14)) for j in range(15)]+
                [(x-r*cos(a),y,7.236+r*sin(a)) for a in
                 (pi/2+phi+(tau-2*phi)*j/24 for j in range(25))])
    # La testa della vite a muro scorre nello spazio dietro la lamiera.
    start = len(m.faces)
    m.loft(STEEL,[edge(3.43,1.116),edge(3.47,1.157),edge(3.562,1.157),
                  edge(3.604,1.116),hole(3.604,.044),hole(3.559,0),
                  hole(3.463,0),hole(3.43,.035)],closed=True)
    for ring in (3,7):
        for i in range(start+40*ring,start+40*(ring+1)):
            m.surface[i] = (STEEL,False)
    for s in (-1,1):
        z = 8+s*2.235
        m.box(DARK,(x,3.126,z),(1.72,1.56,.634),.545,.083,5,FRONT)
        turned(m,GOLD,x,z,((.409,3.592),(.409,3.637),(.367,3.663),
                             (.298,3.663),(.298,3.592)))
        slotted(m,x,3.644,z,x*.092+s*.532,1.082)


def feet(m):
    # Quattro tamponi con un labbro morbido contro il muro a Y = 4 cm.
    for x in (-19.95,19.95):
        for z in (3.36,12.64):
            m.tube(STEEL,[(x,y,z,r) for y,r in ((2.83,.889),(2.93,.873),(2.997,.779))],28)
            m.tube(RUBBER,[(x,y,z,r) for y,r in
                           ((2.963,.751),(3.069,.826),(3.249,.809),(3.295,.73),
                            (3.369,.73),(3.401,.795),(3.812,.748),(3.954,.703),
                            (4.,.611))],28)
            turned(m,DARK,x,z,((.804,3.291),(.804,3.348),(.741,3.391),(.714,3.291)))


def terminals(m):
    """Morsettiera isolata. Arrivi dal passacavo e quattro imbocchi liberi."""
    m.box(DARK,(-8.14,2.966,8),(3.924,6.382,.248),.462,.061,4,FRONT)
    m.box(PAPER,(-8.14,3.144,8),(3.576,5.922,.183),.358,.048,4,FRONT)
    for z in (5.553,10.447):
        slotted(m,-8.14,3.241,z,.578*z,.867)
    for j in range(4):
        z = 9.5-j
        m.box(PAPER,(-8.14,3.445,z),(3.284,.952,.546),.215,.056,3,FRONT)
        for side in (-1,1):
            # Entrata di ciascun conduttore con bussola metallica arretrata.
            x = -8.14+side*1.654
            m.rod(RUBBER,(x-side*.039,3.43,z),(x+side*.021,3.43,z),.207,16)
            m.collar(GOLD,(x+side*.025,3.43,z),(1,0,0),.224,.167,.087,16)
            x = -8.14+side*.874
            m.collar(PAPER,(x,3.786,z),(0,1,0),.422,.291,.211,20)
            slotted(m,x,3.727,z,j*.873+side*.339,.909)
        m.box(TEAL,(-8.14,3.734,z),(.411,.623,.051),.106,.013,3,FRONT)
        if j<2:
            m.box(PAPER,(-8.14,3.761,z),(.281,.049,.015),rotation=FRONT)
        if j==0:
            m.box(PAPER,(-8.14,3.763,z),(.049,.281,.015),rotation=FRONT)
        elif j>=2:
            # I e II identificano i due morsetti del comando sulla targa.
            for off in ((0.,) if j==2 else (-.078,.078)):
                m.box(PAPER,(-8.14+off,3.761,z),(.061,.337,.015),rotation=FRONT)


def leads(m):
    # Il bordino in gomma protegge il fascio nel passaggio dalla scocca.
    m.rod(RUBBER,(-1.105,2.85,8),(-1.105,2.902,8),1.021,32)
    turned(m,GOLD,-1.105,8,((1.164,2.85),(1.164,2.921),(1.105,2.976),
                           (.978,2.976),(.926,2.85)),32)
    turned(m,RUBBER,-1.105,8,((1.029,2.886),(1.069,2.981),(.946,3.099),
                             (.819,3.125),(.682,3.075),(.635,2.998),(.635,2.88)),32)
    for j,slot in enumerate((COPPER,RUBBER,TEAL,GOLD)):
        level = 1.5-j
        start = 8+.282*level
        x = -.989+.086*(j%2)
        path = [(x,2.887,start,.096)]
        for k in range(9):
            a = pi*k/16
            path.append((x-.475*(1-cos(a)),2.955+.475*sin(a),start,.096))
        # La divaricazione si apre solo dopo il fermacavo.
        path.append((-3.25,3.43,start,.096))
        for k in range(1,13):
            t = k/12
            path.append((-3.25-2.496*t,3.43+.03*sin(pi*t),
                         start+level*.718*t*t*(3-2*t),.096))
        z = 8+level
        path.append((-6.119,3.43,z,.096))
        m.tube(slot,path,10)
        m.tube(RUBBER,[(-x,3.43,z,r) for x,r in ((6.067,.106),(6.13,.14),
                                                       (6.258,.14),(6.261,.093))],14)
        m.rod(STEEL,(-6.237,3.43,z),(-6.53,3.43,z),.099,16)
    m.box(DARK,(-2.882,3.072,8),(.841,2.89,.433),.246,.061,4,FRONT)
    for s in (-1,1):
        m.box(DARK,(-2.882,3.393,8+s*.987),(.659,.832,.387),.234,.053,4,FRONT)
        slotted(m,-2.882,3.655,8+s*.987,s*.67,.761)
    m.box(STEEL,(-2.882,3.585,8),(.647,2.698,.151),.275,.032,5,FRONT)


def rear(m):
    """Il piano esterno della scocca è a 2,61 cm dall'origine."""
    m.box(RUBBER,(0,2.657,8),(43.877,13.269,.129),1.194,.047,8,FRONT)
    m.box(DARK,(0,2.779,8),(43.683,13.074,.211),1.144,.063,8,FRONT)
    for s in (-1,1):
        for z in (3.36,12.64):
            m.box(DARK,(0,2.936,z),(27.615,.589,.246),.274,.112,6,FRONT)
            slotted(m,s*14.77,2.908,z,s*z*.413)
        eye(m,s*16.42)
    feet(m)
    terminals(m)
    leads(m)
    x,z,w,h = PLATE
    m.box(TEAL,(x,2.934,z),(w+.392,h+.392,.137),.417,.046,6,FRONT)
    m.box(LABEL,(x,3.015,z),(w,h,.033),.296,.011,5,FRONT)
