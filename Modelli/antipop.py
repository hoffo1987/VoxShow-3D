"""Filtro da studio del 048. Quote in cm nella posa locale della testata."""

from math import atan2, cos, sin, tau

from braccio import AXIS, BLACK, BRASS, ENAMEL, INK, RUBBER, STEEL, knurl, socket

FRONT = (0, -1, 0)
JOINT = (-25.56, -10.4, 80.14)


def frame(m):
    # La battuta interna serra 1,2 mm di velo lungo il raggio. La superficie
    # a Y = -10 è riservata al disco indipendente da 124,8 mm della stanza.
    def rim(slot, profile, side=1):
        if side < 0:
            profile = reversed(profile)
        m.loft(slot, [[(-30+r*cos(i*tau/160), -10-side*depth, 86+r*sin(i*tau/160))
                       for i in range(160)] for depth, r in profile], closed=True)

    for side in (-1, 1):
        # Due semigusci, sede dello spessore centrale e labbro d'appoggio.
        rim(BLACK, [(.014,6.46), (.047,6.54), (.074,6.587), (.115,6.60),
                    (.373,6.60), (.436,6.581), (.476,6.535), (.488,6.49),
                    (.488,6.271), (.471,6.239), (.419,6.209), (.324,6.194),
                    (.208,6.194), (.177,6.24), (.177,6.303), (.014,6.303)], side)
        rim(RUBBER, [(.004,6.31), (.175,6.31), (.175,6.219), (.256,6.191),
                     (.244,6.156), (.194,6.128), (.119,6.12), (.004,6.12)], side)
    rim(BRASS, [(-.042,6.521), (-.032,6.563), (.032,6.563), (.042,6.521),
                (.041,6.306), (-.041,6.306)])

    # Sei viti sul lato del lettore, boccole cieche sulla controflangia.
    for i in range(6):
        a = tau*(i+.30)/6
        x, z = -30+6.383*cos(a), 86+6.383*sin(a)
        m.collar(RUBBER, (x,-10.481,z), AXIS, .149, .111, .049, 24)
        socket(m, (x,-10.49,z), FRONT, .12, BRASS)
        m.collar(BLACK, (x,-9.514,z), AXIS, .127, .092, .066, 24)
        m.rod(STEEL, (x,-9.534,z), (x,-9.491,z), .095, 20)

    # La piccola targhetta è sul cerchio, il telo resta indipendente.
    plate = (90, 0, 0)
    m.box(BRASS, (-30,-10.514,79.51), (2.12,.694,.142), .306,.041,6,plate)
    m.box(ENAMEL, (-30,-10.571,79.51), (2.02,.604,.07), .272,.022,6,plate)
    for sign in (-1, 1):
        socket(m, (-30+sign*.76,-10.603,79.51), FRONT, .092, BRASS)
    for i, size in enumerate((.29, .63, 1.01, .54, 1.19, .74, .31)):
        m.box(INK, (-30+(i-3)*.153,-10.608,79.51),
              (.079,.393*size,.019), .038,0,4,plate)


def gooseneck(m):
    # Dal perno orizzontale alla boccola verticale. L'asse segue un quarto
    # di cerchio nel piano YZ, con uno scarto graduale di 5,6 mm lungo X.
    x, y, _ = JOINT
    radius = 6.18

    def axis(t):
        a = t*tau/4
        return (-25+(x+25)*t*t*(3-2*t), y+radius*(1-sin(a)), 72+radius*(1-cos(a)))

    m.tube(RUBBER, [(*axis(i/48),.333) for i in range(49)], 20)
    # Il filo è continuo fino all'interno dei due manicotti. Due direzioni
    # ortogonali alla tangente evitano di schiacciare le spire nella curva.
    turns, steps = 58, 24
    wire = []
    for i in range(turns*steps+1):
        t = i/(turns*steps)
        px, py, pz = axis(t)
        a = tau*t/4
        tilt = atan2((x+25)*6*t*(1-t), radius*tau/4)
        u, v = .338*cos(tau*i/steps), .338*sin(tau*i/steps)
        wire.append((px-v*cos(tilt),
                     py+u*sin(a)-v*sin(tilt)*cos(a),
                     pz+u*cos(a)+v*sin(tilt)*sin(a), .071))
    m.tube(BLACK, wire, 8)


def mount(m):
    # Codolo da 13,4 mm, spallamento contro la rondella del polso e
    # ghiera che si stringe a mano. Il gommino protegge la prima spira.
    m.tube(STEEL, [(-25,-d,72,r) for d,r in (
        (2.60,.67), (2.87,.67), (2.878,.784), (2.915,.809), (3.02,.809),
        (3.056,.752), (3.46,.579), (3.86,.579), (3.923,.543))], 40)
    knurl(m, (-25,-3.285,72), FRONT, .827,.477,36,BLACK)
    m.collar(BRASS, (-25,-3.561,72), AXIS, .669,.573,.092,40)
    m.collar(RUBBER, (-25,-3.721,72), AXIS, .593,.569,.073,40)
    m.tube(RUBBER, [(-25,-d,72,r) for d,r in (
        (3.891,.514), (4.031,.513), (4.067,.48), (4.241,.48), (4.309,.446))], 32)


def swivel(m):
    x, y, z = JOINT

    # L'occhio fisso si raccorda alla metà posteriore del cerchio. La
    # guancia mobile passa all'esterno del bordo e si chiude sulla rondella.
    m.tube(BLACK, [(x,-d,z,r) for d,r in (
        (9.472,.824), (9.495,.906), (9.536,.953), (9.589,.97),
        (9.879,.97), (9.924,.945), (9.96,.882))], 48)
    m.collar(BRASS, (x,-9.47,z), AXIS, .548,.375,.104,40)
    socket(m, (x,-9.439,z), AXIS, .409)
    m.rod(STEEL, (x,-9.9,z), (x,-10.97,z), .362, 32)
    m.collar(RUBBER, (x,-9.99,z), AXIS, .667,.355,.088,40)
    m.tube(BLACK, [(x,-d,z,r) for d,r in (
        (10.03,.638), (10.076,.69), (10.141,.713), (10.701,.713),
        (10.756,.699), (10.795,.648))], 48)
    m.collar(BRASS, (x,-10.815,z), AXIS, .616,.35,.091,40)
    knurl(m, (x,-10.993,z), FRONT, .689,.292,32,BLACK)
    m.collar(ENAMEL, (x,-11.143,z), AXIS, .551,.321,.042,40)
    socket(m, (x,-11.139,z), FRONT, .347, BRASS)

    # La parte rastremata entra nell'occhio. Sul lato del flessibile due
    # solchi di crimpatura circolari stringono la calza sotto il manicotto.
    m.tube(RUBBER, [(x,y,h,r) for h,r in (
        (78.053,.439), (78.101,.475), (78.193,.475), (78.28,.512))], 32)
    m.tube(STEEL, [(x,y,h,r) for h,r in (
        (78.236,.497), (78.281,.551), (78.349,.561), (78.385,.542),
        (78.429,.542), (78.472,.561), (78.547,.561), (78.59,.542),
        (78.632,.542), (78.67,.561), (78.834,.561), (78.888,.523))], 40)
    m.collar(BRASS, (x,y,78.819), (0,0,1), .578,.51,.092,40)
    m.tube(BLACK, [(x,y,h,r) for h,r in (
        (78.854,.521), (78.933,.543), (79.024,.543), (79.116,.481),
        (79.207,.393), (79.315,.358), (79.89,.358))], 40)


def pop_filter(m):
    frame(m)
    gooseneck(m)
    mount(m)
    swivel(m)
