"""Ficus elastica ‘Burgundy’. Vedi docs/arte/076-ficus.md. Quote in centimetri."""

from math import cos, exp, pi, radians, sin, tau

import numpy as np


# Cinque pagine a lunghezza intera, più corteccia, picciolo e stipola.
FIELDS = {
    "jade": (0, 0, 416, 1472), "forest": (416, 0, 464, 1472),
    "wine": (880, 0, 416, 1472), "copper": (1296, 0, 336, 1472),
    "reverse": (1632, 0, 416, 1472),
    "bark": (0, 1472, 960, 576), "petiole": (960, 1472, 384, 576),
    "stipule": (1344, 1472, 448, 576), "scar": (1792, 1472, 256, 576),
}


def _blade_skin(kind, u, v, noise):
    # La costa si assottiglia sul tratto acuminato. Le nervature si perdono
    # dietro un filetto continuo che corre sotto il margine rossastro.
    base, rib, wax, rows = {
        "jade":    ((.023, .076, .046), (.41, .244, .099), .354, 53),
        "forest":  ((.013, .042, .029), (.40, .106, .069), .323, 63),
        "wine":    ((.029, .036, .026), (.43, .071, .048), .307, 56),
        "copper":  ((.131, .036, .029), (.65, .104, .061), .314, 54),
        "reverse": ((.081, .101, .057), (.57, .117, .067), .488, 59),
    }[kind]
    x = 2*u-1
    d = abs(x)
    side = np.tanh(32*x)
    grain = noise(411, 1150)
    bloom = noise(9, 22)
    print_noise = noise(52, 94)
    slope = (.065-.029*v)*d + .046*d*d + .031*d**6
    h = np.clip(np.sin(pi*v), 0, 1)
    path = v - slope*h**.62 + side*.0035
    phase = rows*path + .17*np.sin(49*path+side) + .078*noise(4, 86)
    # La reticolatura è più leggibile sul rovescio. Sulla pagina cerosa
    # i campi fra una nervatura e la successiva curvano il riflesso.
    cell = np.abs(np.sin(pi*(29*x+3*v+.46*noise(22,26))))
    lattice = np.exp(-(cell/.29)**2)*np.sin(pi*phase)**4
    sheen = .43*noise(24,41)+.31*noise(64,123)+.16*grain
    fade = (1-d**10)*(1-np.exp(-(d/.093)**2))
    lateral = fade*np.exp(-(np.sin(pi*phase)/.38)**2)
    minor = fade*np.exp(-(np.sin(pi*(3*phase+.089*noise(7, 137)))/.44)**2)
    width = (.013+.016*(1-v))/(.51+.49*h)
    vein = np.exp(-(d/width)**2)
    bed = np.exp(-((d-width*1.72)/.018)**2)
    rim = np.exp(-((1-d)/.020)**2)
    thread = np.exp(-((.941-d)/.008)**2)
    light = (.91 + .051*bloom + .037*print_noise + .025*grain + .061*side +
             .143*lateral + .057*minor + .079*thread - .073*bed - .11*d**3)
    # Punte delle foglie più vecchie brunite per pochi millimetri.
    dry = np.clip((v-.97+.008*bloom)*26., 0, 1) if kind == "jade" else 0.
    # Minuti punti marginali e tracce d'acqua sull'epidermide.
    pores = np.clip((noise(290,802)+.29*grain-2.27)*1.46,0.,1.)
    dots = pores*(.14+.86*np.exp(-((d-.919)/.064)**2))
    age = np.clip((bloom-.77)*.42,0,.4)*(1-v)
    ruby = .128*d**4 + .051*(1-v)**3
    if kind == "wine":
        ruby += .054 + .104*(1-v) + .07*d**2
    if kind == "reverse":
        ruby += .17+.056*side
    if kind == "copper":
        ruby += .28*(1-v) + .095*side
    rgb = []
    for green, scarlet, center, straw in zip(base, (.191, .027, .028), rib, (.263, .114, .048)):
        value = green*(1-ruby) + scarlet*ruby
        value += (.92*vein)*(center-value)
        value += (.78*rim)*(scarlet-value)
        value += (.075*dots+.019*age)*(straw-value)
        value *= 1+.067*sheen+.049*fade*lattice
        rgb.append((value*(1-dry)+straw*dry)*light)
    sign = -1 if kind == "reverse" else 1
    relief = (.018*grain + .029*print_noise + .22*thread + .35*rim + .54*vein -
              .18*bed + sign*(.17*lateral + .048*minor + .049*fade*lattice + .12*fade*np.cos(tau*phase)))
    rough = wax+.034*sheen+.034*age+.065*dots+.045*lateral+.065*vein+.16*dry
    return rgb, relief, rough


