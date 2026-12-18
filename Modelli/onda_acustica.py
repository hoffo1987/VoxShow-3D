"""Anello di legno curvato, cuscino acustico, orlo e quindici doghe a onda."""

from math import cos, sin, pi, tau, sqrt, exp, dist

from sospensione_nuvola import (INK, BRASS, DARK, FELT, FABRIC, GOLD, RUBBER,
                               LINING, PIPING, WOOD, WALNUT, rim, rounded, turn)


def wave(i):
    swell = cos(i*pi/14)**2
    return (13.4*i,13*sin(i*pi/7)*(1-.64*swell),3.84+2.36*swell,38+57*swell)


def surround(m):
    # Le fasce si appoggiano a un telaio a sezione cava. La fibra gira
    # lungo lo sviluppo rettificato della curva, anche presso la battuta.
    def moulding(slot,profile):
        points = rounded(96.,45.5,15,0,15)
        u = [0.]
        for p,q in zip(points,points[1:]+points[:1]):
            u.append(u[-1]+dist(p,q)/100.)
        m.mouldings.append((len(m.faces),u,profile))
        rim(m,slot,profile,n=15)
    moulding(WOOD,((13.677,-22),(14.107,-21.942),(14.662,-21.594),
                   (14.947,-21.188),(15,-20.777),(15,-19.391),(14.99,-19.195),
                   (14.928,-19.029),(14.862,-18.919),(14.874,-17.869),
                   (14.968,-17.723),(15,-17.608),(15,-14.859),
                   (14.902,-14.493),(14.592,-14.184),(14.063,-14),
                   (7.214,-14),(6.446,-14.343),(6.174,-14.998),
                   (6.174,-20.945),(6.556,-21.733),(7.117,-22)))
    moulding(WALNUT,((14.82,-18.97),(15.036,-18.95),(15.176,-18.826),
                     (15.2,-18.714),(15.2,-18.094),(15.147,-17.941),
                     (14.992,-17.831),(14.826,-17.831)))
    for z in (-19.183,-17.599):
        rim(m,BRASS,((14.962,z-.091),(15.036,z-.072),(15.048,z+.051),(14.958,z+.094)),15)
    rim(m,INK,((12.133,-22.373),(12.47,-22.199),(12.485,-21.945),
               (12.242,-21.747),(7.188,-21.703),(7.204,-22.375)))
    # Al cambio di raggio un giunto scuro interrompe la fascia curva.
    for sign in (-1,1):
        for x in (-95.854,95.854):
            for z,h in ((-20.376,2.426),(-16.101,2.766)):
                m.box(DARK,(x,sign*60.495,z),(.102,.054,h),.023,.014,2)


def infill(m):
    # Elementi affiancati nel vano fra i due longheroni.
    for k in range(4):
        x = (k-1.5)*50.819
        m.box(LINING,(x,0,-18.322),(50.767,102.649,6.391),4.52,1.416,7)
        for t in (-1,1):
            m.box(FELT,(x+19.631*t,0,-18.362),(1.307,102.857,6.597),.636,.353,4)


def roll(q):
    return 2.639-sqrt(max(0,2.639**2-max(0,q)**2))


def surface(x,y):
    # Il bordo della suola in feltro preme sulla tela. La fodera in
    # tensione richiama il tessuto verso la cucitura.
    idx = max(-7,min(7,round(x/13.4)))
    px,py,w,h = wave(idx)
    axial = max(0,abs(y-py)-.5*(h-w))
    d = sqrt((x-px)**2+axial**2)-.5*w
    pressure = .122*exp(-max(0,d*.614)**2)
    tension = .059*sin(1.678*x+y*.34)*exp(-((abs(y)-51.491)*.627)**2)
    r = sqrt(max(0,abs(x)-95.5)**2+max(0,abs(y)-45.)**2)
    return -26.498+pressure+tension+roll(r-8.361)


