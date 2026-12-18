"""Battiscopa a più pezzi e mostre del vano. Misure in cm."""

from tappezzeria_studio import (DARK, EBONY, FOOT, GOLD, RUBBER, RUN, STEEL, WALNUT,
                               fastener, square)

FLOOR = .285

# Sezione normalizzata solo in profondità. La stessa serie di quote rende
# continui i filetti negli angoli fra zoccolature di spessore diverso.
PROFILES = (
    (RUBBER, ((-.06,FLOOR),(.774,FLOOR),(.814,.346),(.829,.496),(.806,.832),(-.06,.888))),
    (DARK, ((-.07,.711),(.941,.711),(.977,.816),(.977,1.176),(.862,1.324),(-.07,1.324))),
    (WALNUT, ((-.075,1.225),(.914,1.225),(.96,1.316),(.988,1.472),(.995,1.619),
              (.995,2.127),(.985,2.224),(.926,2.362),(.916,2.516),(.916,11.233),
              (.903,11.414),(.866,11.538),(.799,11.639),(-.075,11.639))),
    (DARK, ((-.08,11.471),(.764,11.471),(.787,11.567),(.787,12.732),(-.08,12.732))),
    (GOLD, ((.752,11.788),(.894,11.788),(.923,11.864),(.923,12.191),
            (.911,12.238),(.884,12.268),(.752,12.268))),
    (EBONY, ((-.072,12.498),(.852,12.498),(.901,12.571),(.969,12.767),
             (1.,12.989),(1.,13.265),(.978,13.512),(.943,13.652),(.89,13.766),
             (.795,13.834),(.156,13.938),(-.072,13.938))),
    (GOLD, ((.436,13.821),(.491,13.806),(.491,13.911),(.438,13.925))),
    (RUBBER, ((-.16,13.882),(.117,13.882),(.137,14.007),(.083,14.159),(-.126,14.337),(-.16,14.337))),
)


def baseboard(m,side):
    half = RUN[side]
    depth = FOOT[side]
    reach = depth-2
    # La frazione q scorre fra il tessuto e il filo esterno dello zoccolo.
    # Ai vertici la sua proiezione sull'altra parete determina il vero taglio.
    def end(u,q):
        if abs(u)<half:
            return u
        other = FOOT[(side+(1 if u>0 else -1))%4]
        cut = half-2-q*(other-2)
        return cut if u>0 else -cut

    if side==0:
        runs = [[-half,-311,-186,-65.154],[65.154,187,309,half]]
    else:
        runs = [[-half,-297,-145,8,161,304,half]]
    for cuts in runs:
        begin = end(cuts[0],0)
        final = end(cuts[-1],0)
        square(m,DARK,begin,final,.374,14.097,.293,1.972,.122,.043)
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            first = len(m.vertices)
            for mat,section in PROFILES:
                m.loft(mat,[[(end(at,q)+gap,2+reach*q,z) for q,z in section]
                            for at,gap in ((a,.028),(b,-.028))],False)
            m.grain(first,.31637*i+.0911*a)
            for x in (end(a,1.)+4.522,end(b,1.)-4.522):
                fastener(m,x,2+reach*.916+.097,6.998,.416,.239*x)
            if i:
                # Una linguetta sul retro esclude un lampo chiaro fra due tavole.
                square(m,RUBBER,a-.113,a+.113,1.02,13.546,1.633,2+reach*.754,.081,.036)
        if side==0:
            s = 1 if begin>0 else -1
            x = s*65.113
            m.box(EBONY,(x,(depth+1.55)*.5,7.035),(.179,depth-1.55,13.514),.083,.042)


def corners(m,side):
    # Il nastro flessibile a sezione concava gira una sola volta per angolo.
    h = RUN[side]-2.
    for slot,shape in (
        (RUBBER, ((.974,-.286),(.974,1.107),(.054,1.107),
                  (.041,.515),(-.071,.271),(-.302,.115),(-1.026,.061),(-1.026,-.286))),
        (DARK, ((-.661,-.132),(-.022,-.131),(-.012,.612),(-.143,.612),(-.19,.25),
                (-.305,.144),(-.661,.097)))):
        m.loft(slot,[[(h+x,2+y,z) for x,y in shape] for z in (14.014,319.923)],False)


def surround(m):
    """Coprifilo di 10 cm in noce, con battuta arretrata e filetto continuo."""
    def arch(slot,section):
        for k in range(3):
            start = len(m.vertices)
            rings = []
            for tip in (k,k+1):
                ring = []
                for r,d in reversed(section):
                    x = (55+r-(.019 if k==1 else 0))*(-1 if tip<2 else 1)
                    z = 221+r-(0 if k==1 else .018) if tip in (1,2) else FLOOR
                    ring.append((x,d,z))
                rings.append(ring)
            m.loft(slot,rings,False)
            if k!=1:
                m.vertical_grain(start)

    arch(DARK,((.091,.077),(9.922,.077),(9.922,1.894),(9.816,2.021),
               (.223,2.021),(.091,1.867)))
    arch(WALNUT,((.091,1.542),(9.744,1.542),(9.898,1.621),(9.988,1.861),
                 (9.988,6.951),(9.902,7.245),(9.704,7.443),(9.536,7.508),
                 (8.846,7.508),(8.669,7.672),(8.614,7.957),(8.514,8.209),
                 (8.327,8.419),(8.102,8.495),(2.697,8.495),(2.562,8.465),
                 (2.449,8.242),(2.312,8.231),(2.136,8.465),(2.023,8.495),
                 (.917,8.495),(.723,8.378),(.259,8.196),(.091,7.98)))
    arch(EBONY,((8.89,7.455),(9.566,7.455),(9.448,7.742),(9.173,7.797),(8.89,7.693)))
    arch(DARK,((.12,8.01),(1.392,8.045),(1.392,8.536),(1.29,8.699),(.12,8.699)))
    arch(GOLD,((.145,8.562),(1.137,8.562),(1.137,9.217),(.992,9.426),
               (.857,9.499),(.354,9.499),(.211,9.414),(.145,9.226)))
    arch(RUBBER,((.109,.164),(.491,.167),(.491,1.267),(.079,1.266),(.039,.652)))

    # Compensazione fra il bordo del telaio (220) e il sottotrave (221).
    square(m,DARK,-55.261,55.261,220.013,221.537,.091,1.595,.16,.069)
    square(m,RUBBER,-55.121,55.121,220.068,221.389,1.519,2.067,.153,.107)
    # Protezioni indipendenti al piede di ciascun montante.
    for sign in (-1,1):
        cx = sign*60.494
        for mat,w,d,t,lo,top,r,b in (
            (DARK,8.736,8.409,8.795,.329,14.337,.396,.118),
            (EBONY,8.362,8.632,8.977,.512,14.154,.327,.105),
            (GOLD,7.852,8.896,9.094,.805,13.873,.263,.093)):
            square(m,mat,cx-w/2,cx+w/2,lo,top,d,t,r,b)
        square(m,DARK,cx-3.63,cx+3.63,1.045,13.619,9.042,9.169,.151,.049)
        for dx in (-2.777,2.777):
            for z in (2.01,12.582):
                fastener(m,cx+dx,9.265,z,.36,z+cx+.19*dx,STEEL)
        for z in (4.72,7.234,9.748):
            square(m,EBONY,cx-3.192,cx+3.192,z-.227,z+.227,9.133,9.288,.199,.058)
        for z in (19.87,112.645,215.28):
            fastener(m,sign*60.583,8.593,z,.437,z*.471)
        fastener(m,sign*45.44,8.593,226.496,.437,sign*.616)
