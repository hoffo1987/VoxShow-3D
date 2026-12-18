"""Calotta e comandi di SM_Mouse. X a destra, Y verso i tasti, Z dal tappetino."""

from math import cos, exp, pi, sin, sqrt, tau

from mathutils import Vector
from regia import BLUE, COPPER, DARK, GOLD, PAPER, RED, RUBBER, STEEL, TEAL


def bell(t):
    return exp(-t*t)


def crown(u, v):
    """Dal quadrato all'ovale. Spalle piene all'indice, arco più stretto al polso."""
    p = 2.59+.59*sin(pi*max(-.5,min(v,.5)))
    x = u * (1-.5*abs(v)**p)**(1/p)
    y = v * (1-.5*abs(u)**p)**(1/p)
    width = 2.936 + .32*bell((y+.44)/.35) + .21*bell((y-.61)/.34)
    # La sella del pollice è più scavata del fianco del mignolo.
    across = width*x + .094*x*x*bell((y-.07)/.47)
    edge = 1.22+.26*y+(.61+.36*bell((y+.32)/.6)-.16*x)*(1-y*y)
    arch = sqrt(max(0,(1-u*u)*(1-v*v)))
    rise = 1.78-y+.06*(1-y*y)
    hollow = .125*bell((abs(x)-.505)/.233)*bell((y-.65)/.3)
    return across, 5.385*y-.208*min(y,0)**2, edge + rise*arch - hollow


def rim(u, v, t):
    """Sezione verticale dello zoccolo. Il pollice riposa sulla parte svasata."""
    x,y,z = crown(u, v)
    lip = bell((y-.26)/2.78)
    thumb = lip if x < 0 else 0
    ease = (1-t)**3
    flare = .1386*ease*thumb-(.061*lip+.081*thumb)*sin(t*pi)
    return x*(1+flare), y*(1+.004*ease), .604+(z-.604)*t


def rectangle(nx, ny):
    """Bordo antiorario della griglia, con ogni spigolo condiviso una volta."""
    return (list(range(nx-1)) + [j*nx+nx-1 for j in range(ny-1)]
            + [ny*nx-1-i for i in range(nx-1)] + [j*nx for j in range(ny-1,0,-1)])


