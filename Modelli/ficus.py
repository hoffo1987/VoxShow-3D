"""Ficus elastica ‘Burgundy’. Vedi docs/arte/075-ficus.md. Quote in centimetri."""

from math import cos, exp, pi, radians, sin, tau

import numpy as np


# Quattro pagine a lunghezza intera, più corteccia, picciolo e stipola.
FIELDS = {
    "jade": (0, 0, 512, 1472), "forest": (512, 0, 512, 1472),
    "copper": (1024, 0, 512, 1472), "reverse": (1536, 0, 512, 1472),
    "bark": (0, 1472, 960, 576), "petiole": (960, 1472, 384, 576),
    "stipule": (1344, 1472, 448, 576), "scar": (1792, 1472, 256, 576),
}


def _blade_skin(kind, u, v, noise):
    # La costa si assottiglia sul tratto acuminato. Le nervature si perdono
    # dietro un filetto continuo che corre sotto il margine rossastro.
    base, rib, wax, rows = {
        "jade":    ((.024, .093, .056), (.45, .31, .155), .312, 59),
        "forest":  ((.021, .068, .046), (.42, .143, .086), .292, 63),
        "copper":  ((.126, .058, .047), (.66, .135, .068), .268, 55),
        "reverse": ((.107, .141, .085), (.55, .176, .093), .466, 61),
    }[kind]
    x = 2*u-1
    d = abs(x)
    side = np.tanh(32*x)
    grain = noise(411, 1150)
    bloom = noise(9, 22)
    print_noise = noise(52, 94)
    slope = (.082-.031*v)*d + .051*d*d + .045*d**7
    h = np.clip(np.sin(pi*v), 0, 1)
    path = v - slope*h**.62 + side*.0035
    phase = rows*path + .12*np.sin(52*path) + .09*noise(4, 87)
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
    ruby = .14*d**4 + .072*(1-v)**3
    if kind == "copper":
        ruby += .28*(1-v) + .095*side
    rgb = []
    for green, scarlet, center, straw in zip(base, (.191, .027, .028), rib, (.263, .114, .048)):
        value = green*(1-ruby) + scarlet*ruby
        value += (.80*vein)*(center-value)
        value += (.69*rim)*(scarlet-value)
        rgb.append((value*(1-dry)+straw*dry)*light)
    sign = -1 if kind == "reverse" else 1
    relief = (.033*grain + .043*print_noise + .31*thread + .35*rim + .54*vein -
              .18*bed + sign*(.21*lateral + .067*minor + .089*fade*np.cos(tau*phase)))
    rough = wax + .018*bloom + .024*print_noise + .009*grain + .059*lateral + .037*vein + .16*dry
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
        lenticel = np.clip((noise(74, 163)-1.51)*2.1, 0., 1.)
        young = np.clip((v-.48)*2.27+.11*spot, 0., 1.)
        light = .92+.12*noise(15, 11)+.098*spot+.026*grain+.042*threads+.048*flake
        rgb = [(a+(b-a)*young)*light+c*lenticel for a, b, c in
               zip((.218, .147, .091), (.133, .080, .053), (.26, .21, .134))]
        relief = .26*threads + .074*spot + .048*grain + .52*lenticel + .12*flake
        rough = .60-.15*young+.034*spot+.036*lenticel
    elif kind == "scar":
        band = np.exp(-((v-.44+.019*spot)/.23)**2)
        rgb = [a*(.74+.56*band+.061*grain+.062*spot) for a in (.286, .167, .089)]
        relief = .71*band+.13*grain+.088*spot
        rough = .50+.043*spot+.077*band
    else:
        if kind == "stipule":
            # La guaina appena aperta è carminio verso l'orlo libero.
            seam = np.exp(-(np.sin(theta*.5)/.105)**2)
            blend = np.clip(.11+v*.93-.21*np.cos(theta)+.027*spot, 0., 1.)
            colors = ((.183, .022, .016), (.817, .069, .046))
        else:
            seam = np.exp(-(np.cos(theta)/.27)**2)
            blend = np.clip(.28+v*.51+.21*threads, 0., 1.)
            colors = ((.184, .035, .031), (.277, .129, .056))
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
    # Il tronco curva leggermente all'indietro. Le due branche laterali
    # risalgono con una curvatura più stretta dopo la forcella.
    if not k:
        x = -.032*(z-30) + 2.95*sin(.065*(z-30))
        y = .104*(z-30) - 1.29*sin(.108*(z-30))
    elif k == 1:
        t = (z-63)/66
        a = _axis(0, 63)
        x = a[0] - 16.8*(1-exp(-5.4*t)) - .97*sin(11*t)
        y = a[1] - 8.3*(1-exp(-6*t)) - .85*sin(7*t)
    else:
        t = (z-49)/60
        a = _axis(0, 49)
        x = a[0] + 16.*(1-exp(-4.9*t)) + .92*sin(10*t)
        y = a[1] - 8.*(1-exp(-4.6*t)) + .93*sin(13*t)
    return np.array((x, y, z))


