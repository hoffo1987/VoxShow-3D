"""Archetto a due guide e forcelle delle cuffie 049, in centimetri prima della posa."""

from math import cos, pi, radians, sin, tau

from ascolto import BLACK, BRASS, CENTER, FELT, LEATHER, STEEL, WOOD, leather_cover


RADIUS = 8.46
TILT = radians(11.707)


def pad(t, y, h):
    """Le due coste a ±6,5 mm appoggiano sulla sella nel tratto centrale."""
    # Si assottiglia solo l'ultimo tratto prima di entrare nel morsetto.
    end = max(0., (abs(t)-.655)/.9158)
    taper = end*end*(3-2*end)
    y *= 1-.17*taper
    # Sotto il pattino la fascia si schiaccia e arretra. Le molle in acciaio
    # scorrono davanti alla pelle, senza riemergere dalla cucitura laterale.
    h *= 1-.817*taper
    h -= .559*taper
    # Grinze raccolte sotto il cordoncino. La zona d'appoggio resta liscia.
    pressure = max(0., -h-.28) * min(1., max(0., (abs(y)-.76)*2.1))
    phase = 59*t+1.23*sin(9*t+.8*y)+y*.82+sin(11*t+3.1*h)
    fold = (.5+.5*cos(phase))**3
    h += pressure*((.101+.065*sin(6*t+y))*(fold-.31)+.032*sin(28*t+y))
    return (RADIUS+h)*sin(t), y, 21.69+(8.83+h)*cos(t)


def cushion_band(m):
    # Sezione del risvolto. La gola tra le due coste percorre l'intero rivestimento.
    half = ((.24,-.758), (.421,-.796), (.578,-.815), (.65,-.82),
            (.769,-.814), (.953,-.788), (1.164,-.738), (1.329,-.666),
            (1.451,-.633), (1.521,-.64), (1.657,-.634), (1.746,-.594),
            (1.839,-.49), (1.906,-.368), (1.903,-.21), (1.873,-.043),
            (1.816,.072), (1.692,.141), (1.54,.155), (1.171,.175), (.67,.19))
    profile = ([(0,-.741)] + list(half) + [(0,.197)]
               + [(-y, h) for y, h in reversed(half)])
    sections = [[pad(i*pi/180, y, h) for y, h in profile] for i in range(-90, 91)]
    cover = leather_cover(m, sections, False)
    for sign in (-1, 1):
        # Bordino a filetto e due impunture indipendenti, con entrata e uscita
        # sotto la pelle. I tratti superiori e inferiori non hanno punti in comune.
        for slot, y, h, radius in ((LEATHER, 1.902, -.214, .071), (FELT, 1.876, -.367, .038)):
            m.tube(slot, [(*pad(i*pi/112, y*sign, h), radius) for i in range(-56,57)], 8)
        for y, h, direction in ((1.553,.156,1), (1.461,-.633,-1)):
            for i in range(-32,32):
                path = []
                for dt, lift in ((.08,-.034), (.199,.009), (.57,.012), (.779,-.04)):
                    t = (i+dt)*.0451
                    path.append((*pad(t, sign*y, h+direction*lift), .022))
                m.tube(BRASS, path, 5)
    return cover


def bow(t, y, h):
    return (RADIUS+h)*sin(t), y, 21.36+(11.36+h)*cos(t)


def bridge(m):
    # Molla in acciaio trattenuta dalla traversa. Le guide attraversano i
    # due foderi laterali e terminano dentro le boccole del cursore.
    for sign in (-1, 1):
        m.tube(STEEL, [(*bow(i*pi/120, sign*1.287, 0), .179)
                       for i in range(-59,60)], 14)
    # Il terzo appoggio del modello disteso è la bombatura della traversa.
    # Il bordo delle ghiere in ottone rimane arretrato rispetto al piano.
    ledge = (8.40035276-32.8*sin(TILT))/cos(TILT)
    section = ((-1.742,-.035),(-1.707,-.174),(-1.593,-.252),(-1.41,-.264),
               (-.89,-.254),(0,-.218),(.89,-.254),(1.41,-.264),(1.593,-.252),
               (1.713,-.174),(1.759,-.035),(ledge,.08),(1.743,.18),(1.654,.238),
               (1.372,.264),(.827,.292),(0,.308),(-.827,.292),(-1.372,.264),
               (-1.654,.238),(-1.737,.17))
    for center, width, slot, count, factor in (
            (0.,.407,BLACK,44,1.), (-.391,.019,BRASS,3,1.017), (.391,.019,BRASS,3,1.017),
            (-.344,.007,STEEL,2,1.011), (.344,.007,STEEL,2,1.011)):
        m.loft(slot, [[bow(center+width*(i*2/count-1), y*factor, h*factor)
                       for y, h in section] for i in range(count+1)])
    # Inserto di noce curvo racchiuso fra i due fermi con testa a taglio.
    def plaque(slot, width, depth, span):
        border = ((-width,.245),(-width,.29),(-width+.036,depth-.008),
                  (-width+.091,depth),(width-.091,depth),(width-.036,depth-.008),
                  (width,.29),(width,.245))
        m.loft(slot, [[bow(span*i/18, y, h) for y, h in reversed(border)]
                      for i in range(-18,19)])
    plaque(BRASS,.962,.336,.316)
    plaque(WOOD,.897,.354,.301)
    for i, size in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
        a = (i-3)*.035
        m.rod(BRASS,bow(a,-.569*size,.362),bow(a,.569*size,.362),.058,10)
    for side in (-1,1):
        a = side*.235
        m.rod(FELT, bow(a,0,.341),bow(a,0,.374),.236,22)
        m.tube(STEEL, [(*bow(a,0,h),r) for h,r in ((.366,.197),(.397,.197),(.425,.163))],22)
        m.rod(FELT,bow(a-.012,-.111,.427),bow(a+.012,.111,.427),.027,6)


