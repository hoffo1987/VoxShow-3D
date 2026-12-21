"""Guscio superiore, tiranti, profilo luminoso e circuito della nuvola acustica."""

from math import cos, sin, tau

from regia import DARK, GOLD, RUBBER, STEEL, COPPER


WOOD, WALNUT, INK = "MI_Legno", "MI_Noce", "MI_Metallo"
BRASS, LIGHT, FELT, FABRIC = "MI_Ottone", "MI_LED", "MI_Tela", "MI_Petrolio"
LINING = "MI_FaldaNuvola"
PIPING = "MI_OrloNuvola"
LOOM = "MI_TrecciaNuvola"
LABEL = "MI_MarcaNuvola"
HANGERS = [(x,y) for x in (-87,87) for y in (-42,42)]


def rounded(dx,dy,r,z,n=12):
    return [(dx*s+r*cos(a),dy*t+r*sin(a),z)
            for k,(s,t) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for a in ((k+j/n)*tau/4 for j in range(n+1))]


def rim(m,slot,profile,n=12,smooth=True,base=(96.,45.5)):
    """Profilo raggio-quota, percorso in salita sul bordo esterno."""
    m.loft(slot,[rounded(*base,r,z,n) for r,z in profile],smooth,closed=True)


def turn(m,slot,x,y,z,profile,n=24,*,cap=True,down=False,smooth=True):
    k = -1 if down else 1
    m.loft(slot,[[(x+r*cos(a*tau/n),y+k*r*sin(a*tau/n),z+k*d) for a in range(n)]
                 for d,r in profile],smooth,closed=not cap)


def screw(m,x,y,z,size,angle,down=False):
    """Testa bombata con taglio, anello di battuta e fondo incassato."""
    sign = -1 if down else 1
    turn(m,DARK,x,y,z,[(-size*.091,size),(.108*size,size),(.119*size,.878*size)],
         18,down=down)
    def pt(d,u,v):
        return x+size*u,y+size*v*sign,z+sign*d*size
    for side in (-1,1):
        m.loft(STEEL,[[pt(h,side*r*cos(a+angle),side*r*sin(a+angle))
                       for a in (slit+(tau/2-2*slit)*j/8 for j in range(9))]
                      for h,r,slit in ((.096,.89,.075),(.222,.838,.086),(.31,.689,.111))])


def chassis(m):
    # Le quattro traverse raccolgono gli attacchi e restano nella battuta del telaio.
    rim(m,INK,((12.531,-15.268),(12.917,-14.967),(12.958,-14.292),
               (12.938,-12.734),(12.767,-12.614),(7.426,-12.614),
               (7.339,-12.828),(7.339,-15.268)))
    for sign in (-1,1):
        m.box(DARK,(sign*87,0,-13.962),(9.616,109.118,2.411),.499,.237,4)
        m.box(INK,(0,sign*42,-14.173),(208.672,8.064,2.119),.573,.17,4)
    for x in (-43.5,0,43.5):
        m.box(INK,(x,0,-14.134),(3.029,108.821,2.129),.438,.151,4)
    m.box(LINING,(0,0,-12.894),(209.473,107.303,.891),8.884,.364,10)
    # Fondello a cassetta. Il tessuto acustico resta visibile fra le nervature.
    rim(m,INK,((9.874,-13.301),(10.193,-12.936),(10.217,-11.526),
               (10.05,-11.338),(8.542,-11.337),(8.309,-11.556),(8.308,-13.264)))
    for sign in (-1,1):
        for x in (-87,-43.5,0,43.5,87):
            screw(m,x,sign*54.701,-11.347,.435,x*.014+sign)
        for x in (-43.5,0,43.5):
            m.box(DARK,(x,sign*25.913,-12.264),(1.605,47.621,.636),.702,.188,4)
            m.box(STEEL,(x,sign*25.913,-11.971),(.457,43.392,.103),.222,.042,4)
        for k in range(4):
            screw(m,sign*105.117,(k-1.5)*24.1,-11.334,.437,k*.62+sign)


def hangers(m):
    # Rosone contro il soffitto, fermafilo conico e bussola alla base del tirante.
    for j,(x,y) in enumerate(HANGERS):
        def spindle(slot,profile,n=28,**options):
            turn(m,slot,x,y,0,profile,n,**options)
        spindle(RUBBER,[(-.33,2.401),(-.159,2.506),(0,2.506)])
        spindle(INK,[(-2.984,1.614),(-2.833,1.932),(-2.601,2.011),
                     (-.744,2.011),(-.474,2.443),(-.282,2.443)])
        spindle(GOLD,[(-2.497,1.989),(-2.437,2.035),(-2.263,2.035),(-2.233,1.978)])
        spindle(STEEL,[(-3.687,.601),(-3.318,.684),(-3.063,1.037),(-2.878,1.189)])
        # Sei trefoli elicoidali serrati su un'anima.
        m.rod(INK,(x,y,-8.659),(x,y,-3.583),.263,14)
        for i in range(6):
            def strand(k):
                a = tau*(i/6+1.79*k/36)
                return x+.203*cos(a),y+.203*sin(a),-8.536+5.046*k/36,.101
            m.tube(STEEL,[strand(k) for k in range(37)],5)
        spindle(DARK,[(-12.558,3.951),(-12.329,4.163),(-11.941,4.061)])
        spindle(INK,[(-11.973,3.797),(-11.281,3.808),(-11.028,3.531)])
        spindle(STEEL,[(-11.052,2.597),(-10.822,2.959),(-10.379,2.931),
                       (-10.068,2.601),(-9.618,1.169),(-9.276,1.037)])
        spindle(RUBBER,[(-9.602,1.284),(-9.385,1.272),(-9.324,1.182)])
        spindle(BRASS,[(-9.335,1.032),(-9.27,1.124),(-8.57,1.124),(-8.397,.962)],
                6,smooth=False)
        spindle(INK,[(-8.452,.739),(-8.231,.751),(-7.988,.632)])
        spindle(STEEL,[(-8.066,.492),(-7.691,.484),(-7.632,.424)])
        for k in range(3):
            a = (k+.26*j)*tau/3
            screw(m,x+3.157*cos(a),y+3.157*sin(a),-11.064,.361,a*.51)


