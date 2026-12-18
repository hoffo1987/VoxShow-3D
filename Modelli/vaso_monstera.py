"""Gres blu inchiostro e miscela da aroidi. Misure in cm, fronte a −Y."""
from math import atan2, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np

from vaso import BARK, CLAY, EARTH, FINISH, HONEY, IVORY, PEAT, PERLITE, STRAW, TEAL, _turn


def _belly(a,z):
    t = 21.82-z
    shape = 19.42-.00942*t*t-.000955*max(t,0.)**3
    return shape+.052*sin(2*a+.13*z)+.029*cos(5*a-.15*z)+.016*sin(.57*z+7*a)


def _profile():
    # La pasta rimane scoperta sul fondo e sulle due facce del foro.
    foot = [
        (2.12,1.26,CLAY), (2.15,9.37,CLAY), (2.03,9.92,CLAY),
        (1.72,10.22,CLAY), (1.46,10.43,CLAY), (1.38,10.61,CLAY),
        (1.38,11.86,CLAY), (1.47,12.12,CLAY), (1.77,12.28,CLAY),
        (3.58,12.36,CLAY), (3.82,12.48,CLAY), (3.91,12.68,CLAY),
        (4.11,12.80,CLAY), (4.27,12.83,CLAY), (4.48,12.77,TEAL),
        (4.63,12.76,TEAL), (4.97,12.82,TEAL), (5.35,12.98,TEAL),
        (5.77,13.23,TEAL), (6.28,13.63,TEAL),
    ]
    curve = [(z,_belly,TEAL) for z in (
        7.08,7.89,8.85,9.86,11.04,12.16,13.51,14.76,16.04,17.41,18.64,
        19.88,21.13,22.72,24.38,25.61,26.83,28.17,29.3,30.28,31.12)]
    rim = [
        (31.77,18.49,TEAL), (32.27,18.47,TEAL), (32.73,18.52,TEAL),
        (33.09,18.64,TEAL), (33.51,18.85,TEAL), (33.94,19.15,TEAL),
        (34.32,19.31,TEAL), (34.68,19.36,TEAL), (35.05,19.29,TEAL),
        (35.42,19.10,TEAL), (35.72,18.80,TEAL), (35.88,18.53,TEAL),
        (35.92,18.21,TEAL), (35.88,17.96,TEAL), (35.74,17.71,TEAL),
        (35.51,17.52,TEAL), (35.26,17.44,TEAL), (34.81,17.39,TEAL),
        (33.51,17.38,TEAL), (32.03,17.38,TEAL), (31.6,17.39,CLAY),
    ]
    inner = [
        (28.86,17.68,CLAY), (23.13,18.08,CLAY), (18.,17.86,CLAY),
        (14.33,17.07,CLAY), (10.4,15.46,CLAY), (7.2,13.11,CLAY),
        (5.52,11.62,CLAY), (4.38,9.61,CLAY), (3.92,6.12,CLAY),
        (3.72,1.83,CLAY), (3.61,1.34,CLAY), (3.38,1.16,CLAY),
        (3.01,1.13,CLAY), (2.31,1.14,CLAY),
    ]
    return foot+curve+rim+inner,9,len(foot+curve+rim)-1