def _axis_skin(kind, u, v, noise):
    grain = noise(205, 441)
    spot = noise(37, 43)
    theta = tau*u
    phi = theta + .073*np.cos(5*theta+11*v)+.033*np.sin(8*theta-13*v)
    threads = (.49*np.cos(13*phi) + .28*np.cos(19*phi+9*v) + .23*np.sin(37*phi))
    if kind == "bark":
        # Ponfi chiari e solchi fini su corteccia di età crescente verso il basso.
        flake = noise(114, 139)
        lenticel = np.clip((noise(61, 305)-1.49)*1.96, 0., 1.)
        young = np.clip((v-.48)*2.27+.11*spot, 0., 1.)
        light = .87+.15*noise(15, 11)+.098*spot+.026*grain+.042*threads+.048*flake
        rgb = [(a+(b-a)*young)*light+c*lenticel for a, b, c in
               zip((.144, .086, .048), (.078, .052, .037), (.20, .158, .098))]
        cleft = np.exp(-((noise(83,19)+.23*flake)/.10)**2)*np.clip(.76-v,0,1)
        rgb = [ch*(1-.45*cleft+.055*flake) for ch in rgb]
        relief = .26*threads + .074*spot + .048*grain + .52*lenticel + .12*flake-.67*cleft
        rough = .60-.15*young+.034*spot+.036*lenticel
    elif kind == "scar":
        band = np.exp(-((v-.44+.019*spot)/.23)**2)
        rgb = [a*(.59+.42*band+.082*grain+.136*spot) for a in (.224, .123, .064)]
        relief = .71*band+.13*grain+.088*spot
        rough = .50+.043*spot+.077*band
    else:
        if kind == "stipule":
            # La guaina appena aperta è carminio verso l'orlo libero.
            seam = np.exp(-(np.sin(theta*.5)/.105)**2)
            blend = np.clip(.11+v*.93-.21*np.cos(theta)+.027*spot, 0., 1.)
            colors = ((.085, .007, .019), (.663, .049, .029))
        else:
            seam = np.exp(-(np.cos(theta)/.27)**2)
            blend = np.clip(.28+v*.51+.21*threads, 0., 1.)
            colors = ((.127, .016, .014), (.237, .071, .036))
        light = .91+.101*threads+.029*spot+.025*grain+.25*seam
        rgb = [(a+(b-a)*blend)*light for a, b in zip(*colors)]
        relief = .32*threads + .033*grain + .54*seam
        rough = .384+.031*spot+.014*grain+.038*threads
    return rgb, relief, rough


def paint(kind, u, v, noise):
    painter = _blade_skin if FIELDS[kind][1] == 0 else _axis_skin
    rgb, relief, rough = painter(kind, u, v, noise)
    return list(np.clip(rgb, .001, 1.)), relief, np.clip(rough, .22, .74)


UP = np.array((0., 0., 1.))


def _unit(a):
    return a / np.linalg.norm(a)


def _ray(angle):
    return np.array((cos(angle), sin(angle), 0.))


def _axis(k, z):
    # Il tronco curva leggermente all'indietro. Le tre branche laterali
    # risalgono con una curvatura più stretta dopo la forcella.
    if not k:
        x = .036*(z-30) + 2.45*sin(.067*(z-30)) - 1.5*sin(.031*(z-30))
        y = .108*(z-30) - 1.12*sin(.108*(z-30))
    elif k == 1:
        t = (z-63)/75
        a = _axis(0, 63)
        x = a[0] - 19.2*(1-exp(-5.0*t)) - .97*sin(11*t)
        y = a[1] - 5.2*(1-exp(-5*t)) - .85*sin(7*t)
    elif k==2:
        t = (z-49)/73
        a = _axis(0, 49)
        x = a[0] + 17.*(1-exp(-4.25*t)) + .92*sin(10*t)
        y = a[1] - 7.*(1-exp(-4.9*t)) + .93*sin(13*t)
    else:
        t = (z-55)/41
        a = _axis(0,55)
        x = a[0] - 6.7*(1-exp(-3.4*t)) - .96*sin(10*t)
        y = a[1] - 21.3*(1-exp(-3.3*t)) + .91*sin(9*t)
    return np.array((x, y, z))


