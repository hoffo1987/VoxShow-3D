"""Testa del faro, radiatore, gruppo ottico e schermo a lamelle concentriche."""

from math import cos, sin, tau

from regia import DARK, GOLD, RUBBER, STEEL, COPPER
from binario_faro import ALLOY, BRASS, FELT, INK, MARK, PAINT, lathe, screw


LIGHT = "MI_Opale"
MIRROR = "MI_SpecchioFaro"


def radial(m,slot,a,r,z,depth,width,height,edge=.035,rounding=.027):
    m.box(slot,(r*cos(a),r*sin(a),z),(depth,width,height),
          edge,rounding,2,(0,0,a*360/tau))


def radiator(m):
    # La corona delle costole lascia uno spazio continuo intorno al nocciolo.
    lathe(m,INK,[(-14.026,5.572),(-13.696,5.561),(-13.61,4.977),
                 (-10.208,4.909),(-9.83,4.724),(-9.621,4.28)],64,solid=True)
    for k in range(16):
        a = k*tau/16
        radial(m,DARK,a,5.405,-12.018,1.14,.381,3.057,.125,.103)
    for i in range(6):
        z = -13.526+i*.541
        r = 6.604 if i<4 else (6.474 if i==4 else 6.222)
        lathe(m,INK,((z-.116,r-.108),(z-.071,r),(z+.026,r),(z+.082,r-.071),
                     (z+.082,4.81),(z-.116,4.81)),64)
        lathe(m,ALLOY,((z-.067,r-.018),(z-.048,r+.018),(z+.023,r+.018),
                       (z+.029,r-.021)),64)
    # Fondello arcuato e imbocchi del portalampada.
    lathe(m,PAINT,[(-10.571,5.781),(-10.498,5.978),(-10.421,6.016),
                   (-10.28,5.969),(-10.029,5.627),(-9.738,5.017),
                   (-9.532,4.346),(-9.47,3.972)],72,solid=True)
    lathe(m,BRASS,((-10.398,5.953),(-10.377,6.04),(-10.299,6.011),(-10.247,5.876)),64)
    lathe(m,DARK,[(-9.497,1.616),(-9.393,1.545),(-9.347,1.411)],40,solid=True)
    lathe(m,STEEL,[(-9.397,1.203),(-9.328,1.322),(-9.25,1.187)],40,solid=True)
    screw(m,(0,0,-9.265),(0,0,1),.312,1.277)
    for k in range(28):
        a = (k+.5)*tau/28
        # Quattro viti, un pressacavo e le prese del raffreddamento.
        if k in (19,20,21,22):
            continue
        if k in (3,10,16,25):
            screw(m,(3.101*cos(a),3.101*sin(a),-9.488),(0,0,1),.689*k,1.153)
        else:
            radial(m,DARK,a,2.964,-9.456,1.628,.316,.092,.146,.039)
            radial(m,INK,a,2.964,-9.395,1.377,.119,.06,.053,.025)


def mantle(m):
    lathe(m,PAINT,[(-23.819,6.016),(-23.576,6.164),(-22.957,6.243),
                   (-22.347,6.282),(-18.126,6.282),(-18.088,6.373),(-18.019,6.426),
                   (-17.907,6.456),(-14.241,6.456),(-14.113,6.414),(-13.982,6.298),
                   (-13.911,6.089),(-13.869,5.852)],88,solid=True)
    # Cartiglio in ottone satinato, curvato sulla cassa e fissato alle estremità.
    for sign in (-1,1):
        a = sign*tau*.25
        def arc(depth,z,half):
            return [(depth*cos(u),depth*sin(u),z) for u in
                    (a+(2*j/30-1)*half for j in range(31))]
        # Estrusione per sezione longitudinale, chiusa sui due estremi.
        for slot,r1,r2,zmin,zmax,half in (
            (BRASS,6.427,6.544,-17.682,-14.659,.668),
            (MARK,6.532,6.561,-17.582,-14.756,.649)):
            m.loft(slot,list(zip(arc(r1,zmin,half),arc(r1,zmax,half),
                                 arc(r2,zmax,half),arc(r2,zmin,half))),False)
        for t in (-1,1):
            u = a+t*.739
            screw(m,(6.438*cos(u),6.438*sin(u),-16.149),(cos(u),sin(u),0),u+.33,.963)
    # Il riferimento color rame indica il bloccaggio dell'anello anteriore.
    lathe(m,GOLD,((-14.61,6.433),(-14.581,6.495),(-14.46,6.495),(-14.432,6.423)),80)
    lathe(m,RUBBER,((-18.641,6.373),(-18.528,6.483),(-18.343,6.484),(-18.179,6.355),
                    (-18.137,6.198),(-18.628,6.198)),72)
    lathe(m,INK,((-22.446,6.244),(-22.318,6.482),(-22.261,6.495),(-18.746,6.495),
                 (-18.669,6.419),(-18.642,6.211)),80)
    for i in range(48):
        a = i*tau/48
        width = .467
        radial(m,FELT,a,6.498,-20.483,.202,width,2.919,.089,.082)
    for z in (-22.131,-18.845):
        lathe(m,ALLOY,((z-.061,6.424),(z-.041,6.543),(z+.041,6.543),(z+.064,6.421)),80)
    lathe(m,DARK,((-23.761,6.16),(-23.549,6.398),(-23.43,6.444),(-22.768,6.44),
                  (-22.536,6.321),(-22.473,6.189)),80)
    for sign in (-1,1):
        a = sign*tau/4
        radial(m,COPPER,a,6.447,-23.105,.075,.153,.516,.029,.026)
        for i in range(-5,6):
            u = a+i*.069
            height = .292 if i%5==0 else .163
            radial(m,ALLOY,u,6.449,-22.805,.064,.071,height,.018,.016)