def diffuser(m):
    # Lamiera piegata e labbro brunito all'esterno del canale LED superiore.
    rim(m,DARK,((13.208,-14.283),(13.472,-14.207),(13.541,-13.977),
                (13.541,-13.636),(13.409,-13.557),(12.483,-13.551),
                (12.362,-13.904),(12.362,-14.281)))
    rim(m,STEEL,((12.998,-13.691),(13.102,-13.612),(13.145,-13.237),
                 (13.061,-13.164),(10.146,-13.166),(10.046,-13.311),
                 (10.046,-13.585),(10.198,-13.672)))
    rim(m,LIGHT,((12.741,-13.246),(12.928,-13.171),(12.981,-12.996),
                 (12.981,-11.097),(12.873,-10.761),(12.607,-10.6),
                 (10.869,-10.6),(10.669,-10.789),(10.632,-11.371),
                 (10.632,-13.243)),16)
    # Quattro giunti al cambio di direzione del profilo.
    for sign in (-1,1):
        for x in (-95.821,95.821):
            m.box(INK,(x,sign*57.291,-11.843),(.357,2.521,2.519),.143,.097,3)


def feed(m):
    # Il cavo scende dal soffitto e lascia spazio per sollevare il coperchio.
    x,y = 74.,-31.
    turn(m,RUBBER,x,y,0,[(-.493,2.876),(0,2.876)],36)
    turn(m,INK,x,y,0,[(-1.828,1.952),(-1.658,2.418),(-1.283,2.704),
                      (-.686,2.741),(-.381,2.547)],32)
    turn(m,BRASS,x,y,0,[(-2.616,.848),(-2.463,.96),(-1.758,.96)],6,smooth=False)
    turn(m,RUBBER,x,y,0,[(-3.203,.466),(-2.943,.539),(-2.556,.561)])
    # La scatola di alimentazione poggia su una lamina antivibrante.
    x0,y0 = 68.,-39.
    m.box(RUBBER,(x0,y0,-12.276),(29.921,12.747,.698),.821,.23,5)
    m.box(INK,(x0,y0,-10.494),(29.349,12.283,3.584),1.376,.443,5)
    m.box(STEEL,(x0,y0,-8.863),(29.217,12.121,.653),1.286,.205,6)
    m.box(DARK,(x0,y0,-8.512),(28.841,11.774,.417),1.202,.147,6)
    for sx in (-1,1):
        for sy in (-1,1):
            screw(m,x0+sx*13.209,y0+sy*4.68,-8.32,.417,sy*.68+sx)
    for k in range(12):
        m.box(INK,(55.871+.52*k,-38.91,-8.283),(.287,6.927,.133),.139,.058,3)
    m.box(GOLD,(67.16,-39,-8.269),(9.903,6.43,.176),.211,.056,4)
    m.label(67.16,-39,-8.142,9.672,6.074,False)
    gx,gy = 77.176,-38.814
    turn(m,INK,gx,gy,0,[(-8.361,1.633),(-8.111,1.653),(-7.972,1.467)])
    turn(m,BRASS,gx,gy,0,[(-8.021,1.103),(-7.423,1.113),(-7.272,.902)],6,smooth=False)
    turn(m,DARK,gx,gy,0,[(-7.344,.731),(-6.951,.693),(-6.304,.442)])
    for k in range(4):
        turn(m,RUBBER,gx,gy,-7.123+k*.199,[(-.057,.742-k*.062),(.073,.741-k*.062)],16)
    def curve(a,b,c,d):
        return [tuple((1-t)**3*i+3*(1-t)**2*t*j+3*(1-t)*t*t*k+t**3*l
                      for i,j,k,l in zip(a,b,c,d)) for t in (p/21 for p in range(21))]
    u,v,w = (x,y,-3.031),(75.911,-34.062,-6.69),(gx,gy,-6.361)
    cord = curve(u,(x,y,-6.923),(74.249,-31.179,-8.567),v)
    cord += curve(v,(77.448,-36.821,-4.967),(gx,gy,-3.908),w)+[w]
    m.tube(LOOM,[(*p,.354) for p in cord],12)
    # I due fili in bassa tensione arrivano al bordo interno del canale.
    for i,slot in enumerate((RUBBER,COPPER)):
        a,b = (54.076,-41.299+i*.774,-10.981),(47.959-i*.824,-53.908,-12.171)
        m.tube(slot,[(*p,.239) for p in curve(a,(47.104-i*1.03,a[1],-10.981),
                                             (b[0],-46.143,-12.213),b)+[b]],9)
    m.box(INK,(48.163,-52.981,-11.855),(3.123,2.162,1.189),.419,.189,3)
    screw(m,48.163,-53.227,-11.263,.396,.716)