def _axis_radius(k, z):
    bottom, top = ((30., 153.), (63., 138.), (49., 121.), (55., 93.))[k]
    t = (z-bottom)/(top-bottom)
    width = (.54 if k else .63) + (.69 if k else 1.14)*max(0., 1-t)**1.17
    return width + (.36*exp(-19*t) if k else 1.72*exp(-29*t))


def _frame(k, z):
    tangent = _unit(_axis(k, z+.01)-_axis(k, z-.01))
    x = _unit(np.cross((0, 1, 0), tangent))
    return x, np.cross(tangent, x), tangent


def _loft(c, rings, labels):
    # La U segue gli anelli e si chiude lungo l’asse della guaina.
    n = len(rings[0])
    rows = [[c.vertex(tuple(p), 0, 0.) for p in ring] for ring in rings]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        kind, v, w = labels[i]
        for j in range(n):
            h = (j+1) % n
            left, right = j/n, (j+1)/n
            c.face((a[j], a[h], b[h], b[j]), kind,
                   ((left, v), (right, v), (right, w), (left, w)))
    for i, row in ((0, rows[0][::-1]), (-1, rows[-1])):
        uv = [(.5+.13*cos(tau*j/n), .5+.13*sin(tau*j/n)) for j in range(n)]
        c.face(row, labels[i][0], uv, False)


def _wood(c, k, nodes):
    z0 = (30.4, 63., 49., 55.)[k]
    z1 = nodes[-1]+.64
    n = 20 if k else 28
    # Il rigonfiamento di ciascun nodo e il suo anello di abscissione sono
    # parte del fusto. Una diversa inclinazione su ogni nodo rompe il ritmo.
    stops = [(z0, 1., None)]
    if not k:
        # Arrotondare la svasatura del colletto fino alla prima cicatrice.
        stops.extend((z,1.,None) for z in (31.7,32.15,32.52,32.91,33.4,34.,34.62))
    for i, z in enumerate(nodes):
        for h, bulge, scar in ((-1.6, 1., None), (-.82, 1.067, None), (-.69, 1.105, 0.),
                               (-.58, 1.111, .55), (-.48, 1.062, 1.), (0., 1.04, None)):
            stops.append((z+h, bulge, scar))
    # Il legno si restringe dentro la guaina senza lasciare un taglio piano.
    stops.extend(((z1, .84, None), (z1+.41, .32, None)))
    rings, labels = [], []
    for z, bulge, scar in stops:
        radius = bulge*_axis_radius(k, z)
        center = _axis(k, z)
        x, y, tangent = _frame(k, z)
        ring = []
        for j in range(n):
            q = tau*j/n
            r = radius*(1+.045*cos(q*3+.081*z)+.011*sin(q*8-.25*z))
            if not k:
                for angle, extent, rise, _, _ in ROOTS:
                    distance = 1.-cos(q-radians(angle)+.035*(z-33))
                    r += (extent*.105)*exp(-17*distance)*exp(-max(0.,z-32.5)/(.41*rise))
            h = .091*sin(q+.65*z)+.039*sin(q*3-.27*z)
            ring.append(center + r*(cos(q)*x + sin(q)*y) + h*tangent)
        rings.append(ring)
        if len(rings) > 1:
            prev, _, prev_scar = stops[len(rings)-2]
            if prev_scar is not None and scar is not None:
                labels.append(("scar", prev_scar, scar))
            else:
                # Una striscia di corteccia per internodo. La cicatrice
                # nasconde il cambio di porzione dell'atlante sulla V.
                top = next((h for h in nodes if h-.66 >= z), z1+.69)
                bottom = max((h-.48 for h in nodes if h < top), default=z0)
                offset = .33*(top-z0)/(z1-z0)+.16*(1+sin(top*.47))
                span = .32/(top-.69-bottom)
                labels.append(("bark", offset+span*(prev-bottom), offset+span*(z-bottom)))
    _loft(c, rings, labels)