def _axis_radius(k, z):
    bottom, top = ((30., 156.), (63., 129.), (49., 109.))[k]
    t = (z-bottom)/(top-bottom)
    width = (.49 if k else .56) + (.632 if k else .965)*max(0., 1-t)**1.17
    return width + (.22*exp(-19*t) if k else .97*exp(-36*t))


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
    z0 = (30.4, 63., 49.)[k]
    z1 = nodes[-1]+.64
    n = 22
    # Il rigonfiamento di ciascun nodo e il suo anello di abscissione sono
    # parte del fusto. Una diversa inclinazione su ogni nodo rompe il ritmo.
    stops = [(z0, 1., None)]
    for i, z in enumerate(nodes):
        for h, bulge, scar in ((-1.6, 1., None), (-.82, 1.067, None), (-.69, 1.105, 0.),
                               (-.58, 1.111, .55), (-.48, 1.062, 1.), (0., 1.04, None)):
            stops.append((z+h, bulge, scar))
    stops.append((z1, 1., None))
    rings, labels = [], []
    for z, bulge, scar in stops:
        radius = bulge*_axis_radius(k, z)
        center = _axis(k, z)
        x, y, tangent = _frame(k, z)
        ring = []
        for j in range(n):
            q = tau*j/n
            r = radius*(1+.045*cos(q*3+.081*z)+.011*sin(q*8-.25*z))
            h = .078*sin(q+.65*z)+.033*sin(q*3-.27*z)
            ring.append(center + r*(cos(q)*x + sin(q)*y) + h*tangent)
        rings.append(ring)
        if len(rings) > 1:
            prev, _, prev_scar = stops[len(rings)-2]
            if prev_scar is not None and scar is not None:
                labels.append(("scar", prev_scar, scar))
            else:
                labels.append(("bark", (prev-z0)/(z1-z0), (z-z0)/(z1-z0)))
    _loft(c, rings, labels)


def _spire(c, k, z, az, length):
    # Le labbra della stipola si incontrano lungo la cucitura a spirale.
    front = _ray(az)
    side = _ray(az+pi/2)
    slope = .25+.093*k
    base = _axis(k, z)
    rings, labels = [], []
    n = 30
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


