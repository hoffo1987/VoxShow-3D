"""Mobile del banco analogico, in centimetri rispetto al pavimento della regia."""

from math import cos, sin, tau, radians, copysign, exp, pi

from regia import STEEL, DARK, RUBBER, WOOD, GOLD, PAPER, TEAL, FRONT

LEATHER = "MI_PelleBanco"
SIDE = (90, 0, 90)
PITCH = radians(10)
C, S = cos(PITCH), sin(PITCH)
UP = (0, 0, 1)


def bolt(m, point, normal, radius=.43, washer=STEEL):
    """Battuta, anello e testa con impronta esagonale ribassata."""
    def at(t):
        return tuple(v+radius*t*n for v,n in zip(point,normal))
    m.tube(DARK,[(*at(h),radius*r) for h,r in
          ((-.19,1.14),(.023,1.14),(.116,1.02))],20)
    m.collar(washer,at(.089),normal,radius,radius*.691,radius*.16,20)
    m.tube(STEEL,[(*at(h),radius*r) for h,r in
          ((.062,.738),(.153,.738),(.239,.624),(.253,.556))],18)
    m.rod(RUBBER,at(.239),at(.268),radius*.357,6)


def plate(m, slot, x, contours, steps=8):
    """Foro passante ricavato nel montante, in proiezione laterale.

    Dallo spessore esterno il profilo torna sul bordo interno in senso
    inverso. Le ampie facce tra gola e cornice mantengono normali piane.
    """
    rings=[]
    for depth,w,h,r in contours:
        ring=[]
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(steps+1):
                a=(i+j/steps)*pi/2
                ring.append((x+depth,5+u*(w*.5-r)+r*cos(a),
                             33.72+v*(h*.5-r)+r*sin(a)))
        rings.append(ring)
    start=len(m.faces)
    m.loft(slot,rings,closed=True)
    for i,contour in enumerate(contours):
        if contour[0]==contours[i-1][0]:
            base=start+((i-1)%len(rings))*len(ring)
            for k in range(len(ring)):
                m.surface[base+k]=(slot,False)


def foot(m, x, y):
    # Dischi di gomma sotto la coppa e dado di bloccaggio sul gambo filettato.
    def lathe(slot, section, steps=32):
        m.tube(slot,[(x,y,h,r) for h,r in section],steps)
    lathe(RUBBER,((0,3.012),(.073,3.188),(.219,3.33),(.468,3.33),
                  (.561,3.22),(.588,3.102),(.73,3.102),(.842,3.23)))
    lathe(DARK,((.68,3.231),(.818,3.362),(1.05,3.36),
                (1.292,3.16),(1.424,2.896),(1.478,1.59)))
    m.collar(GOLD,(x,y,1.048),UP,3.366,3.22,.084,36)
    lathe(STEEL,((1.274,.867),(2.315,.867)),24)
    lathe(GOLD,((1.547,1.276),(1.654,1.432),(1.974,1.432),(2.045,1.286)),6)
    lathe(RUBBER,((1.979,1.627),(2.197,1.852),(2.342,1.852)))


