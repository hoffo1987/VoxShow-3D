"""Monstera deliciosa. Lamina cordata con fori passanti e lobi di età diverse.

Le due coordinate seguono la venatura. Una parte dalla costa e corre verso
l'orlo, l'altra procede dall'articolazione verso l'apice. Misure in cm.
"""

from math import cos, exp, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np


FIELDS = {
    "jade": (0, 0, 1024, 1024), "moss": (1024, 0, 1024, 1024),
    "back": (0, 1024, 832, 1024), "lime": (832, 1024, 768, 1024),
    "stalk": (1600, 1024, 192, 1024), "stem": (1792, 1024, 128, 1024),
    "root": (1920, 1024, 128, 1024),
}
# Le principali raccolgono la rete minuta al centro di ogni lobo.
CUTS = (0., .067, .158, .259, .376, .509, .656, .818, 1.)
MID = tuple((a+b)*.5 for a, b in zip(CUTS, CUTS[1:]))
UP = np.array((0., 0., 1.))


def paint(kind, u, v, noise):
    """Cera scura, luce sul rovescio glauco e fasci vascolari a rilievo."""
    fine = noise(322, 715)
    motes = noise(57, 91)
    stain = noise(9, 13)
    if kind in ("stem", "stalk", "root"):
        phase = tau*u+.035*np.sin(tau*v+5*u)
        silk = .38*np.sin(8*phase)+.42*np.sin(17*phase+2*v)+.19*np.sin(42*phase)
        silk += .31*motes+.18*fine
        base = {"stem": (.068, .151, .048), "stalk": (.091, .218, .057),
                "root": (.144, .077, .031)}[kind]
        if kind == "root":
            ring = np.maximum(0., noise(3, 73)+.16*fine)
            wear = np.clip(.17+.16*stain+.18*ring, 0., .64)
            light = .81+.17*silk+.09*motes
            rgb = [channel*light+wear*w for channel, w in zip(base, (.24, .17, .086))]
            relief = .5*ring+.15*silk+.13*motes
            return rgb, relief, np.clip(.62+.036*silk+.04*stain, .4, .72)
        knuckle = np.exp(-((v-.93)/.053)**2) if kind == "stalk" else .18
        pale = np.clip(.18*stain+.16*(1-v)+.42*knuckle, 0., .65)
        light = .88+.10*silk+.097*stain-.06*np.sin(phase*3)
        rgb = [(b*(1-pale)+g*pale)*light for b, g in zip(base, (.32, .437, .116))]
        pleat = np.sin(500*v+.44*silk)*knuckle
        return rgb, .49*silk+.24*pleat, np.clip(.43+.024*fine+.027*silk, .28, .62)

    blade, rib, gloss = {
        "jade": ((.019, .145, .055), (.206, .323, .084), .325),
        "moss": ((.043, .193, .058), (.319, .427, .107), .38),
        "lime": ((.108, .328, .071), (.449, .587, .154), .37),
        "back": ((.092, .231, .114), (.341, .476, .211), .536),
    }[kind]
    d = abs(2*u-1.)
    warp = v+.004*stain*d+.006*np.sin(15*v+4*d)*d
    primary, recess = np.zeros_like(v), np.zeros_like(v)
    for t in MID:
        width = .0048*(1-.64*d)*(1-.32*t)
        primary += np.exp(-((warp-t)/width)**2)
        recess += np.exp(-((warp-t)/(width*4.4))**2)
    costa = np.exp(-(d/(.016+.012*(1-v)**3))**2)
    trough = np.exp(-((d-.029)/.014)**2)
    # Nervature secondarie oblique. Reticolo più fine fra due vene.
    phase = (v-.026*d+.018*d*d)*73+.32*stain+.043*motes
    fil = np.exp(-(np.sin(pi*phase)/.25)**2)
    reticle = np.exp(-(np.sin(pi*(44*u+10*v+.47*stain+.086*motes))/.38)**2)
    micro = .58*fil+.20*reticle+.22*motes
    edge = np.exp(-((1-d)/.013)**2)
    crease = np.exp(-((warp-.012)/.023)**2)
    freckles = np.clip((motes+fine*.48-2.1)*.52, 0., 1.)
    patina = np.clip((v**18+.42*d**8+.1*stain+freckles-.61)*1.24, 0., 1.)
    patina *= {"jade": .18, "moss": .63, "lime": .02, "back": .26}[kind]
    field = .91+.071*stain+.048*micro+.024*fine+.06*np.sin(7*v)-.105*crease
    field += .08*np.tanh((u-.5)*16)-.108*recess-.14*trough
    highlight = np.clip(.72*costa+.37*edge+.31*primary+.079*fil, 0., .90)
    rgb = [(b*field*(1-highlight)+r*highlight)*(1-patina)+ochre*patina
           for b, r, ochre in zip(blade, rib, (.307, .168, .053))]
    relief = .048*fine+.218*micro-.17*edge+.55*primary-1.08*recess
    relief += .96*costa-.43*trough-.32*patina
    rough = gloss+.021*motes+.036*stain+.041*recess+.18*patina
    return rgb, relief*(-.79 if kind=="back" else 1.), np.clip(rough, .235, .72)