# Un fronte con tre quote sfalsate. Le ultime due foglie per ramo sono
# ancora in fase di apertura. Le quote inferiori oggi prive di foglia
# conservano l'impronta della stipola caduta.
LEADERS = (
    ((37, 43, 49, 56, 63, 69, 76), (82, 88, 93, 99, 105, 111, 117, 123, 129, 135, 141, 146, 151, 155)),
    ((67,), (72, 78, 84, 89, 94, 99, 105, 110, 115, 120, 124, 128)),
    ((53,), (58, 64, 70, 76, 82, 88, 94, 99, 104, 108)),
)
POSITIONS = .5-.5*np.cos(np.linspace(0, pi, 34))
HALF = (.028, .058, .097, .172, .29, .45, .62, .77, .893, .969, 1.)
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
    count = 15
    p = np.linspace(0, 1, count)[:, None]
    angle = tip + (.95-tip)*(1-p)**1.45
    tangent = np.cos(angle)*front + np.sin(angle)*UP
    size = 4.1 + .072*length + .41*sin(4*i+.71*k)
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
    # Base rotonda, ventre appena decentrato e apice acuminato con breve mucrone.
    envelope = np.sin(pi*t)**.57*(1+.11*(t-.5))
    taper = 1-.77*np.exp(-((t-.983)/.061)**2)
    half = .5*width*envelope*taper + .205*(1-t)**6 + .047*t**6
    s = SIDES[None, :]
    d = abs(s)
    ripple = np.sin(t*23+1.39*i+.81*s) + .47*np.sin(t*37+.71*i+2.86*s)
    w = half*s*(1+.052*s*np.sin(t*5+i)+.013*ripple*d**3)
    # Sezione arcuata e piega longitudinale ai lati della nervatura.
    arc = (.096+.127*(young<3))*d**1.31 - (.24-.15*(young<3))*d**2.5
    flute = np.exp(-(d/(.056-.031*t))**2)
    depression = np.exp(-(d/.093)**2)
    curve = half*(arc+.026*ripple*d**2-.036*depression)
    h = mid[:,None,:]+w[:,:,None]*across[:,None,:]+curve[:,:,None]*raised[:,None,:]
    thick = (.052-.018*t)*(1-.18*d**3)
    top = h+(thick+(.068-.057*t)*flute)[:,:,None]*raised[:,None,:]
    back = h-(thick+(.226-.207*t)*flute)[:,:,None]*raised[:,None,:]
    return petiole, top, back


def _leaf(c, k, i, group, spec):
    petiole, top, back = _pose(k, i, *spec)
    young = len(LEADERS[k][1])-i
    field = "copper" if young==1 else ("forest" if (k+i)%3 or young<=3 else "jade")
    path = np.linspace(0, 1, len(petiole))
    width = (.34-.117*path+.115*np.exp(-((path-.89)/.104)**2)+.09*(1-path)**5)
    # Il ginocchio entra di 2 mm nella lamina, con lo stesso peso alla radice.
    joint = petiole[-1]+.20*_unit(petiole[-1]-petiole[-2])
    c.tube("petiole", [tuple(p) for p in petiole]+[tuple(joint)], width.tolist()+[.139],
           group, (.23*path**2).tolist()+[.23], sides=12)
    if i < len(LEADERS[k][1])-2:
        # Una gemma dormiente rossastra emerge dall'ascella del picciolo.
        z = LEADERS[k][1][i]
        direction = _ray(radians(spec[0]))
        origin = _axis(k, z)+_axis_radius(k, z)*direction
        points = [tuple(origin+UP*h+direction*r) for h,r in
                  ((.53, -.13), (.84, .04), (1.064, .127), (1.28, .174), (1.39, .186))]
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
        for j in range(n-1):
            u, end = .5+.5*SIDES[j], .5+.5*SIDES[j+1]
            if previous:
                pa, pb = previous
                coords = ((u, v), (u, t), (end, t), (end, v))
                c.face((pa[j], a[j], a[j+1], pa[j+1]), field, coords)
                c.face((pb[j+1], b[j+1], b[j], pb[j]), "reverse", coords[::-1])
            if row==0:
                c.face((b[j], a[j], a[j+1], b[j+1]), field,
                       ((u, 0), (u, .006), (end, .006), (end, 0)), False)
            elif row==len(POSITIONS)-1:
                c.face((a[j], b[j], b[j+1], a[j+1]), field,
                       ((u, .994), (u, 1), (end, 1), (end, .994)), False)
        if previous:
            c.face((a[0], pa[0], pb[0], b[0]), field, ((0,t), (0,v), (.01,v), (.01,t)), False)
            c.face((pa[-1], a[-1], b[-1], pb[-1]), field, ((1,v), (1,t), (.99,t), (.99,v)), False)
        previous, v = band, t


