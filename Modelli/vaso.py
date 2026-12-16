"""Vaso della strelitzia. Nel fregio tornano il tramonto e gli echi del tappeto."""

from math import cos, exp, hypot, pi, sin, sqrt, tau
from random import Random


IVORY = "MI_Ceramica"
TEAL = "MI_Smalto"
HONEY = "MI_Miele"
CLAY = "MI_Argilla"
EARTH = "MI_Terra"
BARK = "MI_Corteccia"


def _turn(m, unwrap, count, profile, radius):
    """Un'unica parete anche al cambio di smalto. Il colore di una riga vale fino alla successiva."""
    rings = [[] for _ in profile]
    for i in range(count):
        a = i*tau/count
        for ring, (height, size, _) in zip(rings, profile):
            z = height(a) if callable(height) else height
            r = size(a, z) if callable(size) else size
            ring.append((r*cos(a), r*sin(a), z))
    start = len(m.faces)
    m.loft(profile[0][2], rings)
    for j, (_, _, color) in enumerate(profile[:-1]):
        base = start+j*count
        m.surface[base:base+count] = [(color(i) if callable(color) else color, True)
                                     for i in range(count)]
    m.surface[-1] = (profile[-1][2], False)
    unwrap.append((start, rings, radius))


def pot_uv(data, unwrap):
    """UV0 in metri. La V segue la sezione fino a ripiegarsi all'interno del labbro."""
    uv = data.uv_layers[0].data
    for start, rings, radius in unwrap:
        n = len(rings[0])
        step = tau*radius/(100*n)
        path = [0.]*n
        for row, (lower, upper) in enumerate(zip(rings, rings[1:])):
            heights = [v + hypot(a[0]-b[0], a[1]-b[1], a[2]-b[2])/100
                       for v, a, b in zip(path, lower, upper)]
            for i in range(n):
                j = (i+1) % n
                corner = data.polygons[start+row*n+i].loop_start
                uv[corner].uv = (i*step, path[i])
                uv[corner+1].uv = ((i+1)*step, path[j])
                uv[corner+2].uv = ((i+1)*step, heights[j])
                uv[corner+3].uv = (i*step, heights[i])
            path = heights


def _wall(a, z):
    # La bombatura e le piccole eccentricità di tornitura valgono anche per il bassorilievo.
    return 18.77-.0098*(z-21.8)**2 + .071*sin(3*a+.16*z) + .038*cos(7*a-.1*z)


def _vessel(m, unwrap):
    # Sottovaso con anello d'appoggio in argilla nuda e bordino miele ripiegato.
    _turn(m, unwrap, 96, (
        (.23, 12.6, CLAY), (.04, 12.98, CLAY), (0, 13.2, CLAY), (0, 14.28, CLAY),
        (.08, 14.54, CLAY), (.35, 14.73, TEAL), (.49, 16.06, TEAL), (.69, 16.69, TEAL),
        (1.05, 17.24, TEAL), (2.68, 18.73, TEAL), (3.17, 18.96, HONEY),
        (3.48, 18.98, HONEY), (3.68, 18.84, TEAL), (3.79, 18.52, TEAL),
        (3.68, 18.16, TEAL), (3.45, 17.93, TEAL), (2.13, 16.42, TEAL),
        (1.82, 15.93, TEAL), (1.75, 15.48, TEAL),
    ), 17.7)

    def wave(a):
        t = 3*(a+pi/2)
        return 16.48-3.85*cos(t)+.54*sin(2*t)-.27*sin(t)

    def stripe(offset, relief, slot):
        return (lambda a: wave(a)+offset, lambda a, z: _wall(a, z)+relief, slot)

    def reeds(a, z):
        # Le coste sotto la pancia si riassorbono prima del primo filetto.
        return _wall(a, z)-.23*(.5+.5*cos(24*a))**2

    _turn(m, unwrap, 168, (
        # Piede rientrante e spalla scanalata.
        (2.08, 11.55, CLAY), (1.74, 12.03, CLAY), (1.74, 13.15, CLAY),
        (1.89, 13.59, CLAY), (2.18, 13.75, CLAY), (3.77, 13.89, CLAY),
        (4.25, 14.03, CLAY), (4.48, 14.27, HONEY), (4.81, 15.34, HONEY),
        (5.06, 15.65, TEAL), (5.54, 15.93, TEAL), (6.32, reeds, TEAL),
        (7.52, reeds, TEAL), (8.31, _wall, TEAL), (8.49, _wall, TEAL),
        (lambda a: 8.49+.42*(wave(a)-8.49), _wall, TEAL),
        (lambda a: 8.49+.76*(wave(a)-8.49), _wall, TEAL),
        # Le fasce fanno parte della parete senza sovrapporre due superfici.
        stripe(-.13, .02, TEAL), stripe(0, .04, IVORY), stripe(.38, .04, TEAL),
        stripe(.89, .04, HONEY), stripe(1.05, .13, HONEY), stripe(1.85, .13, HONEY),
        stripe(2.01, .04, CLAY), stripe(2.73, .04, IVORY), stripe(2.85, 0, IVORY),
        (lambda a: 11.5+.66*wave(a), _wall, IVORY),
        (lambda a: 20.25+.34*wave(a), _wall, IVORY),
        (28.94, _wall, IVORY), (29.84, 18.09, IVORY), (30.16, 18, TEAL),
        (30.38, 17.89, IVORY), (30.58, 18, IVORY), (31.08, 18.01, IVORY),
        (31.49, 17.91, IVORY), (31.83, 17.95, HONEY), (32.22, 18.1, TEAL),
        # Collo stretto e orlo arrotolato. I trattini sul labbro si vedono dall'alto.
        (32.53, 18.39, TEAL), (33.04, 19.11, TEAL), (33.56, 19.42, TEAL),
        (34.13, 19.5, TEAL), (34.78, 19.45, TEAL), (35.28, 19.25, HONEY),
        (35.61, 18.95, IVORY), (35.84, 18.63, IVORY),
        (35.96, 18.32, lambda i: TEAL if i % 6 < 2 else IVORY),
        (36, 18.04, lambda i: TEAL if i % 6 < 2 else IVORY),
        (35.95, 17.77, IVORY), (35.73, 17.34, HONEY), (35.44, 17.05, HONEY),
        (35.1, 16.91, TEAL), (34.57, 16.84, TEAL), (33.77, 16.93, TEAL),
        (32.58, 17, CLAY), (28.8, 16.85, CLAY),
    ), 18.5)


