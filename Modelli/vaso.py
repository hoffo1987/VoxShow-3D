"""Vaso della strelitzia. Nel fregio tornano il tramonto e gli echi del tappeto."""

from math import cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np


IVORY = "MI_Ceramica"
TEAL = "MI_Smalto"
HONEY = "MI_Miele"
CLAY = "MI_Argilla"
EARTH = "MI_Terra"
BARK = "MI_Corteccia"
PEAT = "MI_Torba"
STRAW = "MI_FibraSecca"
PERLITE = "MI_Perlite"


# I primi due campi accolgono il profilo srotolato. Gli altri sono
# campioni per gli inserti, il sottovaso e le frazioni del terriccio.
FINISH = {
    IVORY: (0, 0, 2048, 448), TEAL: (0, 448, 2048, 448),
    CLAY: (0, 896, 1024, 256), HONEY: (1024, 896, 1024, 256),
    EARTH: (0, 1152, 896, 896), PEAT: (896, 1152, 512, 512),
    BARK: (1408, 1152, 640, 512), STRAW: (896, 1664, 768, 384),
    PERLITE: (1664, 1664, 384, 384),
}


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


def pot_uv(data, unwrap, regions):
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

    # Un elemento per angolo di faccia. Sulle schegge in rilievo si mantiene
    # la proiezione dominante di comune.py. Sul terreno la scala resta metrica.
    winding = np.zeros(len(data.polygons), dtype=bool)
    for start, rings, _ in unwrap:
        winding[start:start+(len(rings)-1)*len(rings[0])] = True
    coords = np.empty(2*len(uv), dtype=np.float32)
    uv.foreach_get("uv", coords)
    coords = coords.reshape((-1, 2))
    sizes = np.empty(len(data.polygons), dtype=np.int32)
    data.polygons.foreach_get("loop_total", sizes)
    turned = np.repeat(winding, sizes)
    # Ogni campione conserva almeno 10 px di margine per le mip.
    face_regions = np.repeat(np.array(regions), sizes)
    for slot, (x, y, w, h) in FINISH.items():
        mask = face_regions == slot
        local = coords[mask]
        local[turned[mask]] /= (1.17, .54)
        flat = ~turned[mask]
        if slot in (IVORY, TEAL, HONEY, CLAY):
            local[flat] = .5+local[flat]/.84
        else:
            # Sui fianchi di corteccia e grumi la seconda coordinata è la
            # quota. Centrala sul terriccio per non schiacciarla a bordo UV.
            local[flat & (local[:, 1] > .21), 1] -= .33
            local[flat] = .5+local[flat]/.42
        coords[mask] = ((x+10, y+10) + np.clip(local, 0, 1)*(w-20, h-20))/2048
    uv.foreach_set("uv", coords.ravel())


def _wall(a, z):
    # La bombatura e le piccole eccentricità di tornitura valgono anche per il bassorilievo.
    return 18.77-.0098*(z-21.8)**2 + .071*sin(3*a+.16*z) + .038*cos(7*a-.1*z)


