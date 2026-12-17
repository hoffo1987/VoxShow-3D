"""Cuffia di ascolto del centralino 05. Quote locali in centimetri."""

from math import cos, sin, tau, pi, radians
from banco_film import (
    plate, disc, turn, ring, screw, cord, knurl, rounded,
    BLACK, DARK, MESH, NUT, OAK, SILVER, ENAMEL, TEAL, CHINA, LACQUER,
)


CENTER = -101.
SPREAD = 13.7
DEPTH = 22.44
EAR = 143.


def badge(m, x, d, z, scale):
    """Il marchio sulla capsula ricompare sulla targhetta del supporto."""
    for k, height in enumerate((2.3, 5.2, 8.6, 4.7, 7.2, 3.8, 2.2)):
        plate(m, CHINA, x+(k-3)*1.84*scale, d, z, 1.13*scale, height*scale,
              .34, .54*scale, n=2)


def cushion(m):
    # Mezzo toro a profilo asimmetrico. Le pieghe sulla costa rientrano
    # sul bordo della cucitura, la superficie di appoggio rimane morbida.
    profile = (
        (-3.86, 9.76, 0), (-3.86, 5.79, 0), (-5.58, 5.61, -.04),
        (-7.16, 5.94, -.12), (-8.01, 6.54, -.08), (-8.41, 7.54, 0),
        (-8.39, 8.63, 0), (-8.02, 9.28, .04), (-7.17, 9.89, .14),
        (-6.14, 10.11, .26), (-4.65, 10.23, .08),
    )
    sections = []
    for x, r, ripple in profile:
        loop = []
        for i in range(60):
            a = i*tau/60
            fold = (.47+.53*cos(19*a+.55*sin(6*a)))**2
            radius = r - ripple*fold
            loop.append((x, radius*cos(a), radius*1.17*sin(a)))
        sections.append(loop)
    m.loft(BLACK, sections, closed=True)
    # La costa in risalto racchiude i punti di filo chiaro.
    def bead(x, r, a):
        return x, r*cos(a), r*1.17*sin(a)
    for k in range(30):
        m.rod(OAK, bead(-8.27, 8.93, tau*k/30),
              bead(-8.27, 8.93, tau*(k+.62)/30), .123, 6)
    # Tessuto traforato sull'altoparlante, bordino in gomma.
    m.loft(MESH, [[bead(x, r, i*tau/32) for i in range(32)]
                  for x, r in ((-4.77, 5.67), (-4.47, 6.13), (-3.59, 6.22))])
    # Sotto la guarnizione si intravede la camera acustica forata.
    for i in range(-3, 4):
        for j in range(-3, 3):
            y, z = i*1.36+(j%2)*.52, (j+.5)*1.61
            if y*y+(z/1.17)**2 < 5.32**2:
                m.rod(BLACK, (-4.71, y, z), (-4.86, y, z), .33, 7)
    for k in range(-3, 4):
        h = (5.21**2-(k*1.46)**2)**.5
        m.rod(BLACK, (-4.83, -h, k*1.61), (-4.83, h, k*1.61), .19, 7)


def shell(m):
    # Sezioni dal cuscinetto alla calotta esterna. Lo smalto di fondo
    # resta visibile fra la fascia in noce e il filetto di alluminio.
    def oval(slot, profile):
        m.loft(slot, [[(x, r*cos(t), 1.17*r*sin(t))
                       for t in (tau*k/48 for k in range(48))] for x, r in profile])

    oval(DARK, [(-4.2, 9.77), (-3.85, 10.29), (-3.34, 10.45), (-2.44, 10.33)])
    oval(SILVER, [(-2.87, 10.39), (-2.59, 10.59), (-2.11, 10.59), (-1.89, 10.42)])
    oval(TEAL, [(-2.16, 10.28), (-1.61, 10.51), (-.18, 10.37), (1.14, 10.08)])
    oval(NUT, [(.97, 10.02), (1.21, 10.1), (2.47, 9.93), (3.53, 9.44), (4.11, 8.68)])
    oval(ENAMEL, [(4., 8.83), (4.68, 8.46), (5.24, 7.74), (5.36, 7.41)])

    # Il frontale della capsula si lavora in piano, poi si orienta lungo X.
    start = len(m.vertices)
    disc(m, MESH, 0, 5.26, 0, 7.64, .62, 36)
    ring(m, SILVER, 0, 5.82, 0, 7.76, 7.14, .83, 36)
    ring(m, BLACK, 0, 6.08, 0, 7.18, 6.73, .67, 36)
    for i in range(20):
        a = i*tau/20
        # Fessure radiali attorno al medaglione centrale.
        plate(m, DARK, 5.44*cos(a), 6.03, 5.44*sin(a), 2.73, .62,
              .62, .29, n=1, angle=18*i)
    turn(m, SILVER, 0, 0, [(5.66, 4.71), (6.28, 4.68), (6.65, 4.31)], 24)
    turn(m, ENAMEL, 0, 0, [(6.33, 4.07), (6.83, 4.), (6.95, 3.78)], 24)
    badge(m, 0, 7.01, 0, .56)
    for v in m.vertices[start:]:
        v.x, v.y = -v.y, v.x