# Azimut, inclinazione media, rotazione sul picciolo, lunghezza,
# larghezza, deriva laterale e variazione di tangente lungo la costa.
# Pose scelte per lasciare aria fra le tre spirali, anche sul retro.
BLADES = (
    (
        (68, -23, 12, 22.9, 11.8, 1.8, 74),
        (188, -15, -19, 21.9, 10.4, -0.6, 67),
        (355, -12, 24, 26.2, 12.0, -0.2, 58),
        (120, -15, -10, 28.4, 15.0, 2.0, 64),
        (265, -8, -11, 24.6, 13.1, 1.9, 65),
        (35, -9, 25, 27.4, 13.5, 0.7, 53),
        (169, -11, -23, 29.0, 14.3, -0.7, 59),
        (310, 4, 20, 25.8, 11.7, -0.4, 47),
        (92, -2, 16, 27.3, 12.4, 0.9, 51),
        (282, -11, -19, 24.0, 12.4, 1.4, 40),
        (3, 16, 12, 23.7, 11.0, 0.4, 39),
        (110, 14, 11, 26.1, 12.9, -1.8, 47),
        (267, 3, 13, 19.7, 9.2, -0.1, 36),
        (32, 47, 2, 18.2, 9.4, 0.7, 36),
    ),
    (
        (132, -21, -15, 24.6, 11.3, 0.8, 70),
        (269, -14, 7, 24.3, 11.7, 2.0, 61),
        (91, -19, 24, 24.7, 13.1, -2.0, 66),
        (179, -16, 4, 26.8, 13.4, 1.8, 63),
        (322, -4, -19, 27.9, 13.1, 0.2, 54),
        (96, -31, 1, 22.3, 10.0, 1.9, 59),
        (237, 3, 17, 27.0, 13.1, 1.0, 45),
        (5, 6, 1, 28.4, 14.8, 1.6, 53),
        (152, 13, 5, 26.8, 14.2, 2.2, 50),
        (280, 15, -6, 23.8, 11.2, -1.7, 37),
        (76, 36, 20, 25.7, 13.1, -1.0, 37),
        (186, 36, -18, 19.3, 9.7, -0.7, 33),
    ),
    (
        (34, -25, -4, 25.8, 12.0, 1.5, 64),
        (188, -21, 20, 26.6, 12.6, 1.6, 69),
        (281, -21, 18, 27.1, 11.9, 1.8, 59),
        (84, -10, 7, 26.6, 12.9, -0.9, 57),
        (212, -1, 8, 25.2, 13.0, -2.1, 48),
        (16, -1, 25, 25.3, 12.9, -1.9, 52),
        (127, 9, -22, 26.0, 11.3, 1.4, 44),
        (273, 6, 20, 26.9, 12.0, -1.3, 47),
        (24, 23, 9, 23.9, 12.0, 0.6, 41),
        (245, 30, -17, 17.0, 7.4, 0.2, 40),
    ),
)


def _collar(c):
    center = _axis(0, 32.8)
    c.root(*center[:2], _axis_radius(0, 32.8))
    # Radici legnose affioranti fra corteccia e perlite.
    for i, az in enumerate((16, 97, 158, 234, 296)):
        t = np.linspace(0, 1, 15)[:, None]
        radial = _ray(radians(az))
        side = np.cross(UP, radial)
        h = (4.72 + .81*sin(4*i))*(1-t)**3
        z = 33.6 + h - 2.75*t**4
        reach = (.28+(.84+.11*sin(2*i))*t)*10.
        path = (reach-2.22)*radial + .59*np.sin(t*pi*1.63)*side + z*UP
        width = 1.09-.76*t[:,0]+.092*np.sin(t[:,0]*tau+i)
        c.tube("bark", [tuple(p) for p in path], width.tolist(), 0, 0., sides=11)
        j = np.argmin(abs(z[:,0]-32.8))
        c.root(*path[j,:2], width[j])


def grow(c):
    _collar(c)
    group = 1
    for k, (bare, nodes) in enumerate(LEADERS):
        _wood(c, k, bare+nodes)
        for i, z in enumerate(bare):
            az = radians(BLADES[k][0][0]-137.5*(len(bare)-i))
            axis = _ray(az)
            point = _axis(k, z)+_axis_radius(k, z)*axis
            c.tube("scar", [tuple(point+r*axis+h*UP) for r,h in
                            ((-.28, -.24), (.028, -.045), (.115, .055), (.15, .12))],
                   [.39, .382, .314, .182], 0, 0., sides=14)
        for i, spec in enumerate(BLADES[k]):
            _leaf(c, k, i, group+i//2, spec)
        group += len(nodes)//2
        _spire(c, k, nodes[-1]-.12, radians((195,302,61)[k]), (15.9,12.7,14.4)[k])