def axle(m, side, sign):
    # Le boccole non interferiscono con la fila di comandi sul lato frontale.
    x = side*RADIUS

    def axis(t):
        return x, t*sign, CENTER

    m.tube(FELT, [(*axis(d),r) for d,r in (
        (4.064,.532),(4.213,.657),(4.356,.667),(4.488,.623),(4.524,.563))], 32)
    m.collar(STEEL, axis(4.451), (0,1,0), .666,.386,.092,32)
    m.tube(BLACK, [(*axis(d),r) for d,r in (
        (4.478,.549),(4.537,.615),(4.698,.648),(4.937,.64),
        (5.038,.612),(5.142,.543),(5.198,.476))],36)
    m.collar(BRASS, axis(5.049), (0,1,0), .628,.516,.093,32)
    # Rasamento metallico dietro la battuta in gomma.
    m.rod(STEEL, axis(5.146), axis(5.248), .473, 32)
    # Labbro di appoggio sul rack, a quota di posa zero alla sommità del perno.
    m.loft(FELT, [[(x+sign*r*sin(a),d*sign,CENTER+r*cos(a))
                   for a in (i*tau/32 for i in range(32))]
                  for d,r in ((5.189,.468),(5.218,.507),(5.286,.501),(5.34,.48),
                              (5.331,.366),(5.296,.337),(5.187,.337))], closed=True)
    m.collar(BRASS, axis(5.286), (0,1,0), .334,.187,.088,28)
    m.collar(STEEL, axis(5.304), (0,1,0), .26,.133,.039,6)
    m.rod(FELT, axis(5.224),axis(5.286),.137,6)


def yoke(m, side):
    # Arco a sezione variabile con filetto in ottone sulla faccia esterna.
    # Il raggio interno non scende sotto 4,40 cm nel piano dei perni.
    for slot, center, w, h in ((BLACK,0.,.315,.211), (BRASS,side*.312,.033,.066)):
        rings = []
        for i in range(61):
            a = i*pi/60
            bulge = .162*cos(a)**10+.126*sin(a)**12
            profile = ((.72,-1),(.94,-.77),(1,-.38),(1,.38),(.94,.77),(.72,1),
                       (-.72,1),(-.94,.77),(-1,.38),(-1,-.38),(-.94,-.77),(-.72,-1))
            ring = []
            for u, v in profile:
                x = side*RADIUS+(center+w*u)*(1+bulge)
                r = h*v*(1+bulge)
                ring.append((x,(4.761+r)*cos(a),CENTER+(5.697+r)*sin(a)))
            rings.append(ring)
        m.loft(slot, rings)
    for sign in (-1,1):
        axle(m,side,sign)


def channel_mark(m, side):
    # Le lettere S e D guardano lo stesso verso dei comandi. Una seconda
    # marcatura sul fianco resta leggibile a cuffia appesa di taglio.
    if side < 0:
        shape = ((.183,.223),(.086,.257),(-.082,.257),(-.181,.213),
                 (-.194,.118),(-.145,.044),(.125,-.038),(.178,-.091),
                 (.176,-.191),(.098,-.25),(-.075,-.25),(-.188,-.21))
    else:
        shape = ((-.155,-.221),(-.155,.259),(.023,.259),(.131,.218),
                 (.183,.112),(.183,-.098),(.126,-.21),(.02,-.251),(-.155,-.251))
    x, z = side*RADIUS, 22.045
    for front in (False,True):
        def place(t, u=0, h=0):
            if front:
                return x+u, -2.046-t, z+h
            return x+side*(.668+t), side*u, z+h
        for slot, profile in ((FELT, ((-.09,.52),(.017,.52),(.052,.48))),
                              (BRASS, ((.031,.463),(.068,.472),(.094,.44))),
                              (BLACK, ((.085,.394),(.112,.387)))):
            m.tube(slot, [(*place(d),r) for d,r in profile],24)
        m.tube(BRASS, [(*place(.116,u,h),.043) for u,h in shape],8)
    # Sul lato sinistro i tre puntini rialzati distinguono al tatto la calotta.
    if side < 0:
        for i in range(-1,2):
            m.rod(STEEL, (x-.657,.777+.169*i,z-.18), (x-.72,.777+.169*i,z-.18), .061,10)