def _sun(m, center):
    """Sole a quattro fasce e due echi. Il disegno è avvolto sul fianco del vaso."""
    def point(x, y, depth):
        a = center+x/18.77
        z = 21.41+y
        r = _wall(a, z)+depth
        return r*cos(a), r*sin(a), z

    # Le sezioni hanno anche vertici intermedi per seguire la bombatura sulla fascia più larga.
    for low, high, slot in ((-4.34, -3.32, HONEY), (-2.96, -2.02, HONEY),
                            (-1.68, -.76, CLAY), (-.46, 4.34, CLAY)):
        rings = []
        steps = 18 if high > 0 else 6
        for j in range(steps+1):
            y = low+(high-low)*j/steps
            w = sqrt(4.35**2-y*y)
            bulge = .145 if j in (0, steps) else .21
            ring = [point(w*(i/6-1), y, bulge-.06*(i/6-1)**8) for i in range(13)]
            ring += [point(w*(1-i/6), y, -.12) for i in range(13)]
            rings.append(ring)
        m.loft(slot, rings)

    # Sezione bombata della pennellata di smalto che si assottiglia alle estremità.
    for radius, width, slot, begin, end in ((5.27, .32, HONEY, .09, .90),
                                            (6.34, .18, TEAL, .21, .94)):
        rings = []
        for j in range(41):
            a = pi*(begin+(end-begin)*j/40)
            taper = .47 if j in (0, 40) else 1
            rings.append([point((radius+d*width*taper)*cos(a), (radius+d*width*taper)*sin(a), depth)
                          for d, depth in ((-1,-.12), (-1,.08), (-.7,.15), (0,.18),
                                           (.7,.15), (1,.08), (1,-.12))])
        m.loft(slot, rings)

    for x, y, r, color in ((7.51, 1.68, .68, TEAL), (9.67, 1.86, .46, HONEY),
                            (11.52, 2.58, .26, HONEY)):
        m.loft(color, [[point(x+s*r*cos(i*tau/16), y+s*r*sin(i*tau/16), d) for i in range(16)]
                       for s, d in ((1, -.13), (1, .07), (.88, .16), (.47, .2))])


PEAT = "MI_Torba"
STRAW = "MI_FibraSecca"


