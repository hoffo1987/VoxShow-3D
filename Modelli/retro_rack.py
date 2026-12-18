"""Retro del rack. Quote in centimetri, pannelli rivolti verso +Y.

Prese D e barra fermacavi Pinanson, multicoppia Mogami, uscite Neutrik
NC3MD-LX e gruppo presa, fusibili e interruttore Schurter DD11.
"""

from math import cos, sin, tau

from regia import (STEEL, DARK, RUBBER, GOLD, PAPER, TEAL, COPPER, RED,
                   CORD_BLACK, CORD_TEAL, CORD_OCHRE, FRONT)


def plate(m, slot, x, y, z, w, h, d, radius, bevel=0, steps=2):
    m.box(slot, (x, y, z), (w, h, d), radius, bevel, steps, FRONT)


def ring(m, slot, x, y, z, outer, inner, length, n=16):
    m.collar(slot, (x, y, z), (0, 1, 0), outer, inner, length, n)


def screw(m, x, y, z, size=.24):
    # Testa bombata e cava esagonale.
    m.tube(STEEL, [(x, y+d*size, z, size*r) for d, r in (
        (-.16, 1), (.12, 1), (.39, .87), (.46, .71))], 12)
    m.rod(RUBBER, (x,y+.42*size,z), (x,y+.47*size,z), .44*size, 6)


def vents(m, x, z, width, n):
    for i in range(n):
        h = z + (i-(n-1)*.5)*.8
        plate(m, RUBBER, x, 18.956, h, width, .44, .047, .209, steps=3)
        # Labbro di lamiera sollevato sul bordo della feritoia.
        m.box(DARK, (x, 19.04, h+.12), (width-.28, .36, .12), .14, rotation=(-24, 0, 0))


def backplates(m):
    # Le flange appoggiano su due guide verticali arretrate nel vano.
    for sign in (-1, 1):
        plate(m, DARK, 25.69*sign, 18.48, 63, 2.15, 105.94, 1.35, .43, .14)
        plate(m, GOLD, 26.101*sign, 19.157, 63, .104, 104.5, .069, .05)
        for z in range(13, 116, 10):
            screw(m, 25.399*sign, 19.154, z, .31)
    for i,(lo,hi) in enumerate(((10,28),(28,42),(42,56),(56,74),(74,86),(86,98),(98,116))):
        color = TEAL if i in (0,6) else DARK
        plate(m, color, 0, 18.39, (lo+hi)/2, 49.68, hi-lo-.13, 1.1, .32, .114, 3)
        for sign in (-1, 1):
            for z in (lo+1.06,hi-1.06):
                screw(m, 23.61*sign, 18.948, z, .34)
    for sign in (-1,1):
        vents(m, 12.22*sign, 112.95, 19.95, 3)
        for z in (80,92):
            vents(m, 18.21*sign, z+2.6, 8.19, 3)
        for z in (35,49,65):
            vents(m, 17.25 if sign>0 else -11.2, z-3.89, 10.37 if sign>0 else 8.6, 3)


def dsub(m, x, z, occupied, band=TEAL):
    # Imbocco trapezoidale con due file sfalsate di 13 e 12 contatti.
    plate(m, STEEL, x, 19.033, z, 5.39, 1.36, .215, .255, .063, 3)
    for sign in (-1,1):
        u = x+2.352*sign
        ring(m, STEEL, u, 19.31, z, .293, .122, .403, 6)
        if occupied:
            m.rod(DARK,(u,19.29,z),(u,21.32,z),.181,10)
            m.tube(STEEL,[(u,y,z,r) for y,r in ((21.11,.206),(21.22,.25),(21.98,.25),
                                              (22.049,.217),(22.071,.188))],12)
            plate(m, RUBBER, u, 22.075, z, .297, .069, .025, .029)
        else:
            m.rod(RUBBER,(u,19.1,z),(u,19.294,z),.123,8)
    if not occupied:
        def profile(y, a, b):
            return [(x+dx,y,z+dz) for dx,dz in (
                (-a+.07,b), (a-.07,b), (a,b-.05), (a+.044,b-.13), (a-.11,-b+.08),
                (a-.19,-b), (-a+.19,-b), (-a+.11,-b+.08), (-a-.044,b-.13), (-a,b-.05))]
        m.loft(STEEL, [profile(19.12,1.96,.513),profile(19.47,1.96,.513),
                       profile(19.493,1.935,.488),profile(19.493,1.886,.437),
                       profile(19.13,1.886,.437)], False, closed=True)
        m.loft(RUBBER, [profile(19.11,1.91,.466),profile(19.411,1.91,.466)], False)
        for j in (0,1):
            for i in range(13-j):
                ring(m,GOLD,x+.277*(i-6+.5*j),19.423,z+.142-.284*j,.086,.051,.041,8)
        return
    # Spina schermata con giunto del guscio e due viti imperdibili.
    plate(m, DARK, x,19.78,z,5.451,1.714,.972,.294,.078)
    plate(m, STEEL,x,20.449,z,5.408,1.67,.439,.226,.08)
    plate(m, DARK, x,20.907,z,4.118,1.566,.59,.276,.081)
    plate(m, band, x,21.199,z,3.99,1.465,.162,.188,.052)
    plate(m, DARK, x,21.5,z,3.74,1.418,.671,.216,.062)
    for sign in (-1,1):
        screw(m, x+1.393*sign,21.837,z,.179)
    boot(m, x, z, 21.77, .474, band)