def fork(m, s):
    # Forcella ricavata da piattina. Lo spessore resta costante fino
    # ai due occhielli, dove il metallo si allarga per accogliere il perno.
    profile = []
    for j in range(33):
        a = j*pi/32
        w = 1.04 + .71*abs(cos(a))**12
        bevel = ((-w, -.39), (.24-w, -.61), (w-.24, -.61), (w, -.39),
                 (w, .39), (w-.24, .61), (.24-w, .61), (-w, .39))
        profile.append([(x, (11.52+r)*cos(a), (14.33+r)*sin(a))
                        for x, r in bevel])
    m.loft(SILVER, profile)
    # Filetto centrale brunito sul dorso della forcella.
    for side in (-1, 1):
        m.tube(DARK, [(0., side*12.11*cos(a), 14.92*sin(a), .26)
                      for a in (.21+i*.089 for i in range(13))], 7)
    for side in (-1, 1):
        m.tube(DARK, [(0, side*d, 0, r) for d, r in (
            (9.6, 2.11), (10.91, 2.11), (11.15, 2.54), (12.27, 2.54), (12.62, 2.26))], 18)
        m.rod(SILVER, (0, side*12.49, 0), (0, side*13.02, 0), 1.86, 18)
        m.rod(BLACK, (0, side*12.91, 0), (0, side*13.33, 0), 1.39, 8)
        m.rod(LACQUER if s>0 else TEAL,
              (0, side*13.21, 0), (0, side*13.49, 0), .87, 12)


def earcup(m, s):
    """La capsula destra mostra il dorso, quella sinistra il cuscinetto."""
    start = len(m.vertices)
    cushion(m)
    shell(m)
    fork(m, s)
    # I due assi hanno la stessa inclinazione a riposo sul gancio.
    a = radians(-43 if s>0 else 137)
    for v in m.vertices[start:]:
        v.x, v.y, v.z = (CENTER + s*SPREAD + v.x*cos(a)-v.y*sin(a),
                         -DEPTH + v.x*sin(a)+v.y*cos(a), EAR + v.z)


def slide(m, s):
    """Giunto telescopico fra archetto e forcella, con cursore dentato."""
    x = CENTER+s*SPREAD
    # Lo stelo inferiore passa attraverso la ferrula fino al perno della forcella.
    m.rod(DARK, (x, -DEPTH, 156.47), (x, -DEPTH, 166.71), 1.73, 16)
    m.rod(SILVER, (x, -DEPTH, 157.46), (x, -DEPTH, 159.18), 1.98, 16)
    m.box(DARK, (x, -DEPTH, 163.42), (5.61, 11.41, 9.42), 1.34, .57, 3)
    plate(m, ENAMEL, x, DEPTH+5.51, 163.42, 5.47, 8.53, 1.47, 1.11, .38, 3)
    # Tacche e punto di riferimento per i due canali.
    for j in range(3):
        plate(m, SILVER, x, DEPTH+6.32, 160.73+j*.81, 2.77, .31, .29, .14, n=1)
    disc(m, BLACK, x, DEPTH+6.18, 165, 1.76, .64, 16)
    disc(m, SILVER, x, DEPTH+6.74, 165, 1.42, .62, 16)
    disc(m, LACQUER if s>0 else TEAL, x, DEPTH+7.26, 165, .94, .31, 12)
    # Sulle due guance corre la sede del selettore di lunghezza.
    for side in (-1, 1):
        u = x+side*2.83
        m.box(ENAMEL, (u, -DEPTH, 163.42), (.47, 7.61, 7.25), .19, .09)
        m.rod(DARK, (u, -DEPTH, 162), (u+side*.88, -DEPTH, 162), 1.32, 12)
        m.rod(SILVER, (u+side*.82, -DEPTH, 162), (u+side*1.23, -DEPTH, 162), .93, 12)
        for k in range(3):
            m.box(BLACK, (u+side*.24, -DEPTH, 164.21+k*.84), (.37, 5.24, .44))
    # Le guide continuano dentro il blocchetto di fermo della lamina.
    for d in (-3.81, 3.81):
        m.rod(SILVER, (x+.62*s, d-DEPTH, 167.52),
              (x+2.01*s, d-DEPTH, 174.62), .77, 12)
        m.rod(DARK, (x+.61*s, d-DEPTH, 167.41), (x+.9*s, d-DEPTH, 168.93), 1.17, 12)
        m.rod(SILVER, (x+.9*s, d-DEPTH, 168.91), (x+s, d-DEPTH, 169.39), 1.23, 12)
    m.box(TEAL, (x+2.1*s, -DEPTH, 175.52), (4.11, 12.02, 4.93), 1.25, .48, 3)
    screw(m, x+2.1*s, DEPTH+6., 175.51, 1.03, s*27)
    for k in range(2):
        m.box(DARK, (x+4.12*s, -DEPTH, 176.02+k*.81), (.44, 8.41, .43))
    m.rod(DARK, (x+3.8*s, -DEPTH, 174), (x+4.98*s, -DEPTH, 174), 1.06, 12)
    # Il tratto libero del conduttore consente di estendere il cursore.
    cord(m, BLACK, .43, [(x, -DEPTH, 162), (x+5*s, -DEPTH, 162),
                         (x+7*s, -DEPTH, 165), (x+7*s, -DEPTH, 171),
                         (x+3*s, -DEPTH, 174.4)], 7, 5)