def _ceramic(m, unwrap):
    # Sottovaso basso e svasato, labbro a doppio risvolto.
    _turn(m,unwrap,120,(
        (.23,10.47,CLAY), (.17,10.94,CLAY), (.04,11.16,CLAY),
        (0,11.36,CLAY), (0,12.91,CLAY), (.07,13.14,CLAY),
        (.26,13.27,CLAY), (.39,14.56,IVORY), (.49,15.21,IVORY),
        (.72,15.90,IVORY), (1.17,16.62,IVORY), (1.92,17.48,IVORY),
        (2.24,17.93,IVORY), (2.54,18.39,IVORY), (2.71,18.72,IVORY),
        (2.86,18.82,IVORY), (2.98,18.77,IVORY), (3.11,18.76,IVORY),
        (3.19,18.84,IVORY), (3.46,18.91,IVORY), (3.69,18.79,IVORY),
        (3.87,18.54,IVORY), (3.92,18.23,IVORY), (3.81,17.96,IVORY),
        (3.48,17.63,IVORY), (2.72,16.86,IVORY), (2.04,15.86,IVORY),
        (1.56,14.72,IVORY), (1.41,13.79,IVORY), (1.38,13.08,IVORY),
    ),117/tau)
    profile,start,end = _profile()
    rings = []
    n = 192
    for z,size,_ in profile:
        ring = []
        for j in range(n):
            a = tau*j/n
            r = size(a,z) if callable(size) else size
            dz = .052*sin(3*a+.09*z)+.025*cos(5*a-.22*z) if z>4 else 0
            ring.append((r*cos(a),r*sin(a),z+dz))
        rings.append(ring)
    offset = len(m.faces)
    m.loft(CLAY,rings,closed=True)
    for i,(_,_,slot) in enumerate(profile):
        k = offset+i*n
        m.surface[k:k+n] = [(slot,True)]*n
    rings.append(rings[0])
    for low,high in ((0,start),(start,end),(end,len(profile))):
        unwrap.append((offset+low*n,rings[low:high+1],117/tau))


def _waves(m,bearing):
    """Sole ocra e tre onde di barbottina. Il retro entra nel fianco del vaso."""
    def point(x,z,depth):
        a = bearing+x/19.42
        r = _belly(a,z)+depth
        return r*cos(a),r*sin(a),z

    rings = []
    for j in range(25):
        a = (pi-.198)*(j/24-.5)
        z = 21.94+1.94*sin(a)
        width = 1.94*cos(a)
        ring = [point(.64+u*width,z,.068+.083*(1-u*u)*cos(a)**2)
                for u in np.linspace(-1.,1.,11)]
        ring.extend(point(.64+u*width,z,-.075) for u in np.linspace(1.,-1.,11))
        rings.append(ring)
    m.loft(HONEY,rings)
    for index,(length,offset,thick,slot) in enumerate(((6.84,0.,.098,HONEY),
                                                       (5.68,-.46,.071,CLAY),
                                                       (3.98,.70,.074,HONEY))):
        rings = []
        for j in range(43):
            t = j/42
            x = length*(2*t-1)+offset
            z = 19.41-index*.69+.32*sin(x*.93-1.42+.37*index)+.13*sin(x*1.72+.65)
            w = thick*(.20+.80*sin(pi*t)**.44)
            rings.append([point(x,z+u*w,d)
                          for u,d in ((-1,-.078),(-1,.018),(-.54,.083),(0,.100),
                                      (.54,.083),(1,.018),(1,-.078))][::-1])
        m.loft(slot,rings)

def _bed(m, roots, rng):
    """Traccia il letto poligonale e restituisci la quota reale sulle sue facce."""
    count,steps = 120,40
    dr,da = 17.53/steps,tau/count
    def level(x,y,r):
        gap = min((hypot(x-u,y-v)-s for u,v,s in roots),default=100.)
        bank = .39*exp(-((gap-.18)/.77)**2)-.33*exp(-((r-16.6)/.75)**2)
        lumps = (.19*sin(.85*x-.40*y)+.12*cos(1.33*y+.51*x)
                 +.154*sin(2.14*x+1.41*y)+.074*sin(4.01*y-2.84*x))
        return 32.8-.00079*r*r+bank+lumps+rng.uniform(-.082,.082)

    rings = []
    for j in range(1,steps+1):
        ring = []
        for i in range(count):
            r = dr*j
            x,y = r*cos(da*i),r*sin(da*i)
            ring.append((x,y,level(x,y,r) if j>1 else 32.8))
        rings.append(ring)
    bottom = [(x,y,30.06) for x,y,z in rings[-1]]
    first = len(m.faces)+count
    m.loft(EARTH,[bottom,*reversed(rings)])
    # Fissa la diagonale prima dell'esportazione per ancorare i granuli
    # esattamente agli stessi triangoli in Blender e nel gioco.
    split = []
    for a,b,c,d in m.faces[first:-2]:
        split.extend(((a,b,c),(a,c,d)))
    m.faces[first:-2] = split
    m.surface[first:-2] = [(EARTH,True)]*len(split)

    def height(x,y):
        angle = atan2(y,x)%tau
        i = int(angle/da)%count
        k = (i+1)%count
        t = angle-i*da
        q = hypot(x,y)/(dr*sin(da))
        u = q*sin(da-t)
        radial = u+q*sin(t)
        j = int(radial)
        if j==0:
            return 32.8
        f = radial-j
        a,b = rings[j][i][2],rings[j][k][2]
        c,d = rings[j-1][k][2],rings[j-1][i][2]
        if u<=f*(j+1):
            return (1-f)*c+f*b+(a-b)*u/(j+1)
        return (1-f)*c+f*a+(d-c)*(u-f*(j+1))/j
    return height


