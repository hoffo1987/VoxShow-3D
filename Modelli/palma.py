"""Chamaedorea elegans da interni. Quattro esemplari nello stesso vaso.
Misure e riferimenti fotografici in docs/arte/075-palma.md.
"""

from math import cos, exp, pi, radians, sin, tau
from random import Random

import numpy as np


# Una fogliolina per striscia, dall'inserzione sulla rachide alla punta.
FIELDS = {
    "jade": (0, 0, 320, 2048), "emerald": (320, 0, 320, 2048),
    "young": (640, 0, 288, 2048), "old": (928, 0, 288, 2048),
    "back": (1216, 0, 320, 2048), "stem": (1536, 0, 256, 1504),
    "spine": (1792, 0, 256, 1504), "sheath": (1536, 1504, 288, 544),
    "scar": (1824, 1504, 224, 288), "flower": (1824, 1792, 224, 256),
}
LEAVES = {
    "jade":    ((.043, .199, .059), .407),
    "emerald": ((.036, .153, .069), .375),
    "young":   ((.149, .343, .062), .352),
    "old":     ((.085, .179, .034), .486),
    "back":    ((.093, .222, .098), .545),
}


def paint(kind, u, v, noise):
    """Nervature longitudinali, cerosità sul dorso e cicatrici dei vecchi piccioli."""
    grain = noise(203, 691)
    clouds = noise(6, 14)
    if kind in LEAVES:
        base, gloss = LEAVES[kind]
        side = 2*u-1
        d = abs(side)
        # Nervi quasi paralleli che convergono all'apice. Le due metà
        # della lamina si aprono con una piccola differenza di fase.
        f = d*(.91+.14*np.sin(pi*v)) + .007*clouds + .004*noise(4, 31)
        f += .009*np.tanh(32*side)
        keel = np.exp(-np.square(d/(.033+.025*(1-v))))
        crease = np.exp(-np.square((d-.074)/.018))
        main = np.exp(-np.square(np.sin(pi*(3.92*f+.10))/.218))
        hair = np.exp(-np.square(np.sin(pi*(20*f+.28*noise(11, 12)))/.30))
        channels = np.sin(tau*(7.8*f+.076*noise(7, 42)))
        # Apice e margini appena secchi nelle fronde inferiori.
        dry = np.zeros_like(u)
        if kind == "old":
            dry = np.clip((v-.97+.014*noise(9, 15)+.018*d)*65, 0, 1)
            dry += (1-dry)*np.clip((d-.994+.012*noise(7, 69))*37, 0, 1)
        edge = np.exp(-np.square((1-d)/.028))
        thread = np.minimum(.85*keel+.55*edge, 1.)
        wax = .006*noise(17, 45)+.012*main
        light = .915+.059*clouds+.035*noise(24, 18)+.035*grain
        light += (.11*main+.08*hair+.063*channels)*(1-keel)-.19*(1-v)**6
        rgb = []
        for b, yellow, straw in zip(base, (.363, .473, .095), (.342, .167, .036)):
            value = (b*light+wax)*(1-thread)+yellow*thread
            rgb.append(value*(1-dry)+straw*dry)
        relief = .91*keel-.36*crease+.30*main+.13*hair+.17*channels
        if kind == "back":
            relief *= -.73
        rough = gloss-.078*keel+.041*clouds+.014*channels+.22*dry
        return rgb, relief+.024*grain-.14*dry, np.clip(rough, .23, .735)

    angle = tau*u
    fiber = .5*np.cos(17*angle+.4*np.cos(20*v))+.5*np.sin(36*angle+clouds)
    fold = np.cos(4*angle+.22*np.cos(5*v))
    if kind == "flower":
        weight = np.clip(2.24*v+.025*grain, 0, 1)
        fold = np.cos(3*angle)
        a, b = (.293,.364,.051), (.965,.624,.038)
        fiber *= .2
    elif kind == "scar":
        weight = .5+.5*np.tanh((v-.42+.037*clouds)*14)
        a, b = (.073,.084,.028), (.376,.302,.109)
    elif kind == "sheath":
        weight = np.clip(v**1.25+.15*fold+.093*clouds, 0, 1)
        a, b = (.156,.267,.059), (.422,.341,.15)
    elif kind == "spine":
        weight = .55+.38*np.cos(angle)+.07*fold
        a, b = (.083,.223,.045), (.297,.405,.079)
    else:
        weight = np.clip(1.6*v+.12*clouds+.17*fold, 0, 1)
        a, b = (.106,.124,.044), (.091,.218,.048)
    light = .98+.088*fiber+.047*clouds+.033*grain
    color = [np.clip(light*(x+(y-x)*weight),.001,1.) for x,y in zip(a,b)]
    height = .27*fiber+.26*fold+.032*grain
    return color, height, np.clip(.48+.064*clouds+.02*grain, .26, .71)