def _spire(c, k, z, az, length):
    # Le labbra della stipola si incontrano lungo la cucitura a spirale.
    front = _ray(az)
    side = _ray(az+pi/2)
    slope = (.29,.34,.18,.43)[k]
    base = _axis(k, z)
    rings, labels = [], []
    n = 26
    for i in range(24):
        t = i/23
        radius = (.63+.318*sin(pi*t**.71))*(1-t**1.84)+.038
        p = base + length*t*UP + length*(slope*t*t-.07*sin(pi*t))*front
        p += .59*sin(t*4.4)*side
        tangent = _unit(UP + (slope*2*t-.07*pi*cos(pi*t))*front + 2.596/length*cos(t*4.4)*side)
        ux = _unit(np.cross(side, tangent))
        uy = np.cross(tangent, ux)
        ring = []
        for j in range(n):
            a = tau*j/n
            b = a + t*.94 - .33
            lip = .129*exp(-((a-.21)/.15)**2) - .078*exp(-(a/.115)**2)
            ring.append(p+radius*(1+lip+sin(5*a+.6)*.024)*(cos(b)*ux + .76*sin(b)*uy))
        rings.append(ring)
        if i:
            labels.append(("stipule", (i-1)/23, t))
    _loft(c, rings, labels)
    # Sul getto in apertura una valva della stipola si è già staccata.
    # Il suo bordo si ripiega su se stesso, scoprendo il lembo arrotolato.
    if k in (0,1,3):
        length *= (.85,.76,1.,.62)[k]
        cover, patches = [], []
        for j in range(21):
            t = j/20
            w = .032+.69*sin(pi*t**.8)**.72
            center = base+length*t*UP+front*(.18+.41*t+2.35*t**3)
            center += side*(.49*sin(4*t)+.96*t**3)
            ring = []
            for n in range(20):
                a = tau*n/20
                x = cos(a)
                ring.append(center+side*(w*x)+front*(-.036*sin(a)-w*(.31*x*x+.13*x)))
            cover.append(ring)
            if j:
                patches.append(("stipule",(j-1)/20,t))
        _loft(c, cover, patches)


# Quattro assi portanti a quote sfalsate. Le ultime due foglie per ramo sono
# ancora in fase di apertura. Le quote inferiori oggi prive di foglia
# conservano l'impronta della stipola caduta.
LEADERS = (
    ((37,43,49,55,63,69), (75,80,85,90,95,100,105,110,115,119,124,129,133,137,141,145,149,152.6)),
    ((66,), (71,76,81,86,91,96,101,106,111,116,121,125,129.5,133,137)),
    ((53,), (58.5,64,70,76,82,88,94,100,106,111,116,120)),
    ((58,), (62,66.5,71,75.2,79,82.5,86,89.5,92.9)),
)
POSITIONS = .5-.5*np.cos(np.linspace(0, pi, 31))
HALF = (.028, .065, .14, .29, .48, .68, .84, .947, .988, 1.)
SIDES = np.array([*(-s for s in reversed(HALF)), 0., *HALF])