def _radial(angle):
    a = radians(angle)
    return np.array((cos(a), sin(a), 0.))


def _boundaries(rng, cuts, holes):
    """Ogni fila descrive la fine di un lobo e l'inizio del successivo.

    I bordi delle due metà condividono i vertici finché non incontrano
    un'asola. Poi divergono su due archi e si richiudono nella punta interna.
    """
    for i, t in enumerate(CUTS):
        split = i in cuts
        eye = i in holes
        a = rng.uniform(.071, .11)
        b = a + rng.uniform(.085, .158)
        c = b + rng.uniform(.065, .134)
        wave = rng.uniform(-.012, .012) if i not in (0, len(CUTS)-1) else 0
        ap = rng.uniform(.012, .022)
        slit = rng.uniform(.013, .023)
        grid = (0., .019, a*.59, a, a+(b-a)*.07, a+(b-a)*.25, (a+b)*.5,
                b-(b-a)*.25, b-(b-a)*.07, b, (b+c)*.5, c, c+.023, c+.11,
                c+.23, .674, .806, .902, .972, 1.)
        if not cuts:
            grid = (0., .022, .083, .166, .253, .366, .48, .603, .722, .845, .947, 1.)
        lower, upper = [], []
        for q in grid:
            center = t+wave*q*(1.3+.32*sin(8*q))
            gap = 0.
            if eye and a<q<b:
                f = (q-a)/(b-a)
                gap = ap*sqrt(4*f*(1-f))*(1.22-.48*f)
            if split and q>c:
                f = (q-c)/(1-c)
                gap = slit*(.38*sqrt(f)+.44*f+.60*f**5)
            lower.append((q, center-gap))
            upper.append((q, center+gap))
        yield lower, upper


def _inset(u,v,du,dv):
    return min(1.,max(0.,u+du)),min(1.,max(0.,v+dv))


