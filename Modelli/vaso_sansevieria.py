"""Vaso della Laurentii in gres sabbia e argilla rossa. Fronte verso −Y, cm."""
from math import atan2, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np

from vaso import BARK, CLAY, EARTH, FINISH, HONEY, IVORY, PEAT, PERLITE, STRAW, TEAL, _turn


def _wall(a, z):
    return 18.48+.024*(z-10)+.041*sin(3*a+.084*z)+.021*cos(5*a-.15*z)


def _ceramic(m, unwrap):
    # Sottovaso. Centro leggermente sollevato da terra e vaschetta piana.
    _turn(m, unwrap, 128, (
        (.18, 12.21, CLAY), (.14, 12.78, CLAY), (0, 13.08, CLAY),
        (0, 15.07, CLAY), (.08, 15.36, CLAY), (.24, 15.50, CLAY),
        (.31, 16.77, CLAY), (.53, 17.64, CLAY), (.91, 18.24, CLAY),
        (1.72, 18.86, CLAY), (2.70, 19.42, CLAY), (2.93, 19.57, CLAY),
        (3.08, 19.56, TEAL), (3.16, 19.64, TEAL), (3.37, 19.67, TEAL),
        (3.52, 19.58, CLAY), (3.61, 19.38, CLAY), (3.63, 19.13, CLAY),
        (3.54, 18.90, CLAY), (3.27, 18.66, CLAY), (2.71, 18.38, CLAY),
        (2.13, 17.92, CLAY), (1.53, 17.18, CLAY), (1.31, 16.39, CLAY),
        (1.28, 15.81, CLAY),
    ),117/tau)
    # La corona da 13,67 a 14,86 poggia sulle stesse quote della conca.
    foot = [
        (2.06, 1.18, CLAY), (2.06, 12.49, CLAY), (1.87, 13.03, CLAY),
        (1.43, 13.37, CLAY), (1.28, 13.67, CLAY), (1.28, 14.86, CLAY),
        (1.44, 15.10, CLAY), (1.71, 15.24, CLAY), (2.98, 15.29, CLAY),
        (3.34, 15.58, CLAY), (3.84, 16.54, CLAY), (4.39, 17.22, CLAY),
        (5.06, 17.76, CLAY), (5.78, 18.09, CLAY), (6.59, 18.29, CLAY),
        (7.94, 18.38, CLAY), (8.12, 18.39, CLAY), (8.25, 18.34, CLAY),
        (8.36, 18.36, CLAY), (8.48, 18.44, CLAY), (9.58, 18.46, CLAY),
        (9.76, 18.52, IVORY),
    ]
    body = [(z,_wall,IVORY) for z in (10.02,11.73,14,16,18,20,22,24,26,28,30,32,33.44)]
    lip = [
        (34.13, 19.07, IVORY), (34.68, 19.08, IVORY), (35.07, 19.04, IVORY),
        (35.35, 18.92, IVORY), (35.52, 18.74, IVORY), (35.64, 18.46, IVORY),
        (35.66, 18.17, IVORY), (35.60, 17.92, IVORY), (35.49, 17.71, IVORY),
        (35.29, 17.55, IVORY), (34.99, 17.47, IVORY), (34.44, 17.45, IVORY),
        (33.09, 17.44, IVORY), (31.22, 17.43, CLAY),
    ]
    inside = [
        (25, 17.33, CLAY), (12, 17.06, CLAY), (7.42, 16.79, CLAY),
        (6.04, 16.39, CLAY), (4.84, 15.32, CLAY), (4.02, 13.76, CLAY),
        (3.61, 11.52, CLAY), (3.41, 1.67, CLAY), (3.31, 1.18, CLAY),
        (3.12, 1.04, CLAY), (2.27, 1.04, CLAY),
    ]
    profile = foot+body+lip+inside
    n = 192
    rings = []
    for z, size, _ in profile:
        ring = []
        for j in range(n):
            angle = tau*j/n
            r = size(angle,z) if callable(size) else size
            dz = .057*sin(2*angle+.04*z)+.019*cos(7*angle) if z>4 else 0
            ring.append((r*cos(angle),r*sin(angle),z+dz))
        rings.append(ring)
    start = len(m.faces)
    m.loft(CLAY,rings,closed=True)
    for i,(_,_,slot) in enumerate(profile):
        k = start+i*n
        m.surface[k:k+n] = [(slot,True)]*n
    # Lo sviluppo metrico si interrompe al piede e sotto la terra.
    cut = len(foot+body+lip)-1
    rings.append(rings[0])
    for low,high in ((0,8),(8,cut),(cut,len(profile))):
        unwrap.append((start+low*n,rings[low:high+1],117/tau))