def _pose(k, i, az, pitch, roll, length, width, sweep, sag):
    """Centro del picciolo e lamine su tangenti continue fino alla punta."""
    z = LEADERS[k][1][i]
    young = len(LEADERS[k][1]) - i
    az, pitch, roll, sag = (radians(a) for a in (az, pitch, roll, sag))
    front, side = _ray(az), _ray(az+pi/2)
    start = _axis(k, z)
    tip = pitch+.5*sag
    # Il picciolo si raddrizza al ginocchio e la sua ultima tangente entra
    # in costa senza uno spigolo. Anche la foglia più giovane è legata al ramo.
    count = 12
    p = np.linspace(0, 1, count)[:, None]
    angle = tip + (.95-tip)*(1-p)**1.45
    tangent = np.cos(angle)*front + np.sin(angle)*UP
    size = 2.85 + .066*length + .41*sin(4*i+.71*k)
    petiole = np.vstack((start, start+np.cumsum((tangent[:-1]+tangent[1:])*.5*size/(count-1), axis=0)))
    t = POSITIONS[:, None]
    a = tip-sag*t
    r = length*(sin(tip)-np.sin(a))/sag
    height = length*(np.cos(a)-cos(tip))/sag
    mid = petiole[-1] + r*front + height*UP + sweep*t*t*side
    normal = np.cos(a)*UP - np.sin(a)*front
    tilt = roll*(.63+.37*t)+.132*np.sin(pi*t*(1.17+.28*k)+i*.78)
    across = side*np.cos(tilt) + normal*np.sin(tilt)
    raised = normal*np.cos(tilt) - side*np.sin(tilt)
    # Spalla piena, lati quasi paralleli nel terzo centrale, punta breve e distinta.
    phase = .71*i+2.01*k
    envelope = np.sin(pi*t)**(.49+.046*sin(phase))*(1+.085*(t-.5))
    taper = 1-(.72+.05*cos(phase))*np.exp(-((t-.983)/.065)**2)
    half = .5*width*envelope*taper + .208*(1-t)**6 + .041*t**6
    s = SIDES[None, :]
    d = abs(s)
    ripple = np.sin(t*21+phase+.84*s)+.39*np.sin(t*34+1.6*phase+2.86*s)
    w = half*s*(1+.062*s*np.sin(t*5+phase)+.014*ripple*d**3)
    # La foglia giovane ha le ali ancora raccolte. Nelle altre il peso
    # tira i bordi in basso, con una piega più marcata da un lato.
    opening = (1. if young==1 else .49 if young==2 else .0)
    angle = opening*(.84+.26*np.sin(phase+t*5))*(1-.46*t)
    # Proiezione dell'arco ripiegato per lunghezza, mantenendo i bordi
    # separati anche quando la foglia giovane è ancora avvolta.
    w *= np.sinc(1.19*angle*d/pi)
    arc = (.14+.075*sin(phase))*d**1.19 - (.39+.068*cos(phase))*d**2.95
    arc = arc + (angle+.065*np.sin(3*t+phase)*s)*d**1.58
    flute = np.exp(-(d/(.054-.028*t))**2)
    depression = np.exp(-(d/.094)**2)
    curve = half*(arc+.026*ripple*d**2-.036*depression)
    h = mid[:,None,:]+w[:,:,None]*across[:,None,:]+curve[:,:,None]*raised[:,None,:]
    thick = (.058-.022*t)*(1-.23*d**3)
    top = h+(thick+(.076-.064*t)*flute)[:,:,None]*raised[:,None,:]
    back = h-(thick+(.22-.209*t)*flute)[:,:,None]*raised[:,None,:]
    # Collo ovale al ginocchio, che si appiattisce e si allarga nella
    # lamina. La costa inferiore continua il profilo carnoso del picciolo.
    phase = (np.arange(len(SIDES))[::-1]+.5)*pi/len(SIDES)
    spread = np.clip(t*length/1.26,0.,1.)
    blend = (spread*spread*(3.-2.*spread))[:,:,None]
    for surface,sign in ((top,1.),(back,-1.)):
        neck = mid[:,None,:]+(.285+.44*spread)[:,:,None]*np.cos(phase)[None,:,None]*across[:,None,:]
        neck += (sign*.244*np.sin(phase)-.026)[None,:,None]*raised[:,None,:]
        surface[:] = neck+(surface-neck)*blend
    return petiole, top, back


def _petiole(c, path, group, seam, fixed):
    """Profilo continuo dalla parte interrata nel ramo alla costa fogliare."""
    # Risaliamo dal bordo della lamina trasportando i suoi assi fino al nodo.
    # Il primo anello della lamina è anche l'ultimo del picciolo.
    n = len(seam)//3
    axis = np.asarray(c.model.vertices[seam[0]]) - path[-1]
    count = len(path)-1
    rings = []
    for j in reversed(range(count)):
        v = j/count
        tangent = _unit(path[j+1]-path[max(j-1,0)])
        axis = _unit(axis-tangent*np.dot(axis,tangent))
        cross = np.cross(tangent, axis)
        radius = .34-.067*v+.084*exp(-((v-.81)/.131)**2)+.09*(1-v)**5
        # I punti all'interno del legno restano fermi quando la foglia si piega.
        weight = .23*max(0.,(v-fixed)/(1-fixed))**1.65
        ring = []
        for l in range(n):
            angle = tau*l/n
            p = path[j]+radius*(axis*cos(angle)+cross*sin(angle)*(1-.105*v**3))
            ring.append(c.vertex(tuple(p),group,weight))
        rings.append(ring)
    rings.reverse()
    c.face(rings[0][::-1],"petiole",[(.5+.14*cos(tau*j/n),.1+.06*sin(tau*j/n))
                                    for j in range(n)],False)
    for j,last in enumerate(rings):
        v,w = j/count,(j+1)/count
        for l,x in enumerate(last):
            h = (l+1)%n
            a,b = l/n,(l+1)/n
            y = last[h]
            if j+1<count:
                ring = rings[j+1]
                c.face((x,y,ring[h],ring[l]),"petiole",((a,v),(b,v),(b,w),(a,w)))
            else:
                # Quattordici settori raccordati ai 21 vertici per pagina.
                p,q,r,s = [seam[(3*l+k)%len(seam)] for k in range(4)]
                u,t = (l+1/3)/n,(l+2/3)/n
                c.face((x,q,p),"petiole",((a,v),(u,w),(a,w)))
                c.face((x,y,r,q),"petiole",((a,v),(b,v),(t,w),(u,w)))
                c.face((y,s,r),"petiole",((b,v),(b,w),(t,w)))