def _blade(c, joint, angle, pitch, roll, length, width, group, age, seed):
    """Spessore reale anche lungo le asole. La piega segue la costa."""
    rng = Random(seed)
    radial = _radial(angle)
    tangent = radial*cos(radians(pitch))+UP*sin(radians(pitch))
    axis = _radial(angle+90)
    side = axis*cos(radians(roll)) + np.cross(tangent, axis)*sin(radians(roll))
    normal = np.cross(tangent, side)
    bend = rng.uniform(.073, .11)
    curl = rng.uniform(-.094, .094)
    phase = rng.uniform(0., tau)
    field = "lime" if group==18 else ("moss", "moss", "jade", "jade")[age]
    uv = {}
    back = {}
    vertices = {}
    boundary = {}

    def point(q, t):
        key = (round(q, 9), round(t, 9))
        if key in vertices:
            return vertices[key]
        d = abs(q)
        # Angolo delle vene crescente verso la punta. Le prime si
        # spingono oltre il picciolo e delineano il seno a cuore.
        w = .023-.016*t**8+1.654*(1-exp(-8.6*t))*(1-t)**1.29
        w *= 1+.038*sin(21*t+phase)*d+.029*sin(67*t-2*phase)*d**6
        offset = w*d*(-.57*exp(-5.4*t)+.47*t+.059*w*d)
        y = t+offset
        x = w*q
        vein = sum(exp(-((t-mid)/.019)**2) for mid in MID)
        lift = bend*sin(pi*y)-.052*d**1.95*w+.034*abs(x)+curl*x*t
        lift += w*(.012*sin(44*t+phase+4*q)*d*d-.005*vein*d)
        lift += .012*sin(70*t+phase)*w*d**5
        position = joint+length*(y*tangent+lift*normal)+width*x*side
        rib = exp(-(d/.028)**2)
        weight = min(1., .55+.38*t+.16*d)
        up = c.vertex(tuple(position+normal*(.039+.028*rib)), group, weight, t, q)
        low = c.vertex(tuple(position-normal*(.039+.169*rib*(1-t)**1.3)), group, weight, t, q)
        uv[up] = uv[low] = ((q+1)*.5, t)
        back[up] = low
        vertices[key] = up
        return up

    def triangle(i,j,k):
        c.face((i,j,k),field,(uv[i],uv[j],uv[k]))
        c.face((back[k],back[j],back[i]),"back",(uv[k],uv[j],uv[i]))
        for a,b in ((i,j),(j,k),(k,i)):
            if (b,a) in boundary:
                del boundary[b,a]
            else:
                boundary[a,b] = True

    for hand in (1, -1):
        split = ([], [2,4], [1,2,3,4,5], [1,2,3,4,5,6])[age][:]
        if split and rng.random()<.54:
            split.remove(rng.choice((split[0],split[-1])))
        holes = [i for i in split if i<=5 and rng.random() < (0.,.05,.44,.89)[age]]
        curves = list(_boundaries(rng, split, holes))
        for band, ((_, lo), (hi, _)) in enumerate(zip(curves, curves[1:])):
            n = (5 if age else 4) + (2 if band in (0,7) else 0)
            for i in range(n+1):
                f = .5-.5*cos(pi*i/n)
                row = [point(hand*(x+(u-x)*f), y+(v-y)*f) for (x,y),(u,v) in zip(lo,hi)]
                if i:
                    for j in range(len(row)-1):
                        a,b,h,g = prev[j],row[j],row[j+1],prev[j+1]
                        if hand<0:
                            g,b = b,g
                        triangle(a,b,h)
                        triangle(a,h,g)
                prev = row
    # La costa continua nel dorso con la stessa curvatura del lembo.
    # Il suo primo tratto abbraccia il ginocchio e il suo apice si assottiglia.
    midline = sorted(t for q,t in vertices if q==0)
    midline = [t for t in midline if t<=.925]
    spine = [joint+length*(t*tangent+bend*sin(pi*t)*normal)
             -normal*(.067+.064*(1-t)) for t in midline]
    c.tube("stalk",spine,[.035+.0076*length*(1-t)**1.54 for t in midline],
           group,[.55+.38*t for t in midline],9)
    # Tutti i bordi non condivisi, inclusi quelli di ciascun foro.
    for i,j in boundary:
        u,v = uv[i]
        s,t = uv[j]
        # Piccola fascia perpendicolare al taglio, verso l'interno del lobo.
        size = .003/sqrt((s-u)**2+(t-v)**2)
        du,dv = (t-v)*size,(u-s)*size

        c.face((j,i,back[i],back[j]),field,
               ((s,t),(u,v),_inset(u,v,du,dv),_inset(s,t,du,dv)),False)


def _stem(c, base, lean, height, phase):
    """Tralcio con i cuscinetti delle guaine e qualche cicatrice bruna."""
    origin = np.array((*base, 31.))
    c.root(*base, 1.52)

    def center(z):
        f = (z-31)/(height-31)
        return (origin+(z-31)*UP+f*(_radial(lean)*5)
                +_radial(phase)*sin(9*f)*.57+_radial(phase+90)*sin(6*f)*.36)

    zz = np.linspace(30.5, height, 48)
    c.tube("stem",[center(z) for z in zz],np.linspace(1.48,.93,48),0,0.,16)
    for i, z in enumerate((38., 42.6, 48.)):
        k = 1.5-.062*i
        c.tube("root",[center(z+h) for h in (-.31, -.12, .13, .32)],
               [k-.09, k+.062, k+.069, k-.06],0,0.,16)

    # La radice avventizia curva sotto il nodo e torna nella terra.
    for i, z in enumerate((55., height-6)):
        direction = _radial(lean+(-36 if i else 61))
        p = center(z)
        end = _radial(lean+(-46 if i else 54))*(11.7+.61*i)
        path, radii = [], []
        for j in range(31):
            s = (j/30)**1.37
            tip = p*(1-s)+s*(end+30.5*UP)
            bow = 6.7*(1-exp(-16*s))*(1-s)
            tip += bow*direction+UP*(z-30.5)*s*(1-s)*.82
            tip += sin(3*pi*s)*_radial(lean+60)*.82
            path.append(tip)
            radii.append(.31+.19*(1-s)**3+.04*sin(38*s))
        a,b = path[-2:]
        root = b + (a-b)*(32.8-b[2])/(a[2]-b[2])
        c.root(root[0],root[1],.49)
        c.tube("root",path,radii,0,0.,9)
    return center