def cushion(m):
    # Le coste della fodera seguono gli archi dei quattro angoli. Sezione
    # trasversale in YZ, dal fianco sinistro al destro lungo X.
    rim(m,FELT,((10.387,-23.069),(11.021,-22.956),(11.638,-22.599),
                (11.914,-22.215),(12,-21.643),(11.931,-21.221),
                (10.987,-19.427),(10.517,-19.268),(5.112,-19.268),
                (4.883,-22.79),(5.187,-23.069)),14)
    right = [0]
    for i in range(8):
        px,_,w,_ = wave(i)
        for v in (-5.566,-.5*w-.877,0,.5*w+.877,5.566,6.7):
            if px+v>0:
                right.append(px+v)
    right.extend((102.451,103.813,104.406,105.128,105.696,106.122,106.355,106.477,106.5))
    xs = [-x for x in right[:0:-1]]+right
    rings = []
    for x in xs:
        depth = 45.+sqrt(max(0,11**2-max(0,abs(x)-95.5)**2))
        edge = 56-depth
        samples = [j*2.687 for j in range(19)]
        samples.extend((50.166,51.271,52.208,52.604,53.151,53.893,54.742,55.348,55.727,55.928,56.))
        arc = [-v for v in samples[:0:-1]]+samples
        ring = [(x,y*(1-edge/56),surface(x,y*(1-edge/56))) for y in arc]
        # Le chiusure salgono dritte sotto il telaio prima di ripiegare.
        ring += [(x,depth,-22.789),(x,depth-.172,-22.494),(x,depth-.582,-22.313),
                 (x,-depth+.582,-22.313),(x,-depth+.172,-22.494),(x,-depth,-22.789)]
        rings.append(ring)
    m.loft(FABRIC,rings)
    # I due lati hanno molti vertici allineati. Si chiude verso il centro
    # per evitare triangoli degeneri nell'esportazione della superficie tesa.
    caps = m.faces[-2:]
    del m.faces[-2:]
    del m.surface[-2:]
    for poly in caps:
        center = len(m.vertices)
        m.vertices.append((m.vertices[poly[0]]+m.vertices[poly[len(poly)//2]])*.5)
        m.vertices[center].z = -23.133
        m.vertices[center].y = 0.
        for i,j in zip(poly,poly[1:]+poly[:1]):
            m.face((i,j,center),FABRIC)


def seam(m):
    # Cordoncino nel canale e impuntura di contenimento sul lato esterno.
    border = (95.5,45.)
    rim(m,FELT,[(7.56+.296*cos(a),-26.372+.219*sin(a))
                for a in (i*tau/10 for i in range(10))],17,base=border)
    rim(m,PIPING,[(7.56+.177*cos(a),-26.538+.142*sin(a))
                  for a in (i*tau/9 for i in range(9))],17,base=border)
    pts = rounded(*border,8.209,0,8)
    for p,q in zip(pts,pts[1:]+pts[:1]):
        count = max(1,round(dist(p,q)/1.52))
        for i in range(count):
            path = []
            for t,h in ((.043,.093),(.187,-.054),(.79,-.054),(.904,.093)):
                x,y = (u+(v-u)*(i+t)/count for u,v in zip(p[:2],q[:2]))
                path.append((x,y,surface(x,y)+h,.063))
            m.tube(PIPING,path,5)
    # Linguetta tessuta sulla gola anteriore fra i due listelli centrali.
    m.box(FELT,(-6.679,-50.423,-26.569),(6.721,3.319,.357),.322,.145,5)
    m.label(-6.679,-50.428,-26.757,6.314,2.953,True)


def button(m,x,y,phase):
    # La testa a esagono incassato resta a filo del listello.
    turn(m,DARK,x,y,-27.759,[(-.089,.968),(.01,.979),(.043,.908)],20,down=True)
    turn(m,BRASS,x,y,-27.759,[(.033,.853),(.079,.911),(.128,.841),(.191,.674),
                            (.191,.47),(.166,.397),(.047,.397)],24,down=True,cap=False)
    turn(m,DARK,x,y,-27.804,[(0,.464),(.059,.463)],20,down=True)
    m.loft(GOLD,[[(x+cos(phase-k*tau/6)*r,y+sin(phase-k*tau/6)*r,z) for k in range(6)]
                 for z,r in ((-27.923,.494),(-27.95,.454),(-27.95,.349),(-27.931,.301),(-27.844,.302),(-27.832,.438))],
           False,closed=True)


def slats(m):
    for i in range(-7,8):
        x,y,w,h = wave(i)
        wood = WALNUT if abs(i)>=5 else WOOD
        def capsule(slot,stations,n=9):
            rings = []
            for radius,z in stations:
                rings.append([(x+radius*cos(a),y+sign*(h-w)/2+radius*sin(a),z)
                              for sign in (-1,1)
                              for a in ((-1+j/n+(sign+1)*.5)*pi for j in range(n+1))])
            m.loft(slot,rings)
        r = w*.5
        capsule(FELT,((r+.529,-26.994),(r+.691,-26.891),(r+.74,-26.662),
                      (r+.702,-26.488),(r+.536,-26.107)))
        capsule(RUBBER,((r+.045,-27.13),(r+.19,-27.059),(r+.216,-26.976),
                        (r+.114,-26.812)))
        # La luce si posa prima sul bisello e poi sulla faccia in noce.
        start = len(m.vertices)
        capsule(wood,((r-.456,-27.799),(r-.329,-27.793),(r-.171,-27.726),
                      (r-.049,-27.598),(r,-27.473),(r,-27.173),
                      (r-.032,-27.084),(r-.127,-27.03),(r-.246,-26.931)),13)
        m.staves.append((range(start,len(m.vertices)),x,i*.134))
        for sign in (-1,1):
            button(m,x,y+sign*(h-w)*.5,i*.724+sign*.423)