def _vessel(m, unwrap):
    # Sottovaso con anello d'appoggio in argilla nuda e bordino miele ripiegato.
    _turn(m, unwrap, 144, (
        (.23, 12.6, CLAY), (.04, 12.98, CLAY), (0, 13.2, CLAY), (0, 14.28, CLAY),
        (.08, 14.54, CLAY), (.35, 14.73, TEAL), (.49, 16.06, TEAL), (.69, 16.69, TEAL),
        (1.05, 17.24, TEAL), (1.88, 18.08, TEAL), (2.14, 18.23, HONEY),
        (2.28, 18.22, TEAL), (2.55, 18.64, TEAL), (2.87, 18.95, TEAL), (3.17, 19.03, HONEY),
        (3.48, 18.98, HONEY), (3.68, 18.84, TEAL), (3.79, 18.52, TEAL),
        (3.68, 18.16, TEAL), (3.45, 17.93, TEAL), (2.13, 16.42, TEAL),
        (1.82, 15.93, TEAL), (1.75, 15.48, TEAL),
    ), 17.7)

    def wave(a):
        t = 3*(a+pi/2)
        return 16.48-3.85*cos(t)+.54*sin(2*t)-.27*sin(t)+.066*sin(13*a+.3)+.043*cos(19*a)

    def stripe(offset, relief, slot):
        return (lambda a: wave(a)+offset, lambda a, z: _wall(a, z)+relief, slot)

    def reeds(a, z):
        # Le coste sotto la pancia si riassorbono prima del primo filetto.
        height = max(0., min(1., (z-5.3)/(wave(a)-5.3)))
        groove = (.5+.5*cos(30*a+.31*sin(3*a)+.24*height))**1.45
        return _wall(a, z)-.39*groove*sin(pi*height)**.61

    _turn(m, unwrap, 240, (
        # Piede rientrante e spalla scanalata.
        (2.08, 11.55, CLAY), (1.74, 12.03, CLAY), (1.74, 13.15, CLAY),
        (1.89, 13.59, CLAY), (2.18, 13.75, CLAY), (3.77, 13.89, CLAY),
        (4.25, 14.03, CLAY), (4.48, 14.27, HONEY), (4.81, 15.34, HONEY),
        (5.06, 15.65, TEAL), (5.54, 15.93, TEAL), (6.32, reeds, TEAL),
        (7.34, reeds, TEAL), (8.31, reeds, TEAL), (8.49, reeds, TEAL),
        (lambda a: 8.49+.24*(wave(a)-8.49), reeds, TEAL),
        (lambda a: 8.49+.53*(wave(a)-8.49), reeds, TEAL),
        (lambda a: 8.49+.79*(wave(a)-8.49), reeds, TEAL),
        (lambda a: wave(a)-.34, reeds, TEAL),
        # Le fasce fanno parte della parete senza sovrapporre due superfici.
        stripe(-.13, .02, TEAL), stripe(0, .04, IVORY), stripe(.38, .04, TEAL),
        stripe(.89, .04, HONEY), stripe(1.05, .13, HONEY), stripe(1.85, .13, HONEY),
        stripe(2.01, .04, CLAY), stripe(2.73, .04, IVORY), stripe(2.85, 0, IVORY),
        (lambda a: 11.5+.66*wave(a), _wall, IVORY),
        (lambda a: 20.25+.34*wave(a), _wall, IVORY),
        (28.64, _wall, IVORY), (28.86, 18.31, HONEY),
        (29.02, 18.32, IVORY), (29.18, 18.16, IVORY), (29.84, 18.09, IVORY), (30.16, 18, TEAL),
        (30.38, 17.89, IVORY), (30.58, 18, IVORY), (31.08, 18.01, IVORY),
        (31.49, 17.91, IVORY), (31.83, 17.95, HONEY), (32.22, 18.1, TEAL),
        # Collo stretto e orlo arrotolato. I trattini sul labbro si vedono dall'alto.
        (32.53, 18.39, TEAL), (33.04, 19.11, TEAL), (33.56, 19.42, TEAL),
        (34.13, 19.5, TEAL), (34.78, 19.45, TEAL), (35.28, 19.25, HONEY),
        (35.61, 18.95, IVORY), (35.84, 18.63, IVORY),
        (35.96, 18.32, lambda i: TEAL if i % 10 in (0,1,5) else IVORY),
        (36, 18.04, lambda i: TEAL if i % 10 in (0,1) else IVORY),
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
        # Un lato è assestato dopo l'annaffiatura. Una piccola conca
        # corre lungo la parete del vaso.
        d_wall = hypot(x, y)
        return (32.91-.0031*d_wall*d_wall + bank + lump + .27*sin(.33*x-.17*y)
                -.61*exp(-((d_wall-15.56)/.86)**2))

    # I bordi del letto entrano sotto la parete interna.
    count = 140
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
        (PEAT, 422, .19, .79, .82, .68), (EARTH, 445, .14, .59, .86, .71),
        (BARK, 55, .28, .79, .43, .35), (STRAW, 51, .28, .96, .31, .29),
        (PERLITE, 148, .112, .414, .84, .93), (BARK, 125, .09, .31, .72, .67),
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

    # Le scaglie di corteccia hanno due facce longitudinali sfibrate,
    # una fenditura e una testa spezzata. La sezione bassa entra nel suolo.
    for _ in range(102):
        a = rng.random()*tau
        length = rand(.74, 1.63)
        r = sqrt(rng.random())*(16.38-length)
        x, y = r*cos(a), r*sin(a)
        if clearance(x,y) < .83*length:
            continue
        heading = rng.random()*tau
        width = length*rand(.29,.64)
        twist, bevel = rand(-.22,.22), rand(.09,.34)
        z = height(x, y)
        rings = []
        for j in range(5):
            u = j/2-1
            w = width*(1-.41*u**4)*rand(.89,1.08)
            ring = []
            for v, h in ((-.81,-.65), (.84,-.65), (1,.08), (.82,.22), (.16,.32),
                         (.08,.16), (-.12,.29), (-.83,.21), (-1,.04)):
                s = length*(u+u**4*rand(-.14,.14))
                t = w*(v+.13*cos(4*u))
                zz = z+length*(h+twist*u+bevel*(1-u*u)+rand(-.037,.037))
                ring.append((x+s*cos(heading)-t*sin(heading), y+s*sin(heading)+t*cos(heading), zz))
            rings.append(ring)
        m.loft(BARK, rings, False)

    # I piccoli grumi scuri risalgono lungo i fusti in modo irregolare.
    for u, v, radius in roots:
        for i in range(19):
            a = tau*(i+rand(-.35,.35))/19
            r = radius+rand(-.04,.36)
            x, y = u+r*cos(a), v+r*sin(a)
            clump(rng.choice((PEAT, PEAT, EARTH)), x, y, rand(.18,.46), rand(.59,.87), rand(.72,1.39), 6)

    # Fibre di cocco ricurve. Entrambe le estremità rientrano nella torba.
    for _ in range(180):
        a, heading = rng.random()*tau, rng.random()*tau
        d = sqrt(rng.random())*15.25
        x, y = d*cos(a), d*sin(a)
        if clearance(x,y) < .68:
            continue
        length = rand(.83, 3.42)
        bow, size = rand(-.42, .42), rand(.019,.059)
        path = []
        for j in range(8):
            t = j/7
            s, u = length*(t-.5), bow*sin(t*pi)+.042*sin(11*t)
            xx, yy = x+s*cos(heading)-u*sin(heading), y+s*sin(heading)+u*cos(heading)
            zz = height(xx, yy)+.19*sin(pi*t)-.49*abs(2*t-1)**5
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


def glaze_atlas(folder):
    """Smaltatura a immersione e le cinque componenti del terriccio."""
    from superfici import field, write

    swatches = {
        IVORY: ((.764, .596, .39), .38), TEAL: ((.015, .187, .208), .26),
        CLAY: ((.412, .103, .034), .64), HONEY: ((.849, .352, .068), .32),
        EARTH: ((.075, .032, .017), .72), PEAT: ((.041, .018, .009), .75),
        BARK: ((.239, .091, .037), .65), STRAW: ((.363, .188, .073), .68),
        PERLITE: ((.702, .652, .536), .72),
    }
    buffers = np.zeros((5, 2048, 2048), dtype=np.float32)
    for i, (name, (x, y, w, h)) in enumerate(FINISH.items()):
        u, v, noise = field(w, h, 202612+i)
        tint, rough = swatches[name]
        grain = noise(w, h)
        if name in (IVORY, TEAL, CLAY, HONEY):
            # La vetrina si raccoglie in colature più scure, sul gres si
            # aprono macchie di ossido diverse per dimensione e alone.
            flux = noise(105, 8)
            glaze = noise(23, 7)+.62*flux+.26*noise(358,28)
            dots = noise(w//3, h//3)+.29*grain
            iron = np.clip((dots-1.85)*1.79, 0, 1)
            halo = np.clip((dots-1.28)*1.24, 0, 1)
            wheel = np.sin(v*2*pi*65+.52*noise(5,39)+.27*glaze)
            light = .96+.022*grain+.019*wheel-.71*iron-.149*halo
            light += (.139 if name == TEAL else .035)*glaze
            rgb = [color*light for color in tint]
            if name == TEAL:
                pool = np.clip(.45*glaze+.3*noise(403,34)-.15, 0, 1)
                rgb[0] += .046*pool
                rgb[1] += .049*pool
            relief = .14*wheel+.082*glaze-.49*iron+.046*grain
            rough += .035*glaze+.146*iron+.029*grain
        else:
            stones = noise(w//7,h//7)
            fibers = noise(18,119)
            grit = noise(w//2, h//2)
            crack = np.exp(-np.square((stones+.32*grit)/.21))
            wet = np.clip(.43+.31*noise(11,14)-.185*stones, 0, 1)
            rough += .048*grit-.131*wet
            relief = .91*stones+.54*grit+.18*grain-.65*crack
            light = .86+.24*stones+.154*grit+.117*grain-.29*crack-.147*wet
            if name in (BARK, STRAW):
                light += .26*fibers
                relief += .62*fibers
            if name == PERLITE:
                light = .84+.087*grain+.156*stones
                relief *= .58
            rgb = [color*np.clip(light,.16,1.63) for color in tint]
        buffers[:, y:y+h, x:x+w] = np.stack((*rgb, relief, 128/255+(rough-.48)/.55))
    write(folder, "Gres", buffers[:3], buffers[3], buffers[4], wrap=False)