def _petiole(c, origin, joint, angle, group, length):
    """Picciolo leggermente arcuato e rigonfiamento del ginocchio alla lamina."""
    out = _radial(angle)
    H = joint[2]-origin[2]
    foot = origin + out*.55
    control = origin+UP*(.47*H)+out*7.7
    radius = .32+.011*length
    t = np.linspace(0., 1., 23)
    approach = joint-out*3.4-UP*.9
    path = [(1-x)**3*foot+3*x*(1-x)**2*control+3*x*x*(1-x)*approach+x**3*joint for x in t]
    girth = [radius*(1.12-.49*x+.39*exp(-((x-.938)/.065)**2)+.32*exp(-(x/.13)**2)) for x in t]
    weights = .55*t**1.5
    c.tube("stalk",path,girth,group,weights,13)
    # Le pieghe corte e il profilo svasato indicano il nodo di origine.
    c.tube("stem",[origin+UP*z+out*x for z,x in
                   ((-1.6,-.27),(-.78,-.19),(-.25,0),(.36,.15),(.72,.15),(1.6,.12))],
           [1.01,1.49,1.61,1.42,1.31,.86],0,0.,16)


def grow(c):
    # Tre talee coltivate nello stesso vaso. Le foglie più basse rimangono
    # piccole e compatte, le grandi prendono la luce con pendenze diverse.
    left = _stem(c,(-5.,2.8),148,90.,113)
    right = _stem(c,(5.6,2.),26,86.,263)
    front = _stem(c,(-.8,-5.7),269,96.,337)
    # Tralcio, nodo Z, azimut, distanza e quota del ginocchio, orientamento,
    # caduta, rotazione, lunghezza dalla costa, semilarghezza, maturità.
    leaves = (
        (left,  45, 165, 32, 63, 168,-47, 12, 17,  8, 0),
        (front, 47, 212, 24, 68, 208,-43, -7, 18,  8, 0),
        (front, 52, 276, 32, 69, 294,-36, 15, 20,  9, 1),
        (right, 45, 342, 32, 60, 352,-54, -9, 17,  8, 0),
        (right, 50,  45, 28, 69,  47,-57,  8, 19,  9, 0),
        (left,  51, 104, 29, 75, 110,-39,-15, 18,  8, 1),
        (left,  58, 182, 29, 84, 183,-31, -7, 24, 11, 1),
        (front, 60, 250, 28, 91, 242,-50, 12, 26, 13, 2),
        (right, 59, 310, 29, 90, 318,-41,-15, 25, 12, 2),
        (right, 68,  20, 27, 91,  21,-40,  7, 26, 13, 2),
        (right, 74,  75, 29, 98,  86,-44,-18, 24, 12, 1),
        (left,  68, 130, 27, 96, 128,-41, 16, 29, 14, 2),
        (left,  77, 198, 24,114, 222,-44,-18, 32, 15, 3),
        (right, 85, 357, 19,114, 337,-48, 15, 34, 16, 3),
        (right, 80,  62, 21,126,  69,-42, -8, 33, 16, 2),
        (left,  89, 140, 16,131, 135,-31, 14, 36, 17, 3),
        (front, 83, 276, 20,127, 263,-55,  7, 36, 18, 3),
        (front, 95,   7,  7,142,  15,-12, -8, 25, 11, 1),
    )
    for group, spec in enumerate(leaves,1):
        where,z,direction,r,h,angle,pitch,roll,length,width,age = spec
        joint = r*_radial(direction)+h*UP
        _petiole(c,where(z),joint,angle,group,length)
        _blade(c,joint,angle,pitch,roll,length,width,group,age,75100+group)