def _node(k, z, az):
    # L'innesto segue il piano perpendicolare al ramo anche nelle forcelle.
    x,y,tangent = _frame(k,z)
    radial = cos(az)*x+sin(az)*y
    return _axis(k,z)+_axis_radius(k,z)*radial, radial, tangent


def _leaf(c, k, i, group, spec):
    petiole, top, back = _pose(k, i, *spec)
    young = len(LEADERS[k][1])-i
    if young==1 and k!=2:
        field = "copper"
    elif young<=3 or (i+3*k)%7==2:
        field = "wine"
    else:
        field = "jade" if (k+i)%4==0 else "forest"
    if i < len(LEADERS[k][1])-2:
        # Una gemma dormiente rossastra emerge dall'ascella del picciolo.
        z = LEADERS[k][1][i]
        origin,direction,tangent = _node(k,z,radians(spec[0]))
        points = [tuple(origin+tangent*h+direction*r) for h,r in
                  ((.53, -.22), (.84, .065), (1.064, .15), (1.28, .22), (1.39, .24))]
        c.tube("stipule", points, [.165,.174,.149,.085,.023], 0, 0., sides=10)

    # La costa cresce in rilievo soprattutto sotto la lamina. La cucitura
    # del bordo usa una striscia di colore del margine stesso.
    n = len(SIDES)
    previous = None
    for row, t in enumerate(POSITIONS):
        weight = .23+.77*float(t)**1.24
        band = [[c.vertex(tuple(point), group, weight, float(t), float(s))
                 for point, s in zip(surface[row], SIDES)] for surface in (top, back)]
        a, b = band
        if row == 0:
            z = LEADERS[k][1][i]
            fixed = min(.63,1.53*_axis_radius(k,z)/np.linalg.norm(petiole[-1]-petiole[0]))
            _petiole(c,petiole,group,a[::-1]+b,fixed)
        for j in range(n-1):
            u, end = .5+.5*SIDES[j], .5+.5*SIDES[j+1]
            if previous:
                pa, pb = previous
                coords = ((u, v), (u, t), (end, t), (end, v))
                # Il lembo si torce. Stessa diagonale sulle due facce per
                # conservare lo spessore anche dopo la triangolazione FBX.
                p,q,r,s = coords
                c.face((pa[j],a[j],a[j+1]),field,(p,q,r))
                c.face((pa[j],a[j+1],pa[j+1]),field,(p,r,s))
                c.face((b[j+1],b[j],pb[j]),"reverse",(r,q,p))
                c.face((pb[j+1],b[j+1],pb[j]),"reverse",(s,r,p))
            if row==len(POSITIONS)-1:
                c.face((a[j], b[j], b[j+1], a[j+1]), field,
                       ((u, .994), (u, 1), (end, 1), (end, .994)), False)
        if previous:
            c.face((a[0], pa[0], pb[0], b[0]), field, ((0,t), (0,v), (.01,v), (.01,t)), False)
            c.face((pa[-1], a[-1], b[-1], pb[-1]), field, ((1,v), (1,t), (.99,t), (.99,v)), False)
        previous, v = band, t