def boot(m, x, z, y, radius, band):
    m.tube(RUBBER,[(x,y+d,z,r*radius) for d,r in
                   ((0,1.42),(.36,1.42),(.48,1.261),(.69,1.24),
                    (1.13,1.167),(1.349,1.06),(1.391,.976))],16)
    ring(m, band, x, y+.211, z, 1.474*radius, radius, .125)
    for i in range(3):
        ring(m, RUBBER, x, y+.604+.223*i, z, (1.362-i*.053)*radius, radius, .117)


def xlr(m, x, z, plugged=False, band=TEAL):
    # Flangia da pannello con le due viti agli angoli opposti.
    plate(m,STEEL,x,19.03,z,2.617,3.086,.223,.275,.051)
    for sign in (-1,1):
        screw(m,x+sign*.958,19.151,z+sign*1.194,.197)
    ring(m, STEEL,x,19.388,z,1.145,.953,.591,24)
    m.rod(RUBBER,(x,19.038,z),(x,19.186,z),.988,20)
    if not plugged:
        for u,h in ((-.35,.197),(.35,.197),(0,-.335)):
            m.tube(GOLD,[(x+u,y,z+h,r) for y,r in (
                (19.16,.128),(19.233,.128),(19.273,.091),(19.597,.091),
                (19.648,.066),(19.66,.034))],10)
        plate(m, RUBBER,x,19.548,z+.94,.614,.123,.16,.034)
    else:
        # Uscita a 90 gradi per non premere il cavo contro la parete.
        m.tube(STEEL,[(x,y,z,r) for y,r in ((19.357,.939),(19.88,.939),
                (20.012,1.013),(20.631,1.013),(20.668,.982),(20.712,.955))],20)
        ring(m,band,x,20.443,z,1.026,.99,.201,20)
        plate(m,DARK,x,21.306,z,2.15,2.084,1.738,.841,.14,4)
        plate(m,RUBBER,x,22.151,z,2.128,2.067,.212,.927,.045,4)
        plate(m,DARK,x,22.261,z,1.954,1.905,.186,.78,.063,4)
        for side in (-1,1):
            screw(m,x,22.351,z+side*.588,.147)
        direction = -1 if x>0 else 1
        m.tube(RUBBER, [(x+direction*d,21.35,z,r) for d,r in
                         ((.798,.542),(1.216,.542),(1.415,.46),(2.28,.302),(2.34,.265))],14)
        for i in range(4):
            m.collar(band if i==0 else RUBBER,(x+direction*(1.297+.249*i),21.35,z),
                     (1,0,0),.539-i*.041,.331,.156,14)


def bend(path, a, b, c, n=16):
    start = path[-1]
    for j in range(1,n+1):
        t = j/n
        s = 1-t
        path.append(tuple(p*s**3 + 3*q*s*s*t + 3*r*s*t*t + w*t**3
                          for p,q,r,w in zip(start,a,b,c)))


def run(m, material, points, radius):
    m.tube(material, [(*p,radius) for p in points],12)


def ribbon(m, x, y, z, half_width, half_depth, slot):
    # Fascetta passante oblonga intorno al fascio disteso sulla traversa.
    def arc(radius, height):
        return [(x+sign*half_width+radius*cos(a), y+radius*sin(a), z+height)
                for sign,offset in ((1,-.25),(-1,.25))
                for a in ((offset+j/16)*tau for j in range(9))]
    m.loft(slot,[arc(half_depth,-.506),arc(half_depth,.506),
                 arc(half_depth-.123,.506),arc(half_depth-.123,-.506)],closed=True)
    plate(m, DARK, x, y+half_depth, z, 1.108, 1.27, .293, .139,.048)
    for i in (-1,0,1):
        plate(m, STEEL, x+i*.251, y+half_depth+.147, z,.091,.841,.067,.039)