UP = np.array((0., 0., 1.))


def _unit(v):
    return v / np.linalg.norm(v)


def _ray(angle):
    return np.array((cos(angle), sin(angle), 0.))


def _stalk(c, foot, crown, radius, rng):
    """Canna lievemente incurvata, internodi e vecchie guaine rimaste alla base."""
    low = np.array((*foot, 30.3))
    top = np.array(crown)
    bend = _ray(rng.uniform(0, tau))*rng.uniform(.8, 2.5)

    def center(t):
        return low+(top-low)*t+bend*sin(pi*t)

    root = center(2.5/(top[2]-low[2]))
    c.root(root[0],root[1],1.29*radius)
    steps = max(10,round((top[2]-low[2])/2.68))
    points, radii = [low], [1.32*radius]
    for i in range(1,steps):
        t = i/steps + rng.uniform(-.11,.11)/steps
        size = radius*(1+.33*exp(-19*t)-.19*t)
        p = center(t)
        for z, r in ((-.37,1),(-.09,1.066),(.15,1.039),(.38,.982)):
            points.append(tuple(p+UP*z))
            radii.append(r*size)
        c.tube("scar",[tuple(p+UP*z) for z in (-.128,-.066,.054,.107)],
               [size*r for r in (1.042,1.112,1.09,1.016)],0,0.,sides=12)
    c.tube("stem", [tuple(p) for p in points]+[tuple(top)], radii+[.81*radius], 0, 0., sides=14)
    # Resti ripiegati delle guaine più vecchie.
    for k in (1, 3):
        at = center(k/steps)
        outward = _ray(rng.uniform(0,tau))
        path = [tuple(at+outward*radius*(.86+t**2)+UP*t*3.65) for t in (0.,.19,.46,.74,.92,1.)]
        c.tube("sheath",path,[radius*s for s in (.40,.52,.45,.32,.115,.045)],0,0.,sides=10)
    return center

def _leaflet(c, kind, group, weight, frame, length, width, angle, sign, rng):
    """Una pinna chiusa. Il rilievo della costa e la piega continuano sul rovescio."""
    origin, axis, span, up = frame
    rise = rng.uniform(.048,.15)
    sweep = _unit(cos(angle)*axis+sign*sin(angle)*span+rise*up)
    across = _unit(np.cross(up,sweep))
    curl = rng.uniform(.09,.20)
    arc = rng.uniform(.065,.125)*length
    turn = rng.uniform(-.041,.041)*length
    twist = rng.uniform(-.31,.31)
    bank = sign*rng.uniform(-.09,.12)
    phase = rng.uniform(0,tau)
    top_uv = (0., .255, .5, .745, 1.)
    parts = (0.,.05,.14,.275,.415,.56,.694,.814,.908,.963,1.)
    prev = None
    for v in parts:
        # All'innesto resta tesa, sotto il proprio peso la punta si ripiega.
        mid = origin+sweep*(length*v)+up*(arc*v*(1-v))-UP*(length*curl*v**2.64)
        mid += across*turn*v*v
        tangent = _unit(length*sweep+up*(arc*(1-2*v))-UP*(2.64*length*curl*v**1.64)+across*2*turn*v)
        normal = _unit(np.cross(tangent,across))
        roll = bank+twist*v+.061*sin(phase+9*v)
        right = _unit(np.cross(normal,tangent))*cos(roll)+normal*sin(roll)
        normal = np.cross(tangent,right)
        outline = (.022+.11*(1-v)+sin(pi*v)**.645*(1.09-.59*v))
        half = width*.5*outline
        flex = weight + (1.-weight)*.84*v
        row = []
        for j,u in enumerate(top_uv):
            s = 2*u-1
            r = half*s*(1+.047*s*sin(4*v+phase))
            # La nervatura mediana è rilevata anche in silhouette radente.
            fold = (.085*(1-abs(s))-.08*s*s-.054*(j in (1,3)))*half
            h = (.022+.009*(j==2)+.012*(1-v))*(1-.63*v**7)
            core = mid+right*r+normal*fold
            row.append(tuple(c.vertex(tuple(core+normal*h*d),group,flex,v,sign*v) for d in (1,-1)))

        if prev is not None:
            for j in range(4):
                a, b = top_uv[j:j+2]
                uv = ((a,t),(a,v),(b,v),(b,t))
                c.face((prev[j][0],row[j][0],row[j+1][0],prev[j+1][0]),kind,uv)
                c.face((prev[j+1][1],row[j+1][1],row[j][1],prev[j][1]),"back",uv[::-1])
            c.face((prev[0][0],prev[0][1],row[0][1],row[0][0]),kind,
                   ((.008,t),(0,t),(0,v),(.008,v)),False)
            c.face((prev[-1][0],row[-1][0],row[-1][1],prev[-1][1]),kind,
                   ((.992,t),(.992,v),(1,v),(1,t)),False)
        if v in (0.,1.):
            for j in range(4):
                a, b = top_uv[j:j+2]
                face = (row[j][0],row[j+1][0],row[j+1][1],row[j][1])
                uv = ((a,v),(b,v),(b,.004+.992*v),(a,.004+.992*v))
                if v == 1.:
                    face, uv = face[::-1], uv[::-1]
                c.face(face,kind,uv,False)
        prev, t = row, v