def _dawn(m, bearing):
    """Il motivo aderisce alla stessa superficie mossa della parete tornita."""
    def point(x, y, depth):
        a = bearing+x/18.73
        z = 20.25+y
        r = _wall(a,z)+depth
        return r*cos(a),r*sin(a),z

    # Gli archi passano dalla semicurva a due piedritti di altezza diversa.
    for k,(radius,width,slot) in enumerate(((4.27,.125,TEAL),(4.97,.196,CLAY),(5.76,.082,HONEY))):
        drop = 2.91+.46*k
        path = [(0.,-drop),(0.,-drop+.08),(0.,-drop+.21)]
        path.extend((pi*j/44,0.) for j in range(45))
        path.extend(((pi,-drop+.21),(pi,-drop+.08),(pi,-drop)))
        rings = []
        for i,(a,dy) in enumerate(path):
            taper = (.51,.90,1.)[min(i,len(path)-1-i,2)]
            rings.append([point((radius+d*width*taper)*cos(a),
                                (radius+d*width*taper)*sin(a)+dy,h*taper)
                          for d,h in ((-1,-.078),(-1,.03),(-.58,.088),(0,.105),
                                      (.58,.088),(1,.03),(1,-.078))])
        m.loft(slot,rings)

    for slot,y0,y1,width in ((HONEY,.21,3.185,3.19),(CLAY,-.401,-.09,3.55),
                             (TEAL,-1.16,-.87,2.52),(HONEY,-1.79,-1.62,1.31)):
        steps = 20 if y0>0 else 4
        rings = []
        for j in range(steps+1):
            t = j/steps
            y = y0+(y1-y0)*t
            w = sqrt(width*width-y*y) if y0>0 else width-.112*(2*t-1)**4
            height = .145-.058*(2*t-1)**8
            ring = [point(w*u,y,height-.063*u**10) for u in np.linspace(-1,1,13)]
            ring.extend(point(w*u,y,-.086) for u in np.linspace(1,-1,13))
            rings.append(ring)
        m.loft(slot,rings)


def _bed(m, roots, rng):
    """Traccia il letto poligonale e restituisci la quota reale sulle sue facce."""
    count,steps = 120,40
    dr,da = 17.56/steps,tau/count
    def level(x,y,r):
        gap = min((hypot(x-u,y-v)-s for u,v,s in roots),default=100.)
        bank = .34*exp(-((gap-.12)/.57)**2)-.28*exp(-((r-16.64)/.66)**2)
        lumps = (.15*sin(.7*x+.39*y)+.084*cos(1.38*y-.57*x)
                 +.123*sin(1.69*x-1.42*y)+.063*sin(5.11*y+3.4*x))
        return 32.8-.00095*r*r+bank+lumps+rng.uniform(-.082,.082)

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