def grid(m, slot, points, nx, flip=False):
    first = len(m.vertices)
    m.vertices.extend(Vector(p) for p in points)
    for j in range(len(points)//nx-1):
        for i in range(nx-1):
            k = first+j*nx+i
            quad = (k,k+1,k+1+nx,k+nx)
            m.face(quad[::-1] if flip else quad,slot,True)
    return [first+i for i in rectangle(nx,len(points)//nx)]


def bridge(m, slot, lower, upper):
    for i in range(len(lower)):
        m.face((lower[i-1],lower[i],upper[i],upper[i-1]),slot,True)


def hull(m):
    nx,ny = 49,65
    coords = [(.99991*sin(pi*(i/(nx-1)-.5)),.99991*sin(pi*(j/(ny-1)-.5)))
              for j in range(ny) for i in range(nx)]
    contour = [coords[i] for i in rectangle(nx,ny)]
    top = grid(m,DARK,[crown(*pt) for pt in coords],nx)
    # Filetto d'ottone fra il fondo rigido e il rivestimento in gomma del fianco.
    def foot(k,z):
        return [(x*k,y*k,z) for x,y,_ in (rim(*pt,0) for pt in contour)]

    prev = list(range(len(m.vertices),len(m.vertices)+len(contour)))
    m.vertices.extend(Vector(p) for p in foot(.917,.146))
    hub = len(m.vertices)
    m.vertices.append(Vector((0,0,.146)))
    for i,k in enumerate(prev):
        m.face((hub,k,prev[i-1]),DARK)
    def row(ink,points):
        nonlocal prev
        cur = list(range(len(m.vertices),len(m.vertices)+len(points)))
        m.vertices.extend(Vector(p) for p in points)
        bridge(m,ink,prev,cur)
        prev = cur
    for tint,k,z in ((DARK,.94,.158),(DARK,.967,.199),(DARK,.986,.264),
                     (DARK,.995,.326),(DARK,.997,.385),(RUBBER,.99,.404),
                     (GOLD,.995,.426),(GOLD,.998,.469),(RUBBER,.994,.486),
                     (DARK,.999,.516),(DARK,1.,.604)):
        row(tint,foot(k,z))
    for j in range(1,21):
        row(RUBBER,[rim(*pt,j/21) for pt in contour])
    bridge(m,RUBBER,prev,top)


def cover(m, slot, local, nx, ny):
    """Gusci pieni con bordo arrotondato che si richiude sotto ogni paletta."""
    def steps(n):
        return [0.,.005,.014]+[.026+.948*i/n for i in range(n+1)]+[.986,.995,1.]
    us,vs = steps(nx),steps(ny)
    points = []
    floor = []
    for v in vs:
        for u in us:
            x,y,z = crown(*local(u,v))
            du,dv = min(u,1-u), min(v,1-v)
            f = min(du/.023,1)*min(dv/.016,1)
            roll = .061*sqrt(max(0,f*(2-f)))
            points.append((x,y,z+.065+roll))
            floor.append((x*.997,y*.997,z-.042))
    upper = grid(m,slot,points,len(us))
    lower = grid(m,slot,floor,len(us),True)
    bridge(m,slot,lower,upper)


def seam(u):
    return .017+.19*u*u+.058*u


def spread(v):
    return .127+.083*bell((v-.493)/.292)


def panels(m):
    def back(i,j):
        u = 1.999*i-.9995
        return u,-.9995+(seam(u)+.9925)*j
    cover(m,TEAL,back,52,36)
    for side in (-1,1):
        def blade(i,j):
            # I due angoli interni lasciano luce alla rotella anche a fondo corsa.
            w = spread(j)+.011
            k = i if side>0 else 1-i
            u = side*(w+(.9995-w)*k)
            v = seam(u)+.007
            return u,v+(.9995-v)*j
        cover(m,PAPER,blade,23,36)

    def spine(i,j):
        u = (2*i-1)*(spread(j)-.01)
        v = seam(u)+.009
        return u,v+(.9995-v)*j
    cover(m,DARK,spine,13,39)


def housing(m):
    hull(m)
    panels(m)

def tablet(m, slot, map_point, width, length, radius, bottom, top, bevel):
    """Tasto o mostrina con rilievo costante, anche sulla carena ricurva."""
    def loop(k, tuck, d):
        a,b = width/2-radius,length/2-radius
        return [map_point((i*a+(radius-tuck)*cos(t))*k,
                          (j*b+(radius-tuck)*sin(t))*k,d)
                for corner,(i,j) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for t in ((corner+s/6)*pi/2 for s in range(7))]

    rings = [loop(1.,0,bottom),loop(1.,0,top-bevel),loop(1.,.293*bevel,top-.293*bevel)]
    rings.extend(loop(k,bevel,top) for k in (1.,.97,.83,.68,.53,.38,.23,.08))
    m.loft(slot,rings)


def top_point(x,y,d):
    a,b,c = crown(x/3,y/5.385)
    return a,b,c+.126+d


def scroll(m):
    """Rullo metallico su anima nera con due anelli di presa e denti fresati."""
    center = (2.574,2.7)
    def frame(x,y,d):
        return top_point(x,center[0]+y+.324,d)
    tablet(m,RUBBER,frame,1.055,2.258,.408,-.091,.028,.022)
    y,z = center
    m.tube(DARK,[(x,y,z,r) for x,r in ((-.453,.88),(-.425,.956),(-.372,.971),
                                       (.372,.971),(.425,.956),(.453,.88))],64)
    for side in (-1,1):
        m.tube(GOLD,[(side*x,y,z,r) for x,r in
                     ((.247,.935),(.264,.981),(.296,.995),(.345,.995),
                      (.377,.974),(.393,.946))],84)
    m.rod(RUBBER,(-.269,y,z),(.269,y,z),.98,72)
    # Ogni scanalatura del tamburo forma una V poco profonda.
    n = 52
    def line(x,drift):
        return [(x,y+r*cos((i+d)*tau/n+drift),z+r*sin((i+d)*tau/n+drift))
                for i in range(n) for d,r in
                ((0.,.967),(.25,.999),(.39,1.009),(.72,1.009),(.85,.998))]
    m.loft(STEEL,[line(x,d) for x,d in ((-.22,0.),(-.177,.008),(0.,.039),
                                        (.177,.008),(.22,0.))])

    # Selettore di precisione subito dietro al rullo.
    def mode(x,y,d):
        return top_point(x,.965+y,d)
    tablet(m,RUBBER,mode,.766,1.002,.363,-.075,.055,.048)
    tablet(m,GOLD,mode,.645,.876,.31,.009,.094,.035)
    tablet(m,COPPER,mode,.52,.744,.246,.04,.143,.05)
    for j in range(3):
        points = [(*mode(x,(j-1)*.118,.148),.024) for x in (-.123,0.,.123)]
        m.tube(COPPER,points,8)
    for j in range(3):
        p = top_point((j-1)*.24,.354,0)
        x,y,z = p
        m.rod(RUBBER,(x,y,z-.03),(x,y,z+.024),.092,16)
        m.rod(BLUE if j==1 else STEEL,(x,y,z+.013),(x,y,z+.031),.055,16)


def flanks(m):
    # Le nervature si aprono a ventaglio verso il basso. Il pollice trova
    # posto davanti alla ghiera mentre il mignolo si appoggia sull'altra costa.
    for side in (-1,1):
        for j in range(32):
            start = -.762+j*.046
            extent = (.35+.47*(1-bell((start-.126)/.376))) if side<0 else .798
            path = []
            for k in range(15):
                f = k/14
                t = .058+(extent-.058)*f
                v = start + .112*t + .04*sin(t*pi)
                x,y,z = rim(side,v,t)
                path.append((x,y,z,.009+.019*sin(pi*f)**.46))
            m.tube(RUBBER,path,8)

    # La sagoma dell'inserto sotto i tasti asseconda la curvatura della scocca.
    def left(v,t,x,h,d):
        u,y,z = rim(-1,v-x/4.24,t+h/1.63)
        return u-d,y,z
    for v in (.205,.477):
        def pad(x,h,d):
            return left(v,.701,x,h,d)
        tablet(m,RUBBER,pad,1.116,.59,.274,-.091,.051,.041)
        tablet(m,GOLD,pad,1.031,.497,.232,.006,.117,.037)
        tablet(m,TEAL,pad,.93,.411,.192,.065,.187,.055)
        sign = 1 if v<.4 else -1
        for direction in (-1,1):
            m.tube(PAPER,[(*pad(sign*(.094-.177*t),direction*t*.105,.187),.025)
                          for t in (0.,.5,1.)],8)
    def bed(x,h,d):
        return left(-.116,.698,x,h,d)
    tablet(m,DARK,bed,1.44,.828,.358,-.084,.055,.045)
    # Per scorrere in orizzontale la traccia audio il pollice trova un secondo rullo.
    x,y,z = bed(0,0,-.262)
    m.rod(DARK,(x,y,z-.328),(x,y,z+.328),.566,52)
    for side in (-1,1):
        m.tube(GOLD,[(x,y,z+side*h,r) for h,r in
                     ((.172,.557),(.203,.591),(.259,.591),(.277,.558))],52)
    for j in range(40):
        a = j*tau/40
        u,v = x+.569*cos(a),y+.569*sin(a)
        m.rod(STEEL,(u,v,z-.178),(u,v,z+.178),.028,8)


def signature(m):
    # Le sette barre seguono la curvatura del carter. Sporgenza 0,14 mm.
    for i,height in enumerate((.27,.52,1.025,.645,.827,.44,.28)):
        def inlay(x,y,d):
            return top_point((i-3)*.214+x,-3.18+y,d)
        tablet(m,GOLD,inlay,.114,height,.053,-.046,.014,.011)


def charge(m):
    """Presa tipo C sotto il naso, con sede isolante e contatti sulla linguetta."""
    face = (-90,0,0)
    m.box(DARK,(0,5.344,.94),(1.34,.739,.159),.362,.045,10,face)
    m.box(RUBBER,(0,5.4,.94),(1.12,.53,.064),.251,.024,10,face)

    def lip(y,r):
        return [(side*.285+r*cos(t),y,.94-r*sin(t))
                for side in (1,-1) for t in ((j/16-.5+(side<0))*pi for j in range(17))]
    def bezel(slot,profile):
        m.loft(slot,[lip(y,r) for y,r in profile],closed=True)
    bezel(RUBBER,((5.383,.274),(5.456,.274),(5.508,.251),(5.525,.212),
                  (5.523,.18),(5.396,.18)))
    bezel(STEEL,((5.419,.195),(5.524,.195),(5.541,.182),(5.541,.165),
                 (5.529,.154),(5.419,.154)))
    m.box(DARK,(0,5.447,.94),(.636,.087,.109),.04,.012,6,face)
    for i in range(12):
        for side in (-1,1):
            m.box(GOLD,((i-5.5)*.049,5.47,.94+.042*side),(.028,.019,.066),
                  .007,steps=2,rotation=face)


def controls(m):
    scroll(m)
    signature(m)
    flanks(m)
    charge(m)

def runners(m):
    # Le quattro pastiglie hanno il bordo rialzato, così una cucitura del
    # tappetino non le aggancia. Soltanto la parte piana inferiore è a zero.
    for side in (-1,1):
        for end in (-1,1):
            angle = -side*end*(27 if end<0 else 13)
            y = -3.49 if end<0 else 3.842
            x = side*1.135
            m.box(RUBBER,(x,y,.141),(2.238,.827,.103),.397,.034,9,(0,0,angle))
            m.box(PAPER,(x,y,.056),(2.09,.679,.112),.329,.046,9,(0,0,angle))
            x,y = side*2.176,end*1.848
            m.rod(RUBBER,(x,y,.161),(x,y,.124),.232,32)
            m.tube(STEEL,[(x,y,h,r) for h,r in
                          ((.151,.179),(.118,.179),(.092,.155),(.087,.132))],24)
            for roll in (-30,60):
                m.box(DARK,(x,y,.084),(.196,.054,.024),.023,.008,3,(0,0,roll))


def sensor(m):
    # Il diaframma è arretrato rispetto alla ghiera protettiva e ai pattini.
    m.box(RUBBER,(0,0,.142),(2.1,2.1,.112),.817,.043,9)
    m.collar(TEAL,(0,0,.099),(0,0,1),.974,.72,.061,64)
    m.collar(GOLD,(0,0,.079),(0,0,1),.817,.787,.038,64)
    m.rod(DARK,(0,0,.115),(0,0,.083),.687,64)
    m.collar(RUBBER,(0,0,.095),(0,0,1),.521,.368,.087,48)
    m.collar(STEEL,(0,0,.074),(0,0,1),.393,.334,.036,48)
    m.rod(RUBBER,(0,0,.095),(0,0,.079),.345,48)
    m.tube(TEAL,[(0,0,h,r) for h,r in ((.09,.23),(.07,.22),(.059,.174),(.052,.105))],36)
    m.rod(RED,(0,0,.062),(0,0,.046),.091,24)
    m.rod(PAPER,(-.114,.09,.08),(-.114,.09,.049),.03,12)
    for i in range(12):
        t = i*tau/12
        m.box(PAPER,(.901*cos(t),.901*sin(t),.066),(.084,.027,.02),
              .011,steps=2,rotation=(0,0,30*i))


def underside_controls(m):
    # Interruttore a slitta con tre rilievi e punto verde visibile a lato.
    m.box(RUBBER,(1.637,.264,.141),(.798,1.571,.104),.379,.036,8)
    m.box(TEAL,(1.637,.264,.104),(.649,1.375,.054),.311,.018,8)
    m.box(COPPER,(1.637,.025,.089),(.566,.819,.088),.281,.034,8)
    for j in range(3):
        m.box(COPPER,(1.637,.025+(j-1)*.135,.045),(.382,.064,.043),.028,.018,4)
    m.rod(BLUE,(1.637,.709,.108),(1.637,.709,.073),.099,16)
    m.box(PAPER,(1.637,1.267,.141),(.034,.219,.026),.016,steps=3)
    m.collar(PAPER,(1.637,-.768,.142),(0,0,1),.114,.079,.023,24)

    # Associazione a tre canali. Cifre a tratto pieno leggibili dal fondo.
    m.rod(RUBBER,(-1.688,-.198,.161),(-1.688,-.198,.097),.469,48)
    m.tube(TEAL,[(-1.688,-.198,z,r) for z,r in
                 ((.131,.401),(.089,.397),(.067,.37),(.054,.331))],48)
    m.collar(GOLD,(-1.688,-.198,.066),(0,0,1),.237,.205,.037,28)
    for j,strokes in enumerate(("bc","abged","abgcd")):
        x = -1.688-(j-1)*.429
        m.rod(BLUE if j==0 else RUBBER,(x,.541,.164),(x,.541,.114),.069,16)
        for k,letter in enumerate("abcdefg"):
            if letter in strokes:
                dx = (0,-1,-1,0,1,1,0)[k]
                dy = (2,1,-1,-2,-1,1,0)[k]
                w,h = (.029,.145) if dx else (.142,.029)
                m.box(PAPER,(x+dx*.078,.948+dy*.082,.139),(w,h,.025),.01)

    # Coperchio del vano ricevitore, con unghia di apertura e verso di scorrimento.
    m.box(RUBBER,(0,-2.015,.15),(2.917,1.361,.07),.446,.021,8)
    m.box(DARK,(0,-2.015,.124),(2.784,1.23,.066),.401,.023,8)
    for i in range(3):
        m.box(RUBBER,(0,-1.749-.126*i,.086),(1.003,.055,.038),.025,.014,5)
    for side in (-1,1):
        m.rod(PAPER,(0,-2.375,.086),(side*.168,-2.212,.086),.021,8)
    # Striscia di matricola incassata con riferimenti agli estremi.
    m.box(TEAL,(0,2.341,.158),(3.55,.877,.092),.171,.026,6)
    for i in range(43):
        w = (.022,.031,.048,.052,.025,.022,.043)[(i*i+5*i+2)%7]
        m.box(PAPER,((i-21)*.071,2.358,.111),(w,.458 if i%7 else .55,.026))


def sole(m):
    runners(m)
    sensor(m)
    underside_controls(m)