# Azimut, inclinazione media, rotazione sul picciolo, lunghezza,
# larghezza, deriva laterale e variazione di tangente lungo la costa.
# Pose scelte per lasciare aria fra le quattro spirali, anche sul retro.
BLADES = (
    (
        (170.92, -19.75, -17.86, 27.48, 15.35, 0.35, 51.81),
        (2.96, -31.47, 8.39, 26.32, 13.89, 0.62, 56.52),
        (127.17, -34.53, -20.02, 26.77, 13.59, -0.81, 68.49),
        (289.58, -29.22, -12.29, 27.33, 15.34, 2.37, 61.63),
        (58.96, -21.99, 20.78, 28.81, 14.29, 0.05, 54.12),
        (177.04, -18.09, -23.36, 27.95, 14.57, -2.17, 50.35),
        (345.21, -23.74, 18.62, 28.17, 14.57, -0.15, 53.19),
        (112.6, -23.38, -29.01, 26.7, 14.99, 0.4, 42.01),
        (241.87, -10.49, -24.87, 27.45, 14.95, -1.87, 59.9),
        (12.57, -15.43, 20.65, 28.8, 15.19, 1.92, 67.56),
        (169.07, -6.24, -16.04, 26.95, 13.61, 0.93, 42.89),
        (293.65, -1.56, -23.61, 25.46, 12.95, 1.29, 46.86),
        (84.82, -2.05, -32.39, 28.74, 14.7, 0.27, 67.41),
        (193.92, -0.97, -26.12, 29.48, 15.35, -0.29, 68.56),
        (339.17, 3.18, 30.34, 26.94, 14.63, 1.61, 61.19),
        (118.32, 15.88, -15.95, 25.38, 12.94, -1.23, 49.94),
        (303.81, 26.73, -12.03, 23.98, 12.71, 0.92, 31.49),
        (89.77, 46.28, -6.88, 20.97, 10.91, -0.7, 30.25),
    ),
    (
        (80.12, -39.24, 12.99, 28.54, 14.76, -1.6, 58.49),
        (216.15, -33.2, -20.17, 28.94, 14.35, -2.1, 54.44),
        (332.33, -23.49, 16.77, 28.23, 14.9, -0.01, 47.88),
        (115.23, -26.85, -15.82, 25.77, 13.69, 0.19, 57.35),
        (261.83, -26.15, 27.72, 27.62, 14.79, -1.04, 64.94),
        (54.91, -19.4, 18.36, 24.35, 11.87, 0.02, 59.04),
        (183.59, -12.3, -30.1, 28.48, 14.05, 0.32, 47.16),
        (321.97, -0.23, 26.6, 26.8, 13.37, -0.13, 53.99),
        (99.57, -7.12, -24.54, 30.44, 15.2, -2.23, 54.39),
        (225.23, 2.07, -14.65, 25.63, 13.05, 0.15, 67.15),
        (6.86, -7.6, 27.61, 27.61, 14.42, 0.43, 56.87),
        (138.82, 15.13, -10.39, 28.85, 14.16, 1.77, 61.99),
        (292.67, 13.05, -24.31, 26.8, 14.05, -1.7, 69.93),
        (77.15, 21.64, 8.26, 27.41, 14.99, -0.5, 34.27),
        (196.79, 34, -20.43, 22.65, 12.31, -1.3, 46.41),
    ),
    (
        (246.95, -28.49, 29.41, 30.29, 15.35, 0.57, 57.96),
        (34.15, -36.32, 24.8, 25.52, 13.41, -1.68, 58.89),
        (236.05, -31.13, 9.33, 29.21, 15.35, 1.94, 42.36),
        (311.31, -13.13, 11.89, 29.16, 14.79, -1.15, 67.85),
        (94.75, -21.46, 8.96, 25.74, 13.74, 1.84, 64.81),
        (235.51, -5.11, -20.95, 25.71, 13.71, 0.09, 43.22),
        (354.43, 8.24, 14.25, 26.61, 13.73, 0.46, 48.67),
        (122.51, 14.25, -21.1, 27.86, 13.63, 0.21, 63.48),
        (281.1, 3.11, -25.37, 30.19, 15.35, 0.4, 64.91),
        (68.26, 18.55, 28.7, 29.56, 15.35, 0.79, 70.71),
        (186.86, 37.67, -32.08, 24.21, 12.39, 1.49, 30.89),
        (331.38, 43.1, 14.97, 19.8, 10.94, -1.04, 35.17),
    ),
    (
        (223.38, -26.7, -28.58, 25.46, 13.42, 0.52, 56.82),
        (48.31, 0.04, -34.26, 17.23, 9.53, 1.91, 51.36),
        (142.93, -21.94, -10.01, 26.46, 13.8, 1.93, 44.45),
        (276.25, -12.38, -10.53, 22.23, 11.83, 2.29, 56.74),
        (42.2, -11.65, 16.21, 21.17, 11.41, -0.15, 71.5),
        (177.65, -20.87, -32.62, 22.94, 11.35, 2.4, 42.32),
        (274.74, 30.31, -8.67, 24.92, 14.05, 2.19, 65.85),
        (96.26, 28.02, -11.16, 25.98, 13.8, 0.91, 35.84),
        (254.91, 40, 31.62, 17.28, 8.75, -0.16, 41.39),
    ),
)