def brace(m, z, half_width):
    # La barra chiude il vano solo dopo il cablaggio degli apparecchi.
    for sign in (-1,1):
        m.box(DARK,(sign*23.63,22.772,z),(1.381,7.99,1.37),.31,.088)
        screw(m,sign*23.63,26.764,z,.304)
    m.rod(STEEL,(-23.6,26.479,z),(23.6,26.479,z),.359,16)
    for sign in (-1,1):
        m.rod(DARK,(sign*22.48,26.479,z),(sign*23.211,26.479,z),.513,14)
    ribbon(m,0,26.996,z,half_width,.99,RUBBER)


def harness(m):
    # Multicoppia corto su ciascuno dei due preamplificatori.
    for sign in (-1,1):
        tint = TEAL if sign>0 else COPPER
        z = 80 if sign>0 else 92
        x, dest = sign*3.6, sign*6.7
        dsub(m,x,108,True,tint)
        dsub(m,dest,z,True,tint)
        dsub(m,-dest,z,False)
        path = [(x,23.058,108)]
        bend(path,(x,26.7,108),(x,25.322,104.8),(x,25.322,102.91))
        bend(path,(x,25.322,100.63),(dest,25.32,z+6.49),(dest,25.32,z+4.57))
        bend(path,(dest,25.32,z+2.264),(dest,26.341,z),(dest,23.058,z))
        run(m,CORD_BLACK,path,.446)
        # Dal pannello di smistamento ai due banchi compressori e all'equalizzatore.
        x = sign*10.8
        trunk = sign*1.363
        dsub(m,x,108,True,tint)
        dsub(m,18*sign,108,False)
        path = [(x,23.058,108)]
        bend(path,(x,28.17,108),(x,27.522,105.932),(x*.813,27.522,103.94))
        bend(path,(x*.603,27.522,101.717),(trunk,27.522,100.49),(trunk,27.522,96.52))
        path.append((trunk,27.522,80.14))
        run(m,CORD_BLACK,path,.478)
        m.tube(RUBBER, [(trunk,27.522,h,r) for h,r in (
            (80.594,.482),(80.1,.69),(79.85,.716),(77.31,.716),
            (77.007,.843),(76.66,.854),(76.503,.817))],16)
        for h in (77.569,79.491):
            m.collar(tint,(trunk,27.522,h),(0,0,1),.746,.666,.251,16)
        for i,(h,material,color) in enumerate(((65,CORD_TEAL,TEAL),
                                              (49,CORD_OCHRE,GOLD),(35,CORD_BLACK,STEEL))):
            dest = sign*10.8
            xlr(m,dest,h,True,color)
            for x0 in (15.1,19.4):
                xlr(m,sign*x0,h)
            u = trunk + sign*(1-i)*.553
            path = [(u,27.522,76.805),(u,27.522,h+8.29)]
            bend(path,(u,27.522,h+4.216),(sign*2.35,25.886,h+3.263),
                 (sign*4.225,23.403,h+1.319))
            bend(path,(sign*5.622,21.562,h-.097),(sign*6.953,21.35,h),
                 (sign*8.554,21.35,h))
            run(m,material,path,.254)
            m.rod(PAPER,(u,27.522,74.413),(u,27.522,75.514),.274,12)
            m.rod(color,(u,27.522,74.546),(u,27.522,74.916),.28,12)
    for z, half_width in ((96,1.398),(86,1.398),(73.75,1.77),(55.924,1.248),(41.97,.691)):
        brace(m,z,half_width)


def mains(m):
    # Blocco IEC con ingresso a smusso, portafusibili e interruttore basculante.
    x = -6.904
    plate(m,RUBBER,x,19.243,19,4.683,8.767,.771,.465,.196,4)
    plate(m,DARK,x,19.597,19,4.496,8.517,.288,.377,.084,4)
    for h in (15.243,22.757):
        screw(m,x,19.748,h,.243)
    def recess(y,w,h):
        return [(x+dx,y,20.602+dz) for dx,dz in ((-w,h-.474),(-w+.47,h),
                (w-.47,h),(w,h-.474),(w,-h),(-w,-h))]
    m.loft(RUBBER,[recess(19.62,1.759,1.366),recess(20.653,1.759,1.366),
                   recess(20.707,1.698,1.316),recess(20.707,1.42,1.097),
                   recess(20.625,1.369,1.057),recess(19.666,1.369,1.057)],False,closed=True)
    m.loft(RUBBER,[recess(19.676,1.379,1.073),recess(19.785,1.379,1.073)],False)
    for dx,h,length in ((-.69,-.271,.652),(0,.394,.791),(.69,-.271,.652)):
        plate(m,STEEL,x+dx,19.75+length*.5,20.602+h,.264,.098,length,.04,.027)
    plate(m,RUBBER,x,19.841,18.586,3.546,1.099,.398,.157,.081)
    plate(m,DARK,x,20.073,18.586,3.29,.886,.171,.096,.041)
    plate(m,RUBBER,x,20.161,18.576,1.727,.203,.073,.085)
    plate(m,RUBBER,x,19.891,16.843,2.898,2.051,.522,.276,.089)
    m.box(RED,(x,20.175,16.843),(2.516,1.708,.581),.192,.128,3,(90,10,0))
    plate(m,PAPER,x+.647,20.48,16.743,.119,.659,.064,.053)
    ring(m,PAPER,x-.618,20.477,16.967,.329,.218,.048)
    # Morsetto di massa con rondella, perno filettato e dado zigrinato.
    x = -1.61
    ring(m,STEEL,x,19.083,19.8,1.171,.592,.259,24)
    m.rod(GOLD,(x,18.925,19.8),(x,21.854,19.8),.328,20)
    ring(m,GOLD,x,19.65,19.8,.776,.245,.945,6)
    for i in range(8):
        ring(m,GOLD,x,20.02+i*.216,19.8,.379,.32,.092,18)
    ring(m,DARK,x,21.072,19.8,.849,.279,.843,24)
    for i in range(24):
        a = i*tau/24
        u,h = x+.829*cos(a),19.8+.829*sin(a)
        m.rod(DARK,(u,20.691,h),(u,21.451,h),.073,6)
    # Simbolo del morsetto di terra sotto il dado.
    for i in range(3):
        plate(m,PAPER,x,18.96,17.41-i*.239,1.42-i*.432,.094,.069,.04)
    plate(m,PAPER,x,18.96,17.749,.095,.641,.069,.04)