def crown(m):
    """Arco portante in lamina, sospensione e guanciale cucito."""
    def seat(t, r, y):
        return CENTER+(15.1+r)*cos(t), y-DEPTH, 169+(22+r)*sin(t)

    def bow(slot, section):
        path = []
        for j in range(41):
            t = pi*(.061+.878*j/40)
            path.append([(CENTER+(16.23+r)*cos(t), y-DEPTH, 171+(25+r)*sin(t))
                         for r, y in section])
        m.loft(slot, path)

    # La costa ripiegata è visibile dal corridoio. Il rivestimento centrale
    # in noce si ferma prima dei bordi satinati.
    bow(SILVER, [(-.72, -4.72), (-.46, -5.33), (.42, -5.33),
                 (.84, -4.77), (.84, 4.77), (.42, 5.33), (-.46, 5.33), (-.72, 4.72)])
    bow(NUT, [(.61, -4.51), (1.07, -4.51), (1.35, -3.72),
              (1.35, 3.72), (1.07, 4.51), (.61, 4.51)])
    bow(BLACK, [(-1.13, -4.21), (-.56, -4.21), (-.56, 4.21), (-1.13, 4.21)])
    # Il cuscinetto interno ha una lieve compressione all'appoggio e
    # due cuciture trasversali che scaricano la tensione in flessione.
    sections = []
    for i in range(45):
        t = pi*(.061+.878*i/44)
        h = 2.43-.87*abs(cos(t))**4
        if i in (0, 44, 13, 31):
            h *= .74
        sections.append([seat(t, h*cos(a), (4.3+h*.96)*sin(a))
                         for a in (k*tau/16 for k in range(16))])
    m.loft(MESH, sections)
    # Impunture sul fianco anteriore del cuscinetto.
    for i in range(29):
        t = pi*(.1+.8*i/29)
        if i in (7, 8, 20, 21):
            continue
        y = -6.62+.83*abs(cos(t))**4
        m.rod(OAK, seat(t, 0, y), seat(t+.052, 0, y), .124, 6)
    for k in (13, 31):
        t = pi*(.061+.878*k/44)
        path = [[seat(t+dt, 1.92*cos(a), 6.29*sin(a))
                 for a in (j*tau/14 for j in range(14))] for dt in (-.014, .014)]
        m.loft(BLACK, path)


