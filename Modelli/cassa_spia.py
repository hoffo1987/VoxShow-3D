"""Insegna della regia. Profili pressofusi, lente, spie laterali, cerniere e fissaggi."""

from math import cos, sin, tau

from regia import DARK, GOLD, RUBBER, STEEL, TEAL, RED, FRONT


def rectangle(x,z,w,h,r,d,n=12):
    return [(x+sx*(w-r)+r*cos(a),-d,z+sz*(h-r)+r*sin(a))
            for j,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for a in ((j+i/n)*tau/4 for i in range(n+1))]


def rail(m,slot,profile,x=0,z=8):
    m.loft(slot,[rectangle(x,z,w,h,r,d) for d,w,h,r in profile],closed=True)


def base(m):
    # La battuta piana a +2,61 cm accoglie il supporto fissato alla parete.
    m.loft(TEAL,[rectangle(0,8,w,h,r,d,16) for d,w,h,r in (
        (-2.61,23.75,7.23,2.02),(-2.586,23.936,7.407,2.189),
        (-2.482,24.133,7.594,2.341),(-2.307,24.278,7.76,2.494),
        (-2.002,24.389,7.864,2.591),(-1.743,24.421,7.896,2.643),
        (1.328,24.421,7.896,2.643),(1.605,24.31,7.794,2.549),
        (1.688,24.115,7.624,2.395))])
    rail(m,DARK,((-1.935,24.364,7.834,2.6),(-1.926,24.483,7.946,2.678),
                 (-1.697,24.483,7.946,2.678),(-1.665,24.346,7.824,2.582)))
    rail(m,GOLD,((-1.895,24.473,7.93,2.674),(-1.851,24.539,7.997,2.739),
                 (-1.759,24.539,7.997,2.739),(-1.712,24.457,7.911,2.659)))
    m.box(RUBBER,(0,-1.69,8),(48.621,15.542,.302),2.547,.067,12,FRONT)
    # Tre nervature della fusione attraversano i fianchi e girano sul dorso.
    for y in (-.95,-.573,-.196):
        rail(m,TEAL,((y-.171,24.371,7.839,2.605),(y-.11,24.476,7.94,2.694),
                     (y-.059,24.50,7.969,2.722),(y+.059,24.5,7.969,2.722),
                     (y+.11,24.476,7.94,2.694),(y+.171,24.371,7.839,2.605)))


def frame(m):
    # Cornice con vera apertura sotto il diffusore. La serie di quote
    # descrive tutta la sezione dall'esterno fino alla sede della guarnizione.
    rail(m,TEAL,((1.765,24.228,7.703,2.512),(1.821,24.458,7.908,2.708),
                 (1.928,24.541,8,2.781),(2.14,24.541,8,2.781),
                 (2.341,24.514,7.974,2.749),(2.598,24.432,7.885,2.659),
                 (2.799,24.294,7.746,2.525),(2.938,24.116,7.568,2.378),
                 (3.027,23.902,7.359,2.209),(3.069,23.671,7.125,2.018),
                 (3.075,23.474,6.937,1.878),(3.075,20.217,6.534,1.912),
                 (3.026,19.92,6.227,1.703),(1.765,19.92,6.227,1.703)))
    # Filetto d'arresto sul risvolto della scocca.
    rail(m,STEEL,((2.179,24.493,7.952,2.733),(2.185,24.552,7.998,2.781),
                  (2.263,24.546,7.996,2.781),(2.298,24.464,7.927,2.706)))
    rail(m,GOLD,((2.976,23.796,7.241,2.129),(3.088,23.776,7.228,2.125),
                 (3.119,23.739,7.19,2.087),(3.119,23.668,7.119,2.016),
                 (3.028,23.614,7.061,1.973)))
    rail(m,DARK,((2.969,20.203,6.507,1.898),(3.161,20.203,6.507,1.898),
                 (3.285,20.134,6.438,1.834),(3.364,19.976,6.286,1.698),
                 (3.364,19.596,5.906,1.361),(2.956,19.596,5.906,1.361)))
    rail(m,GOLD,((3.157,20.124,6.437,1.823),(3.338,20.107,6.412,1.799),
                 (3.471,20.041,6.346,1.733),(3.517,19.962,6.267,1.654),
                 (3.518,19.821,6.126,1.513),(3.484,19.744,6.049,1.436),
                 (3.182,19.729,6.034,1.421)))
    rail(m,RUBBER,((3.288,19.811,6.103,1.482),(3.554,19.769,6.042,1.437),
                   (3.604,19.717,5.995,1.394),(3.598,19.518,5.806,1.212),
                   (3.223,19.517,5.806,1.212)))


def lens(m):
    # Le strie concentriche del bordo sono modellate nel vetro stesso.
    # Centro piano per appoggiare le lettere, due raccordi sui gradini.
    profile = [(2.141,19.579,5.851,1.272),(3.547,19.579,5.851,1.272),
               (3.611,19.558,5.83,1.251),(3.668,19.513,5.785,1.206),
               (3.714,19.447,5.719,1.14),(3.737,19.369,5.641,1.062)]
    for j in range(3):
        for u,d in ((.034,3.737),(.057,3.701),(.093,3.696),(.121,3.738),(.147,3.749)):
            inset = .171*j+u
            profile.append((d,19.369-inset,5.641-inset,1.062-inset))
    profile.append((3.75,18.783,5.055,.518))
    m.loft(RED,[rectangle(0,8,w,h,r,d,18) for d,w,h,r in profile])