def feeder(m,x,z,tint):
    # Presa circolare del distributore, con dado, boccola e guaina di flessione.
    ring(m,STEEL,x,19.082,z,1.133,.618,.416,6)
    ring(m,GOLD,x,19.433,z,.902,.679,.53,20)
    m.tube(DARK,[(x,y,z,r) for y,r in ((19.461,.636),(19.743,.746),
           (19.973,.749),(20.12,.689),(21.104,.623),(21.22,.516))],18)
    for i in range(12):
        a = i*tau/12
        u,h = x+.691*cos(a),z+.691*sin(a)
        m.rod(DARK,(u,19.946,h),(u,20.467,h),.076,6)
    ring(m,tint,x,20.752,z,.676,.611,.216)
    boot(m,x,z,21.136,.349,tint)


def supply(m):
    # Piastrina per il numero di serie. La stampa va aggiunta sul fronte a Y=19,17.
    plate(m, DARK,12.6,19.024,19,15.46,7.634,.258,.402,.074,4)
    plate(m, STEEL,12.6,19.1,19,15,7.3,.12,.298,.051,4)
    for u in (-7.012,7.012):
        for h in (-3.095,3.095):
            screw(m,12.6+u,19.16,19+h,.208)
    vents(m,12.6,24.241,13.54,2)
    vents(m,12.6,13.792,13.54,2)
    mains(m)
    # Alimentazione ausiliaria tenuta lungo il fianco opposto ai segnali.
    plate(m,RUBBER,-16.934,19.023,19,11.974,10.392,.223,.384,.089)
    plate(m,DARK,-16.934,19.098,19,11.693,10.124,.172,.309,.077)
    for dx in (-5.346,5.346):
        for dh in (-4.571,4.571):
            screw(m,-16.934+dx,19.188,19+dh,.221)
    for i,(z,color) in enumerate(((31.11,GOLD),(45.11,GOLD),(60.686,STEEL),(76.313,TEAL),(88.313,TEAL))):
        x = -17.51 - .812*i
        plug_x = -13.096-i*1.823
        h = 22.534 - 1.79*i
        feeder(m,plug_x,h,color)
        feeder(m,-17.51,z,color)
        path = [(plug_x,22.392,h)]
        bend(path, (plug_x,24.034,h), (plug_x,25.087,h),
             (plug_x*.74+x*.26,25.322,h+.532))
        bend(path, (plug_x*.39+x*.61,25.682,h+1.241),
             (x,25.549,h+1.67), (x,25.549,h+4.132))
        path.append((x,25.549,z-3.822))
        bend(path,(x,25.549,z-1.654),(-17.51,25.52,z),
             (-17.51,22.417,z))
        run(m,CORD_BLACK,path,.327)
        m.rod(color,(x,25.549,z-4.359),(x,25.549,z-3.987),.352,12)
    for z, count in ((37.81,4),(51.525,3),(66.778,2),(81.818,1)):
        width = .406*(count-1)
        x = -20.758 + width
        plate(m,DARK,x,22.107,z,2.47+2*width,1.499,6.553,.226,.083)
        for sign in (-1,1):
            screw(m,x+sign*(width+.891),25.386,z,.196)
        ribbon(m,x,25.55,z,width+.076,.421,TEAL)


def rear(m):
    backplates(m)
    harness(m)
    supply(m)