def _mix(m, roots):
    rng = Random(77480)
    rand = rng.uniform
    height = _bed(m,roots,rng)
    occupied = {}

    def place(radius):
        for trial in range(24):
            a = tau*rng.random()
            r = sqrt(rng.random())*(17.18-radius)
            x,y = r*cos(a),r*sin(a)
            if any(hypot(x-u,y-v)<s+radius for u,v,s in roots):
                continue
            ix,iy = int(10+x/2),int(10+y/2)
            cells = ((i,j) for i in range(ix-1,ix+2) for j in range(iy-1,iy+2))
            if any(hypot(x-u,y-v)<radius+s for key in cells for u,v,s in occupied.get(key,())):
                continue
            occupied.setdefault((ix,iy),[]).append((x,y,radius))
            return x,y
        return None

    # Trucioli di corteccia con fenditura lungo vena e bordi strappati.
    for _ in range(68):
        length = rand(.38,.93)
        pos = place(length*1.07)
        if not pos:
            continue
        x,y = pos
        az = tau*rng.random()
        broad = rand(.26,.55)
        tilt = rand(-.13,.14)
        path = []
        ground = height(x,y)
        for t in (-1.,-.34,.34,1.):
            section = []
            for v,h in ((-.79,-.56),(.80,-.56),(1,.06),(.62,.31),(.28,.35),
                        (.13,.21),(-.14,.37),(-.81,.20),(-1,.03)):
                u = length*(t+t**4*rand(-.08,.04))
                w = length*broad*(1-.38*t**4)*(v+.084*cos(4*t))
                section.append((x+u*cos(az)-w*sin(az),y+u*sin(az)+w*cos(az),
                                ground+length*(h+tilt*t+rand(-.033,.033))))
            path.append(section)
        m.loft(BARK,path,False)

    # Pomice, lapilli, carbone, granelli di terra chiara e scura.
    choices = (PERLITE,PERLITE,PERLITE,PEAT,PEAT,EARTH,EARTH,BARK,STRAW)
    for total,lo,hi in ((231,.33,.64),(391,.18,.33),(726,.067,.18)):
        for _ in range(total):
            size = rand(lo,hi)
            pos = place(size)
            if not pos:
                continue
            x,y = pos
            z = height(x,y)
            slot = rng.choice(choices)
            n = rng.choice((5,6,7))
            width,turn = rand(.64,1.),rand(0,tau)
            thick = size*rand(.49,1.06)
            outline = []
            for j in range(n):
                a = tau*(j+rand(-.16,.16))/n
                r = size*rand(.73,1.)
                s,t = r*cos(a),width*r*sin(a)
                outline.append((s*cos(turn)-t*sin(turn),s*sin(turn)+t*cos(turn),rand(-.12,.15)))
            m.loft(slot,[[(x+u*scale,y+v*scale,z+h+dz*thick) for u,v,dz in outline]
                         for scale,h in ((.33,-size*.64-.045),(1,.21*thick),(.51,.83*thick))],
                   smooth=slot==EARTH)

    # I riccioli seguono le asperità, rientrando sotto la terra ad ambo i capi.
    for _ in range(72):
        az = tau*rng.random()
        length = rand(1.06,2.44)
        width,bow = rand(.018,.038),rand(-.23,.26)
        for trial in range(16):
            turn = tau*rng.random()
            r = sqrt(rng.random())*(17.02-length*.53)
            x,y = r*cos(turn),r*sin(turn)
            if all(hypot(x-u,y-v)>s+length*.54 for u,v,s in roots):
                break
        else:
            continue
        path = []
        for j in range(7):
            t = j/6
            s,u = (t-.5)*length,bow*sin(t*pi)+.031*sin(9*t)
            xx,yy = x+s*cos(az)-u*sin(az),y+s*sin(az)+u*cos(az)
            z = height(xx,yy)+.104*sin(pi*t)-.145*(2*t-1)**4
            path.append((xx,yy,z,width*(.61+.39*sin(pi*t))))
        m.tube(rng.choice((STRAW,STRAW,BARK)),path,5)


def pot(m, roots):
    unwrap = []
    _ceramic(m,unwrap)
    for i in range(3):
        _dawn(m,-pi/2+i*tau/3)
    _mix(m,roots)
    m.collision((0,0,17.5),(31,31,35))
    return unwrap


