"""Cuscinetti ovali delle cuffie. Misure in cm prima della rotazione sul rack."""

from math import ceil, cos, dist, floor, hypot, sin, tau
from random import Random

from ascolto import CENTER, FELT, WOOD, leather_cover


# X, raggio equatoriale, allungamento del foro, libertà della pelle.
# La cavità si allunga sul lato dell'orecchio e torna all'ovale della calotta
# in fondo, appena sopra la tela dell'altoparlante.
PROFILE = (
    (4.11, 3.281, .41, .32), (4.057, 3.447, .32, .235),
    (4.042, 3.602, .23, .216), (4.064, 3.761, .154, .22),
    (4.12, 3.922, .096, .29), (4.216, 4.084, .054, .39),
    (4.341, 4.235, .028, .52), (4.492, 4.37, .015, .69),
    (4.649, 4.474, 0., .84), (4.815, 4.542, 0., .95),
    (4.976, 4.587, 0., 1.), (5.125, 4.611, 0., .91),
    (5.257, 4.618, 0., .7), (5.346, 4.606, 0., .421),
    (5.411, 4.59, 0., .18), (5.463, 4.566, 0., .065),
    (5.512, 4.518, 0., 0.), (5.567, 4.477, 0., 0.),
    (5.642, 4.494, 0., 0.), (5.723, 4.563, 0., .056),
    (5.801, 4.596, 0., .17), (5.887, 4.605, 0., .39),
    (6.012, 4.588, 0., .6), (6.161, 4.548, 0., .66),
    (6.283, 4.493, 0., .53), (6.388, 4.418, 0., .32),
    (6.473, 4.309, 0., .11), (6.505, 4.172, 0., 0.),
    (6.61, 3.955, 0., 0.), (6.424, 2.713, 0., 0.),
    (6.275, 2.502, 0., 0.), (6.114, 2.347, 0., .03),
    (6.044, 2.335, .031, .07), (5.898, 2.324, .172, .3),
    (5.683, 2.296, .512, .64), (5.487, 2.269, .855, .762),
    (5.298, 2.258, .994, .88), (5.095, 2.28, 1., 1.),
    (4.898, 2.343, .984, .93), (4.72, 2.447, .936, .86),
    (4.568, 2.596, .842, .747), (4.432, 2.755, .719, .615),
    (4.302, 2.93, .599, .512), (4.196, 3.108, .513, .415),
)
COUNT = 384


def creases(side):
    # Le pieghe profonde si diramano allontanandosi dal bordino.
    # Ogni coppia ha una sua pendenza e si esaurisce a una quota diversa.
    rng = Random(49037+side)
    for i in range(32):
        angle = tau*(i+rng.uniform(-.39, .39))/32
        width = rng.uniform(.066, .123)
        depth = rng.uniform(.056, .127)
        slope = rng.uniform(-.127, .127)
        height = rng.uniform(4.76, 5.85)
        yield angle, width, depth, slope, height
        if rng.random() < .72:
            yield angle+.069, width*.639, depth*.48, slope-.076, height+.07


def relief(pleats, x, r):
    # Un leggero rialzo ai due lati del solco restituisce il volume
    # del rivestimento raccolto. Il profilo si annulla sui bordi del solco.
    cuts = [0.]*COUNT
    for angle, width, depth, slope, height in pleats:
        offset = x-height
        center = (angle+offset*slope+.052*sin(3*r+angle*7))*COUNT/tau
        # All'interno la circonferenza si dimezza. Compensare il passo
        # angolare evita che le pieghe più strette cambino verso.
        strength = depth*min(1., r/3.4)/(1+1.53*offset*offset)
        span = width*COUNT/tau*max(1., 4.12/r)
        for j in range(ceil(center-span), floor(center+span)+1):
            t = ((j-center)/span)**2
            cuts[j % COUNT] += strength*(1-t)**3*(1-8*t)
    return cuts


def skin(m, side):
    pleats = tuple(creases(side))
    rings = []
    for i, (x, r, oval, slack) in enumerate(PROFILE):
        px, pr = PROFILE[i-1][:2]
        qx, qr = PROFILE[(i+1) % len(PROFILE)][:2]
        size = hypot(qr-pr, qx-px)
        nx, nr = (qr-pr)/size, (px-qx)/size
        cuts = relief(pleats, x, r)
        row = []
        for j in range(COUNT):
            a = side*tau*j/COUNT
            # Il lato dietro l'orecchio è più spesso. Il lato rigido resta
            # piatto, così il risvolto si infila sempre sotto la ghiera.
            falloff = min(1., max(0., (5.42-x)/1.10))
            lean = falloff*(.099*cos(a)+.045*sin(2*a+.41*side))
            wave = .033*sin(5*a+side+1.37*r)+.016*cos(11*a+1.4*x)
            amount = slack*(cuts[(j*side) % COUNT]+wave)
            radius = r+nr*amount
            row.append((side*(x+lean+nx*amount),
                        radius*cos(a)-.085*oval*sin(a),
                        CENTER+(1.156*radius+.505*oval)*sin(a)))
        rings.append(row)
    return leather_cover(m, rings, True), rings


def trim(m, side, profile, count=128):
    angles = [side*tau*i/count for i in range(count)]
    m.loft(FELT, [[(side*x, r*cos(a), CENTER+1.156*r*sin(a))
                   for a in angles] for x, r in profile], closed=True)


def stitch(m, side, row, phase):
    # Segui la lunghezza reale dell'ovale anche dove si stringe.
    # Ogni estremità rientra sotto la pelle e la parte tesa la sfiora.
    lengths = [0.]
    for p, q in zip(row, row[1:]+row[:1]):
        lengths.append(lengths[-1]+dist(p, q))
    index = 0
    count = 88
    for i in range(count):
        strand = []
        for step, height in ((.05,-.042), (.146,.009), (.34,.023),
                             (.62,.022), (.736,.009), (.815,-.042)):
            position = (i+phase+step)*lengths[-1]/count
            while lengths[index+1] < position:
                index += 1
            u = (position-lengths[index])/(lengths[index+1]-lengths[index])
            p, q = row[index], row[(index+1) % COUNT]
            x, y, z = (v+u*(w-v) for v, w in zip(p, q))
            a = side*tau*(index+u)/COUNT
            strand.append((x+side*.019*(step-.4), y+height*cos(a),
                           z+height*sin(a), .021))
        m.tube(WOOD, strand, 6)


def cushion(m, side):
    wrap, rings = skin(m, side)
    # Il filetto centrale entra nella gola fra i due lembi ripiegati.
    trim(m, side, ((5.472,4.492), (5.479,4.551), (5.499,4.612),
                   (5.537,4.655), (5.591,4.669), (5.646,4.651),
                   (5.689,4.601), (5.699,4.543), (5.656,4.485)), 168)
    stitch(m, side, rings[14], 0.)
    stitch(m, side, rings[20], .143)
    # Legatura in tessuto contro la tela e guarnizione in battuta sul guscio.
    trim(m, side, ((6.011,2.365), (6.15,2.372), (6.172,2.288),
                   (6.126,2.231), (6.056,2.222), (6.003,2.257), (5.985,2.309)), 112)
    trim(m, side, ((6.381,4.271), (6.414,4.409), (6.464,4.46),
                   (6.56,4.473), (6.653,4.455), (6.734,4.395),
                   (6.777,4.293), (6.703,4.135), (6.496,4.085)))
    return [wrap]