def _mix(m,roots):
    rng = Random(78343)
    rand = rng.uniform
    height = _bed(m,roots,rng)
    occupied = {}

    def placement(half,width):
        # Due calotte e un segmento proteggono la sagoma dei frammenti
        # lunghi. Celle di 2 cm per non riprovare contro tutta la miscela.
        def available(x,y):
            if hypot(x,y)+width>17.15:
                return False
            if any(hypot(x-u,y-v)<width+s for u,v,s in roots):
                return False
            ix,iy = int(10+x/2),int(10+y/2)
            cells = ((i,j) for i in range(ix-1,ix+2) for j in range(iy-1,iy+2))
            return all(hypot(x-u,y-v)>=width+s for key in cells for u,v,s in occupied.get(key,()))

        for _ in range(27):
            a = tau*rng.random()
            r = sqrt(rng.random())*(17.15-half)
            x,y = r*cos(a),r*sin(a)
            turn = tau*rng.random()
            ca,sa = cos(turn),sin(turn)
            span = max(0.,half-width)
            centers = [(x,y)]
            if span:
                centers.extend((x+ca*s,y+sa*s) for s in (-span,span))
            if all(available(u,v) for u,v in centers):
                for u,v in centers:
                    occupied.setdefault((int(10+u/2),int(10+v/2)),[]).append((u,v,width))
                return x,y,ca,sa
        return None

    # Scaglie di pino e cocco. Le crepe seguono le fibre fino ai bordi scheggiati.
    for total,lo,hi in ((69,1.,1.43),(97,.61,1.),(82,.39,.61)):
        for _ in range(total):
            size = rand(lo,hi)
            broad = size*rand(.39,.66)
            pos = placement(size*1.11,broad*1.07)
            if not pos:
                continue
            x,y,ca,sa = pos
            slot = rng.choice((BARK,BARK,BARK,BARK,STRAW,PEAT))
            path = []
            pitch = rand(-.22,.21)
            twist = rand(-.14,.16)
            break_at = rand(-.32,.19)
            bow = rand(-.11,.12)
            base = height(x,y)
            thick = size*rand(.42,.71)
            for t in (-1.,-.6,0.,.61,1.):
                chips = []
                bevel = (1-.32*t**4)*rand(.89,1.)
                center = base+size*(pitch*t+bow*t*t)
                for side,h in ((-.68,-.76),(.69,-.76),(.96,-.11),(.92,.27),(.63,.75),
                               (break_at+.25,.81),(break_at+.085,.44),(break_at-.08,.85),
                               (-.72,.73),(-1,.16)):
                    u = size*(t+t**4*rand(-.086,.092))
                    w = broad*bevel*(side+.08*sin(4*t))
                    xx,yy = x+u*ca-w*sa,y+u*sa+w*ca
                    z = center+thick*(h+twist*t*side+rand(-.056,.058))
                    if h<-.5:
                        z = min(z,height(xx,yy)-.14)
                    chips.append((xx,yy,z))
                path.append(chips)
            m.loft(slot,path,False)

    # Perlite gonfia e carbone più spigoloso. La corona è decentrata
    # rispetto alla sezione d'appoggio e i grani più grandi hanno spalle.
    for total,lo,hi in ((142,.32,.72),(246,.18,.38),(270,.09,.19)):
        for _ in range(total):
            radius = rand(lo,hi)
            pos = placement(radius,radius)
            if not pos:
                continue
            x,y,ca,sa = pos
            slot = rng.choice((PEAT,PEAT,PERLITE,PERLITE,PERLITE,EARTH,EARTH,BARK))
            n = rng.choice((5,6,7))
            width = rand(.62,.95)
            z = height(x,y)
            lift = radius*rand(.66,1.16)
            skew = rand(-.18,.19)
            outline = []
            for j in range(n):
                a = tau*(j+rand(-.17,.17))/n
                r = radius*rand(.65,.97)
                u,w = r*cos(a),width*r*sin(a)
                outline.append((u*ca-w*sa,u*sa+w*ca,rand(-.13,.14)))
            bands = [(.32,-.69),(1.,.24)]
            if radius>.32:
                bands.append((rand(.69,.87),.63))
            bands.append((rand(.31,.53),.88))
            rings = []
            for scale,h in bands:
                ring = []
                for u,w,d in outline:
                    xx = x+scale*u+skew*radius*(1-scale)
                    yy = y+scale*w-skew*radius*(1-scale)
                    zz = z+lift*(h+d)
                    if h<0:
                        zz = min(zz,height(xx,yy)-.082)
                    ring.append((xx,yy,zz))
                rings.append(ring)
            m.loft(slot,rings,smooth=slot==PERLITE and radius>.24)

    # Fibre di cocco curve e riccioli di sfagno, con entrambi i capi interrati.
    for _ in range(125):
        length = rand(1.18,3.8)
        az = tau*rng.random()
        width,bow = rand(.028,.073),rand(-.52,.62)
        for trial in range(14):
            turn = tau*rng.random()
            r = sqrt(rng.random())*(16.93-length*.56)
            x,y = r*cos(turn),r*sin(turn)
            if all(hypot(x-u,y-v)>s+length*.58+.12 for u,v,s in roots):
                break
        else:
            continue
        path = []
        for j in range(8):
            t = j/7
            s,u = (t-.5)*length,bow*sin(t*pi)+.077*sin(9*t)
            xx,yy = x+s*cos(az)-u*sin(az),y+s*sin(az)+u*cos(az)
            z = height(xx,yy)+.196*sin(pi*t)-.382*(2*t-1)**4
            path.append((xx,yy,z,width*(.58+.42*sin(pi*t))))
        m.tube(rng.choice((STRAW,STRAW,BARK)),path,5)