def pilot(m,x):
    def ring(slot,profile):
        m.loft(slot,[[(x+r*cos(a),-d,8+r*sin(a)) for a in (i*tau/56 for i in range(56))]
                     for r,d in profile],closed=True)
    ring(RUBBER,((1.414,3.036),(1.414,3.21),(1.36,3.26),(.877,3.26),(.877,3.036)))
    ring(GOLD,((1.319,3.196),(1.356,3.271),(1.356,3.429),(1.318,3.517),
               (1.205,3.554),(1.084,3.554),(1.014,3.434),(.976,3.195)))
    ring(STEEL,((1.295,3.428),(1.293,3.556),(1.233,3.593),(1.155,3.599),(1.089,3.441)))
    ring(DARK,((1.151,3.307),(1.127,3.57),(1.056,3.691),(.981,3.743),
               (.916,3.744),(.864,3.686),(.864,3.307)))
    # Lente a gradini. Gli anelli del vetro cambiano il riflesso radente.
    profile = [(3.042,.905),(3.634,.905),(3.747,.866),(3.809,.824)]
    for j in range(4):
        r = .818-.149*j
        d = 3.824+.052*j
        profile.extend(((d,r-.017),(d+.031,r-.076),(d+.043,r-.127),(d-.003,r-.145)))
    profile.extend(((4.076,.206),(4.105,.157),(4.122,.096)))
    m.loft(RED,[[(x+r*cos(a),-d,8+r*sin(a)) for a in (i*tau/48 for i in range(48))]
                for d,r in profile])


def screw(m,x,z,a):
    def point(u,d,v):
        return x+u*cos(a)-v*sin(a),-d,z+u*sin(a)+v*cos(a)
    for slot,path in (
        (RUBBER,((3.043,.569),(3.109,.569),(3.164,.513))),
        (GOLD,((3.1,.496),(3.169,.524),(3.239,.491),(3.265,.439))),
        (DARK,((3.246,.394),(3.303,.394)))):
        m.tube(slot,[(x,-d,z,r) for d,r in path],32)
    for sign in (-1,1):
        m.loft(STEEL,[[point(sign*r*cos(t),d,sign*r*sin(t))
                       for t in (cut+(tau*.5-2*cut)*j/21 for j in range(22))]
                      for d,r,cut in ((3.264,.421,.139),(3.337,.421,.139),
                                      (3.395,.391,.156),(3.421,.348,.193))])


def sides(m):
    for sign in (-1,1):
        x = sign*21.817
        pilot(m,x)
        for t in (-1,1):
            screw(m,sign*22.118,8+t*4.987,sign+t*.36)
            for k,width in enumerate((2.457,2.993,2.457)):
                z = 8+t*(2.196+.456*k)
                m.box(DARK,(x,-3.094,z),(width+.09,.294,.13),.139,.058,4,FRONT)
                m.box(GOLD if k==1 else STEEL,(x,-3.171,z),
                      (width,.183,.137),.09,.052,5,FRONT)
        # Feritoie luminose per chi arriva di lato, protette dalle alette.
        def insert(slot,d,y,z,w,h,r,depth,fillet):
            m.box(slot,(sign*d,y,z),(h,w,depth),r,fillet,6,(0,90,0))
        insert(DARK,24.505,.1,8,3.43,9.779,.802,.328,.085)
        insert(GOLD,24.659,.1,8,3.218,9.501,.709,.154,.059)
        insert(RUBBER,24.723,.1,8,3.007,9.287,.61,.143,.054)
        insert(RED,24.772,.1,8,2.61,8.862,.491,.181,.076)
        for k in range(7):
            z = 8+(k-3)*1.156
            insert(TEAL,24.824,.1,z,3.003,.587,.183,.252,.093)
            insert(STEEL,24.932,.1,z,2.578,.071,.034,.036,.012)
        for t in (-1,1):
            m.tube(GOLD,[(sign*d,.1,8+t*5.396,r) for d,r in
                         ((24.408,.29),(24.484,.319),(24.576,.254))],24)
            m.rod(DARK,(sign*24.565,.1,8+t*5.396),(sign*24.586,.1,8+t*5.396),.144,6)


def hinges(m):
    for x in (-14.93,14.93):
        def shaft(slot,a,b,r):
            m.rod(slot,(x+a,-3.156,.681),(x+b,-3.156,.681),r,36)
        shaft(GOLD,-3.441,3.441,.318)
        for a,b in ((-3.223,-1.723),(-1.628,1.628),(1.723,3.223)):
            m.tube(DARK,[(x+t,-3.156,.681,r) for t,r in
                         ((a,.467),(a+.061,.538),(a+.131,.552),(b-.131,.552),
                          (b-.061,.538),(b,.467))],36)
            for d in (a+.144,b-.144):
                shaft(GOLD,d-.039,d+.039,.564)
        for t in (-1,1):
            m.tube(STEEL,[(x+t*k,-3.156,.681,r) for k,r in
                          ((3.267,.373),(3.356,.449),(3.441,.427),(3.486,.339))],32)
            m.box(TEAL,(x+t*2.462,-2.253,.356),(1.295,1.842,.497),.179,.092,5)
        m.box(TEAL,(x,-3.221,1.075),(3.067,.772,.519),.197,.079,6,FRONT)
        for t in (-1,1):
            m.tube(GOLD,[(x+t*1.092,-d,1.289,r) for d,r in
                         ((3.456,.121),(3.494,.121),(3.526,.101),(3.542,.061))],20)