def _soil(m, roots):
    """Terra da vaso in centimetri. Ogni colletto sposta lo stesso letto di terriccio."""
    rng = Random(2313)
    rand = rng.uniform

    def clearance(x, y):
        return min(hypot(x-u, y-v)-radius for u, v, radius in roots)

    def height(x, y):
        # Pressione contro la guaina, piccola conca subito fuori, poi un bordo smosso.
        d = clearance(x, y)
        bank = .52*exp(-((d-.11)/.52)**2)-.14*exp(-((d-.88)/.34)**2)
        bank += .19*exp(-((d-1.42)/.53)**2)
        lump = .21*sin(.75*x+.57*y)+.16*cos(1.37*y-.29*x)+.12*sin(2.35*x-1.42*y)
        lump += .077*sin(4.44*y+x)+.072*cos(5.21*x+2.47*y)+.092*sin(4.52*x-4.1*y)
        return 32.87-.0038*(x*x+y*y) + bank + lump

    # I bordi del letto entrano sotto la parete interna.
    count = 156
    rings = [[(17.16*cos(i*tau/count), 17.16*sin(i*tau/count), 30.15) for i in range(count)]]
    for layer in range(54, 0, -1):
        ring = []
        for i in range(count):
            a = (i+rand(-.21,.21)+.16*(layer%2))*tau/count
            r = 17.16 if layer == 54 else 17.16*(layer+rand(-.28,.28))/54
            x, y = r*cos(a), r*sin(a)
            ring.append((x, y, height(x, y)+rand(-.067,.067) if layer > 1 else 32.83))
        rings.append(ring)
    m.loft(EARTH, rings)

    def clump(slot, x, y, radius, aspect, thickness, sides):
        # Si schiacciano e si fratturano, con una faccia superiore inclinata e scabra.
        angle = rng.random()*tau
        tilt = rand(-.22, .22)
        outline = []
        for j in range(sides):
            phase = (j+rand(-.23,.23))*tau/sides
            scale = radius*rand(.69, 1.18)
            u, v = scale*cos(phase), scale*aspect*sin(phase)
            outline.append((u*cos(angle)-v*sin(angle), u*sin(angle)+v*cos(angle),
                            tilt*u+radius*thickness*rand(-.24,.24)))
        h = radius*thickness
        z = height(x, y)-.1*h
        # Anche il pezzo più piccolo attraversa il letto sottostante, senza galleggiare.
        base = [(x+.56*u, y+.56*v, z-max(.43,h)) for u, v, _ in outline]
        middle = [(x+u, y+v, z+dz+.36*h) for u, v, dz in outline]
        top = [(x+.54*u, y+.54*v, z+dz+rand(.73,1.14)*h) for u, v, dz in outline]
        m.loft(slot, [base, middle, top], smooth=slot in (PEAT, EARTH))

    for slot, total, low, high, width, depth in (
        (PEAT, 510, .19, .74, .82, .68), (EARTH, 610, .14, .62, .86, .71),
        (BARK, 120, .38, 1.36, .43, .35), (STRAW, 51, .28, .96, .31, .29),
        (IVORY, 85, .095, .33, .85, .79), (BARK, 169, .09, .31, .72, .67),
    ):
        for _ in range(total):
            radius = low+(high-low)*rng.random()**1.55
            for attempt in range(8):
                a = rng.random()*tau
                d = sqrt(rng.random())*(16.84-radius)
                x, y = d*cos(a), d*sin(a)
                if clearance(x, y) > .67*radius:
                    clump(slot, x, y, radius, width*rand(.76,1.17), depth*rand(.78,1.35), rng.choice((5,6,7)))
                    break

    # I piccoli grumi scuri risalgono lungo i fusti in modo irregolare.
    for u, v, radius in roots:
        for i in range(24):
            a = tau*(i+rand(-.35,.35))/24
            r = radius+rand(-.04,.36)
            x, y = u+r*cos(a), v+r*sin(a)
            clump(rng.choice((PEAT, PEAT, EARTH)), x, y, rand(.18,.46), rand(.59,.87), rand(.72,1.39), 6)

    # Fibre di cocco ricurve. Entrambe le estremità rientrano nella torba.
    for _ in range(135):
        a, heading = rng.random()*tau, rng.random()*tau
        d = sqrt(rng.random())*15.25
        x, y = d*cos(a), d*sin(a)
        if clearance(x,y) < .68:
            continue
        length = rand(.74, 2.92)
        bow, size = rand(-.42, .42), rand(.019,.059)
        path = []
        for j in range(8):
            t = j/7
            s, u = length*(t-.5), bow*sin(t*pi)+.042*sin(11*t)
            xx, yy = x+s*cos(heading)-u*sin(heading), y+s*sin(heading)+u*cos(heading)
            zz = height(xx, yy)+.13*sin(pi*t)-.31*abs(2*t-1)**5
            path.append((xx, yy, zz, size*(.54+.46*sin(pi*t))))
        m.tube(rng.choice((STRAW, BARK, BARK)), path, 5)


def pot(m, roots):
    unwrap = []
    _vessel(m, unwrap)
    for i in range(3):
        _sun(m, -pi/2+i*tau/3)
    _soil(m, roots)
    m.collision((0, 0, 17.5), (31, 31, 35))
    return unwrap