def pedestal(m, side):
    x=side*48
    for direction in (-1,1):
        foot(m,x,direction*27)
    # Pattino di fusione con una guarnizione perimetrale sul bordo.
    m.box(DARK,(x,0,4.104),(9.198,65.48,3.929),2.404,.831,7)
    m.box(RUBBER,(x,0,3.53),(9.229,65.537,.378),2.437,.121,6)
    m.box(STEEL,(x,0,3.485),(9.237,65.576,.093),2.452,.034,6)
    m.box(TEAL,(x,5,6.4),(8.291,46.75,1.416),1.54,.48,5)
    m.box(DARK,(x,5,7.138),(7.488,45.737,.472),1.287,.181,5)
    # Tasca nella parte anteriore e viti sul cappello dell'appoggio.
    m.box(RUBBER,(x,-25,6.065),(5.475,10.691,.104),1.61,.043,5)
    for y in (-28.941,-21.059):
        bolt(m,(x,y,6.103),UP,.469,GOLD)
    for j in range(-2,3):
        m.box(DARK,(x,-25+j*.869,6.133),(4.072,.42,.201),.198,.078,4)
    bolt(m,(x,29.939,6.063),UP,.469,GOLD)
    # L'apertura lunga alleggerisce i due fianchi sotto il banco.
    plate(m,WOOD,x,[(-3.321,38.378,53.026,2.435),
          (-3.172,39.064,53.714,2.779),(-2.801,39.434,54.084,2.964),
          (2.801,39.434,54.084,2.964),(3.172,39.064,53.714,2.779),
          (3.321,38.378,53.026,2.435),(3.321,12.41,29.72,5.988),
          (3.216,11.925,29.235,5.745),(2.88,11.648,28.958,5.607),
          (-2.88,11.648,28.958,5.607),(-3.216,11.925,29.235,5.745),
          (-3.321,12.41,29.72,5.988)],12)
    plate(m,DARK,x,[(-3.412,13.114,30.424,6.379),(-3.292,13.242,30.552,6.443),
          (-3.281,11.958,29.268,5.801),(3.281,11.958,29.268,5.801),
          (3.292,13.242,30.552,6.443),(3.412,13.114,30.424,6.379),
          (3.412,11.698,29.008,5.671),(3.342,11.097,28.407,5.371),
          (3.193,10.953,28.263,5.299),(-3.193,10.953,28.263,5.299),
          (-3.342,11.097,28.407,5.371),(-3.412,11.698,29.008,5.671)],12)
    for sign in (-1,1):
        d=sign*3.422
        plate(m,GOLD,x,[(d-.021,12.578,29.888,6.111),(d+.021,12.578,29.888,6.111),
                        (d+.021,12.276,29.586,5.96),(d-.021,12.276,29.586,5.96)],12)
    # Profilati verticali con guarnizioni e piede a doppia battuta.
    for sign in (-1,1):
        y=5+sign*20
        m.box(DARK,(x,y,34.489),(7.243,5.782,55.44),1.276,.453,5)
        for u in (-1,1):
            m.box(RUBBER,(x+u*3.612,y,34.192),(1.626,46.877,.086),.525,.032,4,SIDE)
            m.box(GOLD,(x+u*3.66,y,34.192),(.13,46.371,.053),.057,.022,3,SIDE)
        for h in (8.641,59.832):
            m.box(TEAL,(x,y,h),(7.438,5.936,2.654),1.279,.215,5)
            m.box(GOLD,(x,y,h),(7.529,6.021,.336),1.337,.103,5)
            bolt(m,(x,y+sign*2.881,h+(2.274 if h<20 else -2.274)),(0,sign,0),.427)
    # Le flange abbracciano la base del banco, con viti raggiungibili dal basso.
    m.box(DARK,(x,4,60.744),(9.331,53.511,2.25),1.595,.316,5)
    m.box(RUBBER,(x,4,61.692),(9.517,53.801,.489),1.793,.133,5)
    for h in (-1,1):
        for y in (-20.081,28.529):
            bolt(m,(x+h*2.796,y,59.625),(0,0,-1),.491)


def beam(m):
    # Trave posteriore tra le piantane e rinforzo del sottopiano.
    m.box(DARK,(0,19,53),(89.483,4.133,16.897),.883,.327,4)
    m.box(WOOD,(0,19,53.449),(85.856,4.383,9.138),.946,.223,5)
    for z in (48.663,58.239):
        m.box(GOLD,(0,19,z),(85.531,4.431,.172),.411,.075,4)
    for sign in (-1,1):
        m.box(TEAL,(sign*43.29,19,53),(3.932,5.792,17.119),.505,.201,4)
        for y in (-1,1):
            for z in (46.684,59.261):
                bolt(m,(sign*43.219,19+2.886*y,z),(0,y,0),.561)
    m.box(DARK,(0,0,63.209),(110.44,66,2.976),2.864,.649,6)
    m.box(TEAL,(0,0,62.978),(110.547,66.085,.529),2.932,.127,6)
    for n in (-1,1):
        for i in range(-3,4):
            bolt(m,(i*12.69,n*29.522,61.737),(0,0,-1),.446)