def _frond(c, group, origin, azimuth, start, end, size, pairs, kind, rng):
    """Picciolo e rachide descrivono un arco continuo con una lieve torsione."""
    along = _ray(radians(azimuth))
    transverse = np.cross(UP,along)
    angle0, bend = radians(start), radians(end-start)
    length = size * 54.
    lean = rng.uniform(-.21,.21)
    roll = rng.uniform(-.52,.52)
    drift = rng.uniform(-2.2,2.2)
    thickness = rng.uniform(.94,1.04)*size**.43

    def frame(t):
        theta = angle0+bend*t
        p = origin+along*(length*(cos(angle0)-cos(theta))/bend)
        p = p+UP*(length*(sin(theta)-sin(angle0))/bend)+transverse*(drift*t*t)
        tangent = _unit(along*sin(theta)+UP*cos(theta)+transverse*(2*drift*t/length))
        normal = _unit(np.cross(tangent,transverse))
        bank = lean+roll*t
        span = np.cross(normal,tangent)*cos(bank)+normal*sin(bank)
        return p, tangent, span, np.cross(tangent,span)

    petiole = rng.uniform(.254,.315)
    fractions = [0,.025,.054,.11,.18] + [petiole+(1-petiole)*j/30 for j in range(31)]

    def radius(t):
        return thickness*(.415-.333*t + .235*exp(-24*t)+.047*exp(-((t-petiole)/.075)**2))

    def flex(t):
        return .917*t**1.24

    c.tube("spine",[tuple(frame(t)[0]) for t in fractions],[radius(t) for t in fractions],
           group,[flex(t) for t in fractions],sides=10)
    # La guaina copre il tratto basale e abbraccia il fusto.
    collar = [tuple(origin+along*(.10*x)+UP*x) for x in (-7.8,-6.8,-4.1,-.38,.45,1.3,1.85)]
    c.tube("sheath",collar,[.38,.72,.81,.82,.71,.51,.21],group,0.,sides=12)
    spacing = (1-petiole)/(pairs-.44)
    for i in range(pairs):
        q = i/(pairs-1)
        for sign in (-1,1):
            t = petiole+spacing*(i+.22*sign+rng.uniform(-.045,.045))
            spread = (64-18*q-17*q**4)+rng.uniform(-1.1,1.1)
            if kind == "young":
                spread *= .74
            reach = (13.+8.9*sin(pi*(q**.87)) - 2*q)*size*rng.uniform(.97,1.03)
            width = size**.55*(1.64+.46*sin(q*pi)-.22*q**4)*rng.uniform(.91,1.05)
            shade = kind
            if shade in ("jade","emerald") and rng.random()<.14:
                shade = "emerald" if shade=="jade" else "jade"
            _leaflet(c,shade,group,flex(t),frame(t),reach,width,radians(spread),sign,rng)