def pot(m,roots):
    unwrap = []
    _ceramic(m,unwrap)
    _waves(m,-pi/2)
    _waves(m,pi/2)
    _mix(m,roots)
    m.collision((0,0,17.5),(31,31,35))
    return unwrap


def _reactive(u,v,noise):
    # La V del vaso segue l'intero profilo tornito. Torniamo ai cm reali
    # per far correre lo smalto attraverso la spalla e il risvolto del bordo.
    profile,start,end = _profile()
    path = [(r(0.,z) if callable(r) else r,z) for z,r,_ in profile[start:end+1]]
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    z = np.interp((v*448-10)*54/428,length,np.asarray(path)[:,1]).astype('f')
    a = tau*(2048*u[:1]-10)/2028
    stream = noise(178,13)+.52*noise(428,29)+.31*noise(926,67)
    grain = noise(2048,448)
    stain = noise(38,13)+.54*noise(106,18)
    edge = 30.13+.66*np.sin(3*a+.8)+.39*np.sin(8*a)+.23*np.sin(16*a)
    rng = Random(78397)
    # Rivoli di ampiezza indipendente con l'estremità a goccia.
    for j in range(71):
        angle = tau*(j+rng.uniform(-.37,.37))/71
        width = rng.uniform(.018,.064)
        drop = .27+3.89*rng.random()**1.93
        span = np.sin((a-angle)*.5)*2/width
        edge -= drop*np.exp(-span*span)
    depth = z-edge+.19*stream+.28*stain
    pool = np.exp(-((depth-.18)/.36)**2)
    glaze = .5+.5*np.tanh(depth*1.43)
    fog = .5+.5*np.tanh((z-32.44+.48*stream+.65*stain)*1.54)
    lip = np.clip((z-35.64+.049*stream)*4.,0,1)
    bubbles = noise(691,199)+.16*grain
    sparks = np.clip((bubbles-1.54)*1.33,0,1)
    flecks = np.clip((-bubbles-1.68)*1.71,0,1)
    wheel = np.sin(51*tau*v+.68*noise(5,38)+.07*stream)
    light = np.maximum(.3,1+.11*stain+.083*stream+.041*grain+.022*wheel-.48*flecks)
    bleed = .21*noise(13,4)+.125*noise(84,11)
    blue = (.011,.034,.103)
    cobalt = (.016,.116,.220)
    foam = (.178,.362,.364)
    amber = (.413,.184,.073)
    glow = (.111,.232,.142)
    rgb = []
    for ink,wash,foam_color,ring,accent in zip(blue,cobalt,foam,amber,glow):
        value = ink*(1-glaze)+wash*glaze
        value = value*(1-fog)+foam_color*fog+accent*pool
        value *= 1+.43*bleed
        value = value*(1-lip)+ring*lip
        rgb.append(value*light+sparks*(.048+.073*glaze))
    relief = .087*wheel+.082*stain+.119*stream+.041*grain+.43*pool-.26*flecks
    rough = .293+.041*stain+.017*grain-.045*glaze+.033*sparks+.069*flecks
    return rgb,relief,rough