def slider(m, side):
    x = side*RADIUS
    # Il fondello abbraccia il colmo della forcella. Il guscio superiore
    # serra insieme il bordo della fascia e le due guide telescopiche.
    for slot, h, dx, dy, dz, r, roll in (
            (BLACK,20.894,1.083,2.139,.645,.406,.161),
            (STEEL,21.173,1.175,2.616,.159,.412,.066),
            (FELT,21.295,1.147,3.319,.235,.391,.099),
            (BLACK,21.954,1.365,4.114,1.291,.518,.246),
            (BRASS,21.503,1.39,4.12,.113,.52,.034),
            (FELT,22.605,1.195,3.994,.237,.364,.088)):
        m.box(slot, (x,0,h), (dx,dy,dz), r,roll,6)
    m.box(FELT, (side*7.796,0,22.07), (.227,3.575,1.158), .096,.085,4)
    channel_mark(m, side)
    for sign in (-1,1):
        # Controplacca esterna, perno svasato e piccola cava a croce.
        y = 1.29*sign
        def lateral(d):
            return x+side*d,y,22.023

        m.rod(FELT, lateral(.659), lateral(.704), .329, 24)
        m.tube(BRASS, [(*lateral(d),r) for d,r in ((.696,.268),(.729,.268),(.769,.226))], 24)
        for turn in (0., pi/2):
            a = turn+side*.248+sign*.47
            dy, dz = .143*cos(a), .143*sin(a)
            m.rod(FELT,(x+side*.771,y+dy,22.023+dz),(x+side*.771,y-dy,22.023-dz),.03,7)
        # Brevi pattini curvi, con battuta sulle due guide e parapolvere.
        for slot, profile in (
            (BLACK, ((1.461,.365),(1.442,.411),(1.412,.412),(1.398,.35),
                     (1.318,.35),(1.308,.337),(1.305,.31))),
            (BRASS, ((1.425,.398),(1.422,.426),(1.414,.426),(1.41,.393))),
            (BRASS, ((1.334,.337),(1.331,.371),(1.318,.371),(1.315,.331))),
            (FELT, ((1.313,.291),(1.296,.29),(1.292,.237),(1.287,.218)))):
            m.tube(slot, [(*bow(side*t,sign*1.287,0),r) for t,r in profile],20)
        # Tacche a passo costante lungo la guida. Quella di metà corsa è più larga.
        for i in range(7):
            a = side*(1.243-.036*i)
            w = .0073 if i==3 else .0041
            m.tube(BRASS if i==3 else BLACK,
                   [(*bow(a+da,sign*1.287,0),.19) for da in (-w,w)],16)


def link_wire(m, side):
    # Passacavi in asse con le sedi del cursore e del padiglione.
    def inlet(d):
        return side*RADIUS, 2.013+d, 22.095

    def outlet(d):
        return side*(9.087+.366*d), 2.012+.455*d, 19.167+.812*d

    for at in (inlet, outlet):
        for slot, profile in (
                (FELT, ((-.153,.224),(.087,.281),(.244,.281),(.318,.232),(.373,.214))),
                (BRASS, ((.161,.271),(.18,.297),(.23,.297),(.248,.273))),
                (BLACK, ((.336,.201),(.48,.191),(.5,.163),(.551,.156))),
                (FELT, ((.51,.157),(.573,.171),(.606,.163),(.677,.13)))):
            m.tube(slot, [(*at(d),r) for d,r in profile], 18)
    # L'ansa flessibile raccorda l'uscita in asse del cursore al manicotto inclinato.
    start, end = inlet(.611), outlet(.61)
    handle1 = inlet(2.291)
    handle2 = outlet(2.741)
    # Quattro fili per senso si incrociano sul nucleo della guaina.
    # Il riferimento locale è normale alla tangente della curva di Bézier.
    covers = [[] for _ in range(8)]
    knots = []
    turns, steps = 10, 24
    for i in range(turns*steps+1):
        u = i/(turns*steps)
        v = 1-u
        p = [a*v**3+3*b*v*v*u+3*c*v*u*u+d*u**3
             for a,b,c,d in zip(start,handle1,handle2,end)]
        if i%5 == 0:
            knots.append((*p,.079))
        dx,dy,dz = [(b-a)*v*v+2*(c-b)*u*v+(d-c)*u*u
                    for a,b,c,d in zip(start,handle1,handle2,end)]
        yz = (dy*dy+dz*dz)**.5
        length = (dx*dx+yz*yz)**.5
        normal = (0,dz/yz,-dy/yz)
        cross = (yz/length, -dy*dx/(length*yz), -dz*dx/(length*yz))
        roll = i*tau/steps
        for j, cord in enumerate(covers):
            sign = 1 if j<4 else -1
            a = sign*roll + j*pi/2
            r = .09+.011*sign*cos(4*roll)
            point = [k+r*(c*cos(a)+n*sin(a)) for k,c,n in zip(p,cross,normal)]
            cord.append((*point,.0104))
    m.tube(FELT,knots,12)
    for cord in covers:
        m.tube(FELT,cord,5)


def headband(m):
    wrap = cushion_band(m)
    bridge(m)
    for side in (-1,1):
        yoke(m,side)
        slider(m,side)
        link_wire(m,side)
    return [wrap]