def _spike(c, origin, azimuth, height):
    """La foglia centrale è ancora raccolta lungo la lancia chiara."""
    radial = _ray(radians(azimuth))
    transverse = np.cross(UP,radial)

    def center(t):
        return origin+UP*(height*t)+radial*(height*.19*t**1.5)

    c.tube("spine",[tuple(center(j/9)) for j in range(10)],
           [.46,.44,.397,.356,.309,.244,.191,.14,.071,.023],0,0.,sides=9)
    for sign in (-1,1):
        for j in range(4):
            path = []
            for t in (0.,.1,.24,.41,.62,.85,.96,1.):
                s = .24+.11*j+sign*.012+t*(.327+.022*j)
                point = center(s)+sign*transverse*(.17+.48*t+.19*sin(pi*t))+radial*(.21*j-.28)
                path.append(tuple(point))
            c.tube("young",path,[.138,.244,.246,.22,.176,.129,.054,.021],0,0.,sides=6)


def _flowers(c, start, rng):
    """Una piccola infiorescenza fra i piccioli del fusto più alto."""
    forward = _ray(radians(-71))
    right = np.cross(UP,forward)

    def stalk(t):
        return start+forward*(19*t+2*sin(3*t))+UP*24*t+right*3.1*t*t

    c.tube("spine",[tuple(stalk(i/14)) for i in range(15)],[.265-.173*i/14 for i in range(15)],0,0.,sides=9)
    for i in range(8):
        t = .49+i*.066
        d = _ray(radians(-62+142*i))
        axis = _unit(.52*d+UP)
        lateral = np.cross(UP,d)
        normal = np.cross(axis,lateral)
        reach = rng.uniform(8.7,11.3)*(1.26-.56*t)
        base = stalk(t)
        count = rng.randint(8,12)

        def branch(s):
            return base+reach*(s*axis+(.25*d-.3*UP)*s*s)

        c.tube("spine",[tuple(branch(j/9)) for j in range(10)],
               [.104-.056*j/9 for j in range(10)],0,0.,sides=6)
        for j in range(count):
            u = .12+.86*(j+rng.uniform(-.18,.18))/(count-1)
            a = 2.44*j
            r = rng.uniform(.14,.213)*(1-.19*u)
            at = branch(u)
            out = _unit(lateral*cos(a)+normal*sin(a)+.21*UP)
            bud = [tuple(at+out*(k*r)) for k in (0.,.36,1.,1.62,1.95)]
            c.tube("flower",bud,[r*k for k in (.35,.81,1.,.75,.28)],0,0.,sides=8)


def grow(c):
    rng = Random(7519)
    # Posizione al suolo, sommità, raggio e foglie dal palco più vecchio al più recente.
    # Per ogni fronda: azimut, due angoli dalla verticale, scala, coppie e maturità.
    stems = (
        ((-1.6,3.8),(-1.,4.7,99.),.78,(
            (-106,42,110,.916,14,"jade"), (20,38,103,.918,15,"emerald"),
            (159,34,94,.926,14,"jade"), (-44,28,76,1.02,16,"jade"),
            (88,16,61,1.,15,"emerald"), (221,7,37,1.02,14,"young"))),
        ((-7.4,-1.2),(-12.4,-.6,79.),.681,(
            (231,36,119,.81,12,"old"), (76,33,96,.86,13,"emerald"),
            (186,21,74,.86,14,"jade"), (252,8,32,.845,12,"jade"))),
        ((6.5,2.7),(12.3,4.,74.),.647,(
            (42,43,123,.74,12,"jade"), (265,37,106,.84,13,"emerald"),
            (11,23,75,.818,13,"jade"), (153,10,54,.824,12,"young"))),
        ((.8,-7.2),(1.6,-12.1,59.),.582,(
            (300,42,116,.73,11,"old"), (187,39,106,.765,11,"jade"),
            (337,22,82,.742,12,"emerald"), (218,14,50,.756,12,"young"))),
    )
    group = 0
    for i,(foot, crown, radius, leaves) in enumerate(stems):
        center = _stalk(c,foot,crown,radius,rng)
        for k,spec in enumerate(leaves):
            at = center(1.-(len(leaves)-1-k)*2.65/(crown[2]-30.3))
            group += 1
            _frond(c,group,at,*spec,rng)
        _spike(c,np.array(crown),leaves[-1][0]+132,33.-i*4.4)
        if i==0:
            _flowers(c,center(.75),rng)