def glaze_atlas(folder):
    """Smalto cobalto, pasta del piede e residui vegetali per il solo vaso 078."""
    from superfici import field,write

    swatches = {
        IVORY: ((.016,.063,.117),.308), CLAY: ((.489,.263,.113),.538),
        HONEY: ((.732,.371,.086),.302), EARTH: ((.054,.024,.012),.659),
        BARK: ((.191,.061,.024),.609), PEAT: ((.021,.016,.013),.731),
        STRAW: ((.347,.151,.049),.649), PERLITE: ((.657,.604,.512),.694),
    }
    buffers = np.zeros((5,2048,2048),dtype=np.float32)
    for i,(name,(x,y,w,h)) in enumerate(FINISH.items()):
        u,v,noise = field(w,h,7830+i)
        if name==TEAL:
            rgb,relief,rough = _reactive(u,v,noise)
        else:
            tint,rough = swatches[name]
            grain = noise(w,h)
            patches = noise(34,24)
            grit = noise(w//2,h//2)
            cells = noise(w//7,h//7)
            if name in (IVORY,HONEY,CLAY):
                wheel = np.sin(64*tau*v+.4*noise(6,25))
                spots = np.clip((.32*grain+grit-1.76)*1.48,0,1)
                light = 1+.082*patches+.038*cells+.036*grain+.019*wheel-.64*spots
                rgb = [c*np.maximum(.04,light) for c in tint]
                rough += .026*patches+.015*grain+.11*spots
                relief = .071*wheel+.067*cells+.064*grain-.21*spots
                if name==IVORY:
                    # Lo smalto raccolto nelle due pieghe sul bordo del piatto.
                    distance = (v*h-10)*54/(h-20)
                    bloom = np.exp(-((distance-10.81+.12*patches)/.64)**2)
                    bloom += .59*np.exp(-((distance-9.49+.036*patches)/.18)**2)
                    rgb[0] += .046*bloom
                    rgb[1] += .121*bloom
                    rgb[2] += .148*bloom
            else:
                pores = np.exp(-((cells+.23*grit)/.21)**2)
                light = .95+.234*cells+.124*grit+.107*grain-.39*pores
                rough += .034*grit-.026*patches
                relief = .921*cells+.419*grit+.19*grain-.76*pores
                if name in (BARK,STRAW,PEAT):
                    grooves = noise(18,119)+.67*noise(38,216)
                    cracks = np.clip((grooves-1.16)*1.57,0,1)
                    light += .196*patches-.46*cracks+.089*grooves
                    relief += .57*grooves-.74*cracks
                if name==PERLITE:
                    pits = np.clip((grit+.27*cells-1.08)*1.41,0,1)
                    light = .94+.059*grain+.071*cells-.314*pits
                    relief = relief*.53-.55*pits
                rgb = [c*np.clip(light,.11,1.52) for c in tint]
        value = np.clip(128/255+(rough-.48)/.55,0,1)
        buffers[:,y:y+h,x:x+w] = np.stack((*rgb,relief,value))
    write(folder,"GresMonstera",buffers[:3],buffers[3],buffers[4],wrap=False)