# Angolo, lunghezza, quota alla spalla, spessore e deviazione delle radici.
ROOTS = ((12,11.3,4.7,1.08,-1.8),(87,8.2,2.4,.74,1.05),(147,12.5,4.6,1.33,-1.3),
         (206,8.9,3.8,.82,1.56),(253,12.6,5.6,1.17,-1.26),(314,10.,3.2,.93,.84))


def _collar(c):
    center = _axis(0,32.8)
    c.root(*center[:2],3.09)
    # Contrafforti verticali che si appiattiscono al suolo, si biforcano e
    # rientrano nella terra. Lo stesso profilo modella anche la conca.
    for i,(az,size,extent,width,bend) in enumerate(ROOTS):
        ray = _ray(radians(az))
        side = np.cross(UP,ray)
        rings, patches, spine = [], [], []
        for j in range(26):
            t = j/25
            foot = 32.87 + extent*(1-t)**3.6 - 2.45*t**5 + .24*sin(9*t+i)
            a = _axis(0, max(foot,32.8))
            reach = 1.02 + (size-1.02)*(.27*t+.73*t*t)
            p = np.array((a[0],a[1],foot))
            p = p+reach*ray+side*(bend*sin(t*pi)+.27*sin(11*t+i))
            spine.append(p)
            fat = width*(1.15-.94*t+.089*sin(t*9+i))
            # Sezione orizzontale al tronco, verticale alla punta.
            slope = 1.5*t**.7
            transverse = cos(slope)*ray+sin(slope)*UP
            ring = []
            for n in range(16):
                q = tau*n/16
                r = fat*(1+.07*sin(3*q+6*t+i)+.022*cos(q*7+i))
                ring.append(p+r*(side*cos(q)+transverse*(.8+.28*t)*sin(q)))
            rings.append(ring)
            if j:
                patches.append(("bark",(26-j)/64,(25-j)/64))
        _loft(c,rings,patches)
        # L'estremità che affiora devia e diventa molto più sottile.
        for j in (10,14,18):
            c.root(*spine[j][:2],width*(1.23-.04*j))
        if i not in (0,2,4,5):
            continue
        path, radii = [], []
        for j in range(14):
            t = j/13
            p = spine[13]+ray*(t*3.4)+side*(1 if i%2 else -1)*(t*3.7+.23*sin(9*t))
            p[2] += -.27*t+.12*sin(7*t)-1.4*t**3
            path.append(tuple(p))
            radii.append(.34-.265*t)
        c.tube("bark",path,radii,0,0.,sides=9)
        c.root(*path[6][:2],.24)


def grow(c):
    _collar(c)
    group = 1
    for k, (bare, nodes) in enumerate(LEADERS):
        _wood(c, k, bare+nodes)
        for i, z in enumerate(bare):
            az = radians(BLADES[k][0][0]-137.5*(len(bare)-i))
            point,axis,tangent = _node(k,z,az)
            c.tube("scar", [tuple(point+r*axis+h*tangent) for r,h in
                            ((-.28, -.24), (.028, -.045), (.115, .055), (.15, .12))],
                   [.39, .382, .314, .182], 0, 0., sides=14)
        for i, spec in enumerate(BLADES[k]):
            _leaf(c, k, i, group+i//3, spec)
        group += len(nodes)//3
        _spire(c, k, nodes[-1]-.12, radians((205,299,58,224)[k]), (17.7,13.3,9.2,11.8)[k])