def backboard(m):
    """Supporto in noce sagomato, feritoie fresate e gancio tornito."""
    # Profilo del legno a scalini, retro sul piano della parete.
    rounded(m, DARK, CENTER, 157, [(0, 46, 90, 2.9), (3.4, 46, 90, 2.9)])
    rounded(m, NUT, CENTER, 157, [(2.41, 46.5, 90.5, 3), (3.67, 48, 92, 3.75),
            (6.28, 48, 92, 3.75), (6.89, 47.31, 91.31, 3.4),
            (7.21, 46.21, 90.21, 3.1), (7.91, 45.9, 89.9, 3.1),
            (8.22, 45.21, 89.21, 2.84)], 5)
    for s in (-1, 1):
        for k in range(3):
            plate(m, OAK, CENTER+s*(21.64-k*1.52), 8.17, 162,
                  .84, 63.71-2.67*k, .57, .41, .18, 2)
        for z in (116, 198):
            disc(m, DARK, CENTER+20*s, 8.06, z, 1.13, .52, 16)
            screw(m, CENTER+20*s, 8.6, z, .77, 37*s)
    for k in range(-4, 5):
        h = 31.24-abs(k)*3.29
        plate(m, DARK, CENTER+k*2.17, 8.13, 153, 1.49, h, .55, .74)
        plate(m, BLACK, CENTER+k*2.17, 8.41, 153, 1.11, h-.93, .26, .55)
    rounded(m, BLACK, CENTER, 120, [(8., 28, 11.42, 2.71), (8.84, 28, 11.42, 2.71),
            (9.13, 27.61, 11.03, 2.46)], 4)
    plate(m, ENAMEL, CENTER, 9.07, 120, 26.11, 9.71, .86, 2.07, .27, 4)
    badge(m, CENTER, 9.61, 120, .82)
    for s in (-1, 1):
        plate(m, TEAL, CENTER+s*8.81, 9.56, 120, 4.77, .69, .37, .31)

    # L'archetto poggia sul manicotto e si può sfilare oltre il bottone.
    turn(m, DARK, CENTER, 186, [(8.1, 5.52), (10.02, 5.52), (10.43, 4.91),
                                (12.31, 3.41), (13., 3.04)], 28)
    disc(m, SILVER, CENTER, 12.73, 186, 2.16, 19.1, 20)
    disc(m, BLACK, CENTER, 14., 186, 2.61, 16, 24)
    turn(m, SILVER, CENTER, 186, [(29.74, 3.93), (30.4, 4.31), (31.7, 4.31),
                                  (32.22, 3.78)], 28)
    turn(m, ENAMEL, CENTER, 186, [(32., 3.17), (32.56, 3.12), (32.84, 2.46)], 24)
    disc(m, LACQUER, CENTER, 32.71, 186, 1.21, .53, 18)


def downlead(m):
    """Cavo stereo con pressacavo elastico e innesto a baionetta."""
    x = CENTER-SPREAD
    # Ghiera zigrinata sul fondo della capsula sinistra.
    m.rod(DARK, (x, -DEPTH, 127.41), (x, -DEPTH, 132.91), 1.94, 18)
    m.rod(SILVER, (x, -DEPTH, 129.83), (x, -DEPTH, 131.81), 2.26, 20)
    m.rod(LACQUER, (x, -DEPTH, 129.21), (x, -DEPTH, 129.93), 2.13, 20)
    # La fresatura non entra nei due smussi del dado.
    sections = []
    for z, inset in ((126.43, .29), (126.73, 0), (128.74, 0), (129.11, .26)):
        loop = []
        for i in range(40):
            a = tau*i/40
            r = 2.03-inset-.19*(i%2)
            loop.append((x+r*cos(a), -DEPTH+r*sin(a), z))
        sections.append(loop)
    m.loft(SILVER, sections, False)
    # Spinotto piegato sul centralino, chiuso da una ghiera di sicurezza.
    turn(m, DARK, -56, 103, [(10.57, 2.76), (12.52, 2.76),
                              (13.11, 2.41), (16.6, 2.18), (18.1, 2.14)], 24)
    knurl(m, SILVER, -56, 103, 13.11, 2.56, 2.73, 16)
    disc(m, ENAMEL, -56, 17.93, 103, 2.06, 1.02, 16)
    screw(m, -56, 18.94, 103, .96, -32)
    m.rod(SILVER, (-56, -17, 100.12), (-56, -17, 103), 1.76, 16)
    for u, d, z in ((x, DEPTH, 120.5), (-56, 17, 93.54)):
        m.tube(BLACK, [(u, -d, z+h, r) for h, r in (
            (0, .88), (1.21, 1.), (5.4, 1.54), (6.2, 1.61), (6.61, 1.44))], 14)
        for k in range(5):
            h = z+1.12*k+.41
            m.rod(DARK, (u, -d, h), (u, -d, h+.67), 1.21+.14*k, 14)
    # Entrambi i manicotti guidano il cavo lungo due tangenti verticali.
    cord(m, BLACK, .79, [(x, -DEPTH, 121.26), (x, -DEPTH, 112.9),
                         (-113.93, -23.64, 97.4), (-109, -24.44, 80.67),
                         (-101.31, -23.04, 71.82), (-90.36, -21.46, 68.15),
                         (-79.13, -19.13, 69.33), (-67.21, -17.48, 74.11),
                         (-59.24, -16.87, 81.51), (-56, -17, 89.31),
                         (-56, -17, 94.12)], 10, 6)


def headset(m):
    backboard(m)
    crown(m)
    for s in (-1, 1):
        earcup(m, s)
        slide(m, s)
    downlead(m)
