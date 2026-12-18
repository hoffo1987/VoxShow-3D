"""Maniglia in noce, placca a gradini, cilindro, nottolino e serratura a filo."""

from math import cos, sin, tau

from mathutils import Vector

from cerniera_porta import BRASS, DARK, EDGE, INLAY, IRON, RUBBER, STEEL, WOOD, screw
from regia import FRONT


def handle(m,x,plane,s):
    def y(d):
        return plane+s*d

    def boss(z,profile,mat=BRASS,n=48):
        # Le spalle e i sottosquadri mantengono lo stesso asse di tornitura.
        m.loft(mat,[[(x+r*cos(tau*j/n),y(d),z-s*r*sin(tau*j/n)) for j in range(n)]
                    for d,r in profile])

    def ring(z,d,outer,inner,thick,mat=BRASS):
        m.collar(mat,(x,y(d),z),(0,s,0),outer,inner,thick,48)

    # La placca corta sul lato sala lascia posto all'eventuale fodera.
    h = 22.5 if s<0 else 13.5
    for mat,d,w,b,t,r,roll in (
        (RUBBER,.081,6.2,h,.236,1.116,.061),
        (BRASS,.245,6.086,h-.102,.247,1.093,.082),
        (IRON,.345,5.808,h-.394,.18,.951,.047),
        (BRASS,.413,5.289,h-.86,.218,.861,.073),
        (DARK,.491,5.05,h-1.11,.141,.763,.029)):
        m.box(mat,(x,y(d),100),(w,b,t),r,roll,6,FRONT)
    for adj in (-1,1):
        z = 100+adj*(h*.5-(1.505 if s<0 else 1.18))
        for k in (-1,1):
            screw(m,(x+k*1.905,y(.634),z),(0,s,0),.318,k*.46+adj*.874+s*.02)

    # La ghiera fissa è disaccoppiata dal mozzo con una rondella visibile.
    z = 103.5
    boss(z,[(.526,2.371),(.611,2.447),(.757,2.411),(.808,2.365),
            (.847,2.292),(.848,1.534),(.818,1.456),(.817,1.045)])
    ring(z,.847,2.181,2.151,.026,IRON)
    ring(z,.86,1.715,1.621,.037,INLAY)
    ring(z,.931,1.504,.939,.195,RUBBER)
    boss(z,[(.969,1.201),(1.017,1.325),(1.172,1.311),(1.279,1.22),
            (1.312,1.052),(1.445,.955),(1.728,.937),(1.773,.916),
            (1.812,.937),(3.421,.937),(3.743,.959)])
    ring(z,1.779,.939,.919,.037,DARK)
    screw(m,(x,y(2.94),102.543),(0,0,-1),.213,.23,STEEL)

    # Gomito curvo fino all’attacco della presa.
    m.tube(BRASS,[(x-dx,y(d),z,r) for dx,d,r in (
        (0,3.682,.948),(0,3.931,.961),(.045,4.305,.97),(.171,4.667,.982),
        (.422,5.019,1.019),(.741,5.319,1.056),(1.116,5.49,1.088),
        (1.542,5.566,1.096),(1.878,5.575,1.131),(2.036,5.575,1.144),
        (2.083,5.575,1.097))],36)
    m.collar(IRON,(x-2.104,y(5.575),z),(1,0,0),1.088,.86,.078,36)
    m.collar(INLAY,(x-2.171,y(5.575),z),(1,0,0),1.138,.893,.089,36)

    # La sezione della presa passa dal tondo del raccordo a un ovale.
    # Il ventre segue le falangi, l'estremità torna verso il pannello.
    start = len(m.vertices)
    rings = []
    for dx,d,dz,r,b in (
            (2.152,5.575,0,1.074,1.068),(2.267,5.575,0,1.144,1.169),
            (2.886,5.582,.011,1.167,1.221),(3.823,5.594,.046,1.129,1.199),
            (4.864,5.611,.09,1.087,1.127),(6.319,5.63,.133,1.069,1.088),
            (7.894,5.616,.163,1.114,1.145),(9.833,5.542,.137,1.203,1.266),
            (10.867,5.433,.064,1.269,1.301),(11.703,5.266,-.037,1.249,1.269),
            (12.016,5.18,-.072,1.208,1.229),(12.189,5.126,-.116,1.121,1.11),
            (12.298,5.105,-.145,.98,.955),(12.36,5.09,-.151,.735,.71)):
        # Sezione antioraria vista da −X.
        section = []
        for j in range(40):
            a = tau*j/40
            wave = sin(2*a)*.046*min(1,(dx-2.15)/4)
            section.append((x-dx,y(d)+r*(cos(a)+s*wave),z+dz-b*sin(a)))
        rings.append(section)
    m.loft(WOOD,rings)
    m.grips.append((range(start,len(m.vertices)),x,s,y(5.5)))
    tip = (y(5.09),103.349)
    m.tube(BRASS,[(x-dx,*tip,r) for dx,r in
                  ((12.329,.591),(12.374,.578),(12.397,.527),(12.397,.412),(12.36,.391))],36)
    m.rod(DARK,(x-12.351,*tip),(x-12.382,*tip),.382,36)
    for i in (-1,0,1):
        m.box(INLAY,(x-12.386,tip[0]+i*.169,tip[1]),(.499-.156*abs(i),.079,.023),
              .038,.008,3,EDGE)

    if s<0:
        z = 96.28
        # Un solco sottile separa il cilindro dalla rosetta.
        boss(z,[(.547,1.82),(.778,1.843),(.849,1.792),(.915,1.681),
                (.946,1.565),(.946,1.186),(.892,1.139),(.891,.979)])
        ring(z,.944,1.476,1.439,.024,IRON)
        boss(z,[(.884,1.141),(.963,1.141),(1.038,1.096)],DARK)
        boss(z,[(.983,1.017),(1.062,1.044),(1.143,.968),(1.143,.874),(1.068,.829)])
        ring(z,1.109,.827,.727,.071,IRON)
        boss(z,[(1.063,.753),(1.162,.75),(1.212,.693)],STEEL)
        # La toppa ha un foro effettivo con due risalti e coste brunite.
        edge = m.faces.pop()
        m.surface.pop()
        key = ((.092,0),(.056,.067),(.056,.221),(.138,.302),(.138,.438),
               (.088,.521),(.046,.535),(-.063,.535),(-.121,.443),(-.121,.232),
               (-.171,.194),(-.171,.081),(-.135,0),(-.077,-.063),(-.077,-.213),
               (-.139,-.255),(-.139,-.441),(-.063,-.524),(.057,-.524),
               (.105,-.496),(.121,-.456),(.121,-.233),(.059,-.157),(.059,-.05))
        for d,sc,mat in ((1.212,1.083,STEEL),(1.184,1.,BRASS),(1.144,1.,DARK)):
            start = len(m.vertices)
            m.vertices.extend(Vector((x+u*sc,y(d),z+v*sc)) for u,v in key)
            ring_ids = list(range(start,start+len(key)))
            if len(edge)>len(key):
                for i in (0,1):
                    a,b = len(edge)//2,len(key)//2
                    rim = [edge[k%len(edge)] for k in range(i*a,(i+1)*a+1)]
                    hole = [ring_ids[k%len(key)] for k in range(i*b,(i+1)*b+1)]
                    m.face(rim+hole[::-1],mat)
            else:
                for i in range(len(key)):
                    j = (i+1)%len(key)
                    m.face((edge[i],edge[j],ring_ids[j],ring_ids[i]),mat)
            edge = ring_ids
        m.face(edge,DARK)
    else:
        z = 97.68
        boss(z,[(.55,1.919),(.682,1.947),(.799,1.924),(.875,1.844),
                (.912,1.716),(.912,1.279),(.852,1.246),(.852,.932)])
        ring(z,.93,1.258,.851,.131,RUBBER)
        for angle in (0,tau/4):
            m.box(DARK,(x+1.53*cos(angle),y(.912),z+1.53*sin(angle)),(.279,.112,.037),
                  .047,.01,2,(90,0,angle*360/tau))
        boss(z,[(.939,1.126),(1.14,1.136),(1.274,1.047),(1.334,.898)])
        for slot,d,w,h,b,r,roll in ((BRASS,1.736,3.213,1.114,1.182,.51,.238),
                                    (IRON,2.255,2.631,.694,.23,.317,.082),
                                    (BRASS,2.359,2.306,.321,.112,.148,.041)):
            m.box(slot,(x,y(d),z),(w,h,b),r,roll,5,FRONT)


def lock(m,w,d):
    y = -d/2
    # La piastra è a filo del taglio. Scrocco e catenaccio sono rientrati.
    def pad(slot,t,z,b,h,width,r,roll):
        m.box(slot,(w-t,y,z),(h,b,width),r,roll,5,EDGE)
    pad(RUBBER,.249,101.19,d-1.04,20.637,.194,.432,.059)
    pad(BRASS,.167,101.19,d-1.19,20.48,.233,.397,.077)
    for z in (92.34,110.03):
        screw(m,(w+.046,y,z),(1,0,0),.396,z*.092)
    for slot,z,h,b in ((STEEL,103.5,3.76,1.48),(IRON,96.28,3.391,1.263)):
        pad(DARK,.062,z,b+.334,h+.31,.077,.279,.024)
        pad(slot,.044,z,b,h,.086,.206,.038)
    pad(BRASS,.02,96.28,.908,3.095,.032,.144,.012)
    for i in (-1,0,1):
        pad(IRON,.053,107.211+i*.325,.846-.318*abs(i),.159,.064,.071,.02)
    # Vite di ritegno del cilindro.
    screw(m,(w+.036,y,99.449),(1,0,0),.313,.331,STEEL)