def reflector(m):
    # La campana sfaccettata apre verso il basso. Ogni settore è inclinato
    # rispetto ai due adiacenti e lascia correre un diverso riflesso.
    profiles = [(-25.982,5.292),(-25.94,5.45),(-23.476,5.43),
                (-23.421,3.216),(-23.616,3.218),(-23.78,3.461),(-23.989,3.712),
                (-24.263,4.007),(-24.621,4.331),(-25.007,4.588),(-25.456,4.857),
                (-25.849,5.058),(-25.989,5.163)]
    def facets(z,r,k):
        return [(r*cos(a),r*sin(a),z)
                for a in ((i+(.173 if k%2 else 0))*tau/36 for i in range(36))]
    m.loft(MIRROR,[facets(z,r,k) for k,(z,r) in enumerate(profiles)],False,closed=True)
    lathe(m,DARK,((-23.842,3.303),(-23.694,3.468),(-23.341,3.351),
                  (-23.341,2.977),(-23.832,2.964)),72)
    # Lente gradinata con centro convesso e risalti concentrici.
    profile = [(-24.941,.284),(-24.906,.537),(-24.851,.742),(-24.789,.886)]
    for j in range(7):
        z = -24.647+.112*j
        r = .882+.312*j
        profile.extend(((z,r+.031),(z+.014,r+.054),(z-.045,r+.072),
                        (z-.073,r+.094),(z-.079,r+.123),(z-.052,r+.187),
                        (z+.017,r+.267),(z+.084,r+.305)))
    profile.extend(((-23.811,3.178),(-23.683,3.194),(-23.465,3.155)))
    lathe(m,LIGHT,profile,64,solid=True)


def shield(m):
    # Gola di sicurezza, corona frontale e labbro scuro antiriflesso.
    lathe(m,PAINT,((-26.443,6.079),(-26.409,6.217),(-26.304,6.384),
                   (-26.139,6.492),(-25.939,6.534),(-23.927,6.534),
                   (-23.767,6.447),(-23.648,6.267),(-23.643,5.393),
                   (-25.878,5.392),(-26.443,5.54)),84)
    lathe(m,BRASS,((-26.541,6.073),(-26.454,6.346),(-26.334,6.489),
                   (-26.217,6.539),(-26.139,6.529),(-26.132,6.246),(-26.40,6.008)),84)
    lathe(m,DARK,((-26.65,5.968),(-26.569,6.114),(-26.433,6.178),(-26.214,6.016),
                  (-26.103,5.256),(-26.214,5.134),(-26.569,5.133),(-26.65,5.263)),84)
    lathe(m,STEEL,((-26.602,5.642),(-26.628,5.601),(-26.667,5.589),
                   (-26.674,5.719),(-26.628,5.723)),84)
    for i in range(6):
        a = (i+.5)*tau/6
        screw(m,(5.665*cos(a),5.665*sin(a),-26.663),(0,0,-1),a*.69,.942)
    # Due lamelle sottili con tre staffe appoggiate sulla ghiera.
    for r in (2.43,3.822):
        lathe(m,INK,((-26.588,r-.044),(-26.565,r),(-25.876,r),
                     (-25.851,r-.038),(-25.851,r-.114),(-26.562,r-.114)),72)
    for i in range(3):
        a = i*tau/3+tau/12
        radial(m,DARK,a,3.805,-26.277,3.011,.168,.552,.057,.043)
        radial(m,GOLD,a,5.226,-26.338,.393,.489,.481,.083,.061)
    for i in range(3):
        a = i*tau/3
        radial(m,INK,a,6.505,-25.148,.297,.841,1.488,.123,.119)
        screw(m,(6.624*cos(a),6.624*sin(a),-25.092),(cos(a),sin(a),0),a*.791,.813)