def shell(m):
    # La battuta sui fianchi rimane orizzontale sotto, a 10° sopra.
    for sign in (-1,0,1):
        x=56.11*sign
        top=84.47 if sign else 83.09
        start=len(m.vertices)
        m.box(WOOD if sign else DARK,(x,.11,(64.27+top)/2),
              (3.78 if sign else 109,71.19,top-64.27),1.34,.58,7)
        for v in m.vertices[start:]:
            if v.z>75:
                v.z+=v.y*S/C
        if not sign:
            continue
        def deck(dx,y,h):
            return x+sign*dx,y*C-h*S,83.16+y*S+h*C
        # Filo d'ottone e listello scuro separano il noce dal banco inclinato.
        normal=(0,-S,C)
        for dx,slot,w in ((-.92,GOLD,.142),(-.694,DARK,.071)):
            m.box(slot,deck(dx,.35,1.279),(w,64.862,.069),
                  .44*w,.018,4,(10,0,0))
        for y in (-27,27):
            bolt(m,deck(.301,y,1.286),normal,.553)
        for y in (-30.749,30.749):
            for z in (67.59,83.16+y*S/C-2.346):
                bolt(m,(58*sign,y,z),(sign,0,0),.571,GOLD)
        # Una piccola targhetta a smalto con sette barre d'ottone in rilievo.
        m.box(GOLD,(sign*58.013,1.85,74.18),(9.311,5.095,.138),2.48,.051,9,SIDE)
        m.box(TEAL,(sign*58.074,1.85,74.18),(8.916,4.701,.137),2.29,.043,9,SIDE)
        for i,k in enumerate((.299,.739,1.359,.771,1.627,.939,.44)):
            m.box(GOLD,(sign*58.156,1.85+.883*(i-3),74.18),
                  (.277,2*k,.082),.135,.038,4,SIDE)
        # Griglie alle estremità della barra d'ascolto. La striscia di
        # gomma interna resta visibile lungo il bordo inferiore di ogni asola.
        x=40.976*sign
        m.box(TEAL,(x,-35.493,74.215),(22.738,4.479,.247),.451,.102,5,FRONT)
        for i in range(-10,11):
            a=x+.828*i
            m.box(DARK,(a,-35.63,74.215),(.512,2.947,.149),.247,.062,4,FRONT)
            m.box(RUBBER,(a,-35.705,74.24),(.321,2.722,.051),.159,steps=4,rotation=FRONT)
        for edge in (-1,1):
            bolt(m,(x+edge*10.108,-35.603,74.215),(0,-1,0),.403)
            bolt(m,(x+edge*10.108,-35.459,68.292),(0,-1,0),.426)
    for z,slot,h in ((71.34,GOLD,.278),(70.956,RUBBER,.364),(65.524,TEAL,.409)):
        m.box(slot,(0,-35.55,z),(107.56,h,.263),h*.462,.065,4,FRONT)


def wrist(m):
    # Canali affossati sotto le due impunture. Il centro cede leggermente
    # sotto il peso dei polsi, le estremità si richiudono sui tappi.
    seams=(17*tau/100,33*tau/100)
    def cover(x,a,t=0):
        c,s=cos(a),sin(a)
        y=2.76*copysign(abs(c)**.79,c)
        z=1.235*copysign(abs(s)**.78,s)
        z-=sum(.058*exp(-((a-line)/.078)**2) for line in seams)
        z-=max(s,0)*(.101*exp(-((x-18)/13)**2)+.087*exp(-((x+14)/9)**2))
        return x,-33.945+y*(1-.29*t),78.19+z*(1-.58*t)
    sections=[]
    for i in range(-93,94):
        a=max(abs(i)-84,0)*pi/18
        x=copysign(min(abs(i),84)*52.8/84+.984*sin(a),i)
        sections.append([cover(x,j*tau/100,1-cos(a)) for j in range(100)])
    m.loft(LEATHER,sections)
    for a in seams:
        for i in range(164):
            x=(i-81.5)*105.6/164
            path=[]
            for dx,dz,r in ((-.271,-.087,.026),(-.198,.013,.036),
                            (0,.033,.036),(.198,.013,.036),(.271,-.087,.026)):
                _,y,z=cover(x+dx,a)
                path.append((x+dx,y,z+dz,r))
            m.tube(PAPER,path,6)
    for side in (-1,1):
        x=side*53.979
        m.box(DARK,(x,-33.7,77.924),(5.466,2.383,.651),1.174,.271,8,SIDE)


def cabinet(m):
    for side in (-1,1):
        pedestal(m,side)
    beam(m)
    shell(m)
    wrist(m)