def glaze_atlas(folder):
    """Campioni per la Laurentii. Ossido di ferro, smalti e miscela asciutta."""
    from superfici import field, write

    swatches = {
        TEAL: ((.008,.114,.124),.279), IVORY: ((.732,.58,.395),.425),
        CLAY: ((.422,.107,.041),.545), HONEY: ((.753,.337,.059),.338),
        EARTH: ((.082,.041,.019),.702), BARK: ((.206,.073,.028),.615),
        PEAT: ((.029,.021,.015),.71), STRAW: ((.346,.189,.081),.646),
        PERLITE: ((.616,.562,.462),.665),
    }
    buffers = np.zeros((5,2048,2048),dtype=np.float32)
    for i,(name,(x,y,w,h)) in enumerate(FINISH.items()):
        u,v,noise = field(w,h,7710+i)
        tint,rough = swatches[name]
        grain = noise(w,h)
        if name in (IVORY,TEAL,CLAY,HONEY):
            streak = noise(139,13)+.29*noise(363,22)
            spots = noise(w//4,h//3)+.19*grain
            iron = np.clip((spots-1.68)*1.99,0,1)
            halo = np.clip((spots-1.38)*1.36,0,1)
            pit = np.clip((noise(w//2,h//2)-1.78)*1.8,0,1)
            wheel = np.sin(52*tau*v+.51*noise(4,21)+.16*streak)
            wheel += .43*np.sin(87*tau*v+.31*noise(6,23))
            flux = .64*noise(23,11)+.34*streak+.23*noise(66,63)
            light = 1+.028*grain+.016*wheel-.714*iron-.189*halo-.246*pit
            light += (.154 if name==TEAL else .051)*flux
            rgb = [c*np.maximum(.04,light) for c in tint]
            rgb[0] += .047*halo
            if name==TEAL:
                pool = np.clip(.46*flux+.29*noise(241,19)-.05,0,1)
                rgb[1] += .048*pool
                rgb[2] += .021*pool
            relief = .113*wheel+.082*flux-.34*iron-.242*pit+.047*grain
            rough += .048*flux+.095*iron+.028*grain+.064*pit
            if name==CLAY:
                # La vaschetta trattiene un velo di smalto trasparente.
                # Il piede a vista termina a 8,2 cm di sviluppo UV.
                distance = (v*h-10)*54/(h-20)
                glaze = np.clip((distance-8.94)*3.2,0,1)*np.clip((14.61-distance)*3.,0,1)
                rough -= .23*glaze
                relief *= 1-.56*glaze
                rgb[1] *= 1-.17*glaze
                rgb[2] *= 1-.24*glaze
        else:
            grit = noise(w//2,h//2)
            cells = noise(w//7,h//7)
            pores = np.exp(-((cells+.23*grit)/.21)**2)
            light = 1+.217*cells+.138*grit+.107*grain-.37*pores
            rough += .029*grit
            relief = .876*cells+.503*grit+.26*grain-.64*pores
            if name in (BARK,STRAW):
                splits = noise(28,154)+.46*noise(81,239)
                light += .26*splits
                relief += .61*splits
            if name==PERLITE:
                pits = np.clip((grit+.35*cells-1.05)*1.64,0,1)
                light = .975+.073*grain+.12*cells-.305*pits
                relief = relief*.53-.55*pits
            rgb = [c*np.clip(light,.11,1.56) for c in tint]
            if name==EARTH:
                sand = np.clip((.46*grain+grit-1.58)*1.35,0,1)
                for channel,c in zip(rgb,(.314,.204,.128)):
                    channel += c*sand
                relief += .36*sand
        value = np.clip(128/255+(rough-.48)/.55,0,1)
        buffers[:,y:y+h,x:x+w] = np.stack((*rgb,relief,value))
    write(folder,"GresSansevieria",buffers[:3],buffers[3],buffers[4],wrap=False)
