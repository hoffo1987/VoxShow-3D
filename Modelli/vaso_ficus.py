"""Gres scanalato e substrato per il ficus. Quote in centimetri, fronte verso −Y."""
from math import cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np

from vaso import BARK, CLAY, EARTH, FINISH, HONEY, IVORY, PEAT, PERLITE, STRAW, TEAL, _turn


FLUTES = 36
SECTIONS = 7*FLUTES


def _shoulder(a, z):
    # La fascia e il piccolo tramonto devono avere la stessa eccentricità.
    return 19.06-.009*(z-27.5)**2+.048*cos(3*a+.07*z)+.024*sin(7*a-.18*z)


def _reed(a, z):
    t = (z-4.8)/19.5
    blend = min(1., max(0., t*7.), max(0., (1.-t)*7.))
    blend = blend*blend*(3.-2.*blend)
    phase = FLUTES*a+.17*sin(5*a)+.24*sin(2*a+.13*z)
    groove = (.5+.5*cos(phase))**1.3
    return (16.52+2.45*t+.83*sin(pi*t)+.042*sin(3*a+.11*z)
            + blend*(.205-.485*groove))


def _vessel(m, unwrap):
    # Reggipiatto in pasta rossa. La piccola gola sul bordo trattiene lo smalto.
    _turn(m, unwrap, 128, (
        (.21, 12.32, CLAY), (.17, 12.65, CLAY), (.06, 12.92, CLAY),
        (0, 13.14, CLAY), (0, 14.29, CLAY), (.06, 14.52, CLAY),
        (.26, 14.64, CLAY), (.34, 15.26, TEAL), (.50, 16.83, TEAL),
        (.77, 17.68, TEAL), (1.14, 18.06, TEAL), (1.85, 18.42, TEAL),
        (2.12, 18.64, TEAL), (2.32, 18.70, TEAL), (2.55, 18.66, TEAL),
        (2.67, 18.76, TEAL), (2.81, 18.98, HONEY), (2.97, 19.03, HONEY),
        (3.15, 18.99, TEAL), (3.27, 18.87, TEAL), (3.33, 18.67, TEAL),
        (3.30, 18.46, TEAL), (3.19, 18.28, TEAL), (2.96, 18.16, TEAL),
        (2.27, 17.83, TEAL), (1.88, 17.49, TEAL), (1.62, 16.93, TEAL),
        (1.51, 16.19, TEAL), (1.49, 15.27, TEAL),
    ), 117/tau)

    # La pasta resta nuda sull'anello che poggia sul sottovaso. I raccordi
    # di ogni costa rientrano nella parete prima della fascia color avorio.
    foot = [
        (2.01, 1.25, CLAY), (2.02, 11.96, CLAY), (1.93, 12.51, CLAY),
        (1.66, 12.87, CLAY), (1.49, 13.16, CLAY), (1.49, 14.13, CLAY),
        (1.58, 14.35, CLAY), (1.85, 14.49, CLAY), (3.40, 14.61, CLAY),
        (3.59, 14.75, CLAY), (3.71, 15.13, TEAL), (3.78, 15.55, TEAL),
        (3.94, 15.94, TEAL), (4.22, 16.25, TEAL), (4.57, 16.45, TEAL),
    ]
    body = [(z, _reed, TEAL) for z in (4.8, 5.36, 6.14, 6.77, 7.59, 9.16, 11.5,
                                        14.6, 17.68, 20.49, 21.60, 22.20, 23., 23.8, 24.3)]
    rim = [
        (24.47, 19.01, TEAL), (24.59, 18.98, TEAL), (24.76, 18.85, TEAL),
        (24.90, 18.87, HONEY), (24.99, 19.03, HONEY), (25.13, 19.06, IVORY),
        (25.28, _shoulder, IVORY), (26.45, _shoulder, IVORY), (27.79, _shoulder, IVORY),
        (29.35, _shoulder, IVORY), (30.48, _shoulder, IVORY), (30.69, 18.94, IVORY),
        (30.82, 18.82, IVORY), (30.97, 18.85, IVORY), (31.08, 18.94, IVORY),
        (31.78, 18.93, TEAL), (32.19, 18.89, TEAL), (32.66, 18.87, TEAL),
        (33.09, 18.91, TEAL), (33.64, 19.15, TEAL), (34.13, 19.42, TEAL),
        (34.57, 19.51, TEAL), (35.02, 19.45, TEAL), (35.43, 19.24, TEAL),
        (35.76, 18.95, TEAL), (35.93, 18.64, HONEY), (36.0, 18.43, HONEY),
        (36.03, 18.19, IVORY), (35.97, 17.9, IVORY), (35.81, 17.61, IVORY),
        (35.53, 17.41, IVORY), (35.14, 17.30, TEAL), (34.58, 17.28, TEAL),
        (33.28, 17.35, TEAL), (32.21, 17.44, CLAY), (30.10, 17.46, CLAY),
    ]
    # La parete continua dentro il vaso fino al foro di drenaggio. Suddividere
    # lo sviluppo UV in corrispondenza delle porzioni nascoste dal terreno.
    inside = [(24.4, 17.34, CLAY), (13.5, 16.52, CLAY), (6.2, 15.10, CLAY),
              (4.62, 14.49, CLAY), (4.04, 13.42, CLAY), (3.61, 11.42, CLAY),
              (3.53, 1.65, CLAY), (3.42, 1.18, CLAY), (3.16, 1.06, CLAY),
              (2.34, 1.05, CLAY), (2.10, 1.11, CLAY)]
    profile = foot+body+rim+inside
    rings = []
    for z, size, slot in profile:
        ring = []
        for j in range(SECTIONS):
            a = tau*j/SECTIONS
            r = size(a, z) if callable(size) else size
            # Piccoli ondeggiamenti alla tornitura, mai sulla faccia di appoggio.
            dz = .057*sin(3*a+z*.03)+.022*cos(7*a) if z >= 4 else 0
            ring.append((r*cos(a),r*sin(a),z+dz))
        rings.append(ring)
    start = len(m.faces)
    m.loft(CLAY, rings, closed=True)
    for j, (_, _, slot) in enumerate(profile):
        a = start+j*SECTIONS
        m.surface[a:a+SECTIONS] = [(slot, True)]*SECTIONS
    lip = len(foot+body+rim)-1
    rings.append(rings[0])
    for low, high in ((0, 7),(7, lip),(lip, len(profile))):
        unwrap.append((start+low*SECTIONS, rings[low:high+1], 117/tau))


def _sun(m, bearing):
    """Sole al tramonto con due riflessi affusolati, smalto colato a basso rilievo."""
    def point(x, y, depth):
        a = bearing+x/19.04
        z = y+27.05
        r = _shoulder(a, z)+depth
        return (r*cos(a), r*sin(a), z)

    # La sezione è sul piano radiale. La linea d'orizzonte separa il disco
    # arancio dal riflesso dorato. Ogni bordo riceve un piccolo smusso.
    for low, high, width, slot in ((.17, 2.46, 2.49, CLAY),
                                   (-.23, .008, 3.63, HONEY),
                                   (-.74, -.47, 2.10, HONEY),
                                   (-1.12, -.958, 1.23, HONEY)):
        steps = 18 if low>0 else 4
        rings = []
        for j in range(steps+1):
            t = j/steps
            y = low+(high-low)*t
            w = sqrt(width*width-y*y) if low>0 else width*(1-.056*(t*2-1)**2)
            ridge = .149-.063*(2*t-1)**8
            ring = [point(w*u, y, ridge-.068*u**10) for u in np.linspace(-1,1,13)]
            ring.extend(point(w*u, y, -.07) for u in np.linspace(1,-1,13))
            rings.append(ring)
        m.loft(slot,rings)
    # Arco sottile che si chiude alle due estremità.
    rings = []
    for j in range(49):
        a = .16+(pi-.32)*j/48
        width = .035+.045*sin(pi*j/48)**.38
        rings.append([point((2.97+d*width)*cos(a), (2.97+d*width)*sin(a), h)
                      for d,h in ((-1,-.068),(-1,.035),(-.6,.089),(0,.100),
                                  (.6,.089),(1,.035),(1,-.068))])
    m.loft(HONEY,rings)

def _soil(m, roots):
    rng = Random(76031)
    rand = rng.uniform

    def gap(x,y):
        return min(hypot(x-u,y-v)-r for u,v,r in roots)

    def level(x,y):
        d = gap(x,y)
        r = hypot(x,y)
        # Il terriccio si alza intorno al colletto e si ritira lungo il gres.
        bank = .34*exp(-((d-.04)/.50)**2)+.17*exp(-((d-1.42)/.73)**2)
        bank -= .37*exp(-((r-16.42)/.68)**2)
        lumps = (.15*sin(.77*x+.63*y)+.13*cos(1.34*y-.41*x)
                 +.094*sin(2.31*x-1.57*y)+.061*sin(4.02*y+2.32*x))
        return 32.81-.0017*r*r+bank+lumps+.14*sin(.48*x-.44*y)

    count = 120
    rings = [[(17.59*cos(i*tau/count),17.59*sin(i*tau/count),29.9) for i in range(count)]]
    for j in range(39,0,-1):
        ring = []
        for i in range(count):
            angle = tau*(i+.22*(j%2))/count
            r = 17.59*j/39
            x,y = r*cos(angle),r*sin(angle)
            ring.append((x, y, level(x,y)+rand(-.061,.061) if j>1 else 32.8))
        rings.append(ring)
    m.loft(EARTH,rings)

    def place(radius):
        for _ in range(8):
            a = tau*rng.random()
            r = sqrt(rng.random())*(17.14-radius*1.24)
            x,y = r*cos(a),r*sin(a)
            if gap(x,y) > radius:
                return x,y,level(x,y)
        return None

    # Torba bruna, carbone e perlite. Ogni grumo è semisepolto e sfaccettato.
    for slot,total,lo,hi in ((EARTH,328,.13,.72),(PEAT,222,.18,.66),
                             (PERLITE,189,.13,.43),(BARK,146,.12,.43)):
        for _ in range(total):
            size = lo+(hi-lo)*rng.random()**1.52
            pos = place(size)
            if not pos:
                continue
            x,y,z = pos
            n = rng.choice((5,6,7))
            width, turn = rand(.58,1), rand(0,tau)
            height = size*rand(.52,1.08)
            outline = []
            for j in range(n):
                a = tau*(j+rand(-.19,.19))/n
                r = size*rand(.71,1.19)
                s,t = r*cos(a),width*r*sin(a)
                outline.append((s*cos(turn)-t*sin(turn),s*sin(turn)+t*cos(turn),rand(-.14,.20)))
            m.loft(slot,[[(x+u*scale,y+v*scale,z+h+dz*height) for u,v,dz in outline]
                         for scale,h in ((.56,-max(height,.42)),(1,.22*height),(.53,.71*height))],
                   smooth=slot==EARTH)

    # Le scaglie di pino hanno la fenditura lungo vena e una scheggiatura di testa.
    for _ in range(108):
        length = rand(.54,1.52)
        pos = place(length)
        if not pos:
            continue
        x,y,z = pos
        az = tau*rng.random()
        broad = rand(.28,.65)
        tilt = rand(-.15,.17)
        path = []
        for j in range(4):
            t = j/1.5-1
            section = []
            for v,h in ((-.79,-.67),(.80,-.67),(1,.06),(.65,.31),(.28,.35),
                        (.13,.21),(-.14,.37),(-.81,.20),(-1,.03)):
                u = length*(t+t**4*rand(-.13,.14))
                w = length*broad*(1-.38*t**4)*(v+.084*cos(4*t))
                section.append((x+u*cos(az)-w*sin(az),y+u*sin(az)+w*cos(az),
                                z+length*(h+tilt*t+rand(-.037,.037))))
            path.append(section)
        m.loft(rng.choice((BARK,BARK,BARK,PEAT)),path,False)

    # Sottili riccioli di fibra tra le zolle. Le punte rientrano sotto la superficie.
    for _ in range(110):
        length = rand(1.02,3.54)
        pos = place(length*.54)
        if not pos:
            continue
        x,y,_ = pos
        az = tau*rng.random()
        width, bow = rand(.019,.046), rand(-.34,.38)
        path = []
        for j in range(8):
            t = j/7
            s, u = (t-.5)*length,bow*sin(t*pi)+.046*sin(10*t)
            xx, yy = x+s*cos(az)-u*sin(az),y+s*sin(az)+u*cos(az)
            z = level(xx,yy)+.14*sin(pi*t)-.36*(2*t-1)**4
            path.append((xx,yy,z,width*(.62+.38*sin(pi*t))))
        m.tube(rng.choice((STRAW,STRAW,BARK)),path,5)


def pot(m, roots):
    unwrap = []
    _vessel(m,unwrap)
    for i in range(3):
        _sun(m,-pi/2+i*tau/3)
    _soil(m,roots)
    m.collision((0,0,17.5),(31,31,35))
    return unwrap


def glaze_atlas(folder):
    """Smaltature e miscela da rinvaso del ficus. Nessuna scrittura sul gres condiviso."""
    from superfici import field, write

    swatches = {
        TEAL: ((.008,.099,.108),.258), IVORY: ((.727,.567,.380),.392),
        CLAY: ((.382,.095,.037),.56), HONEY: ((.708,.306,.069),.288),
        EARTH: ((.071,.029,.012),.708), BARK: ((.214,.078,.032),.629),
        PEAT: ((.024,.013,.008),.735), STRAW: ((.405,.185,.053),.669),
        PERLITE: ((.641,.564,.424),.683),
    }
    buffers = np.zeros((5,2048,2048),dtype=np.float32)
    for i,(name,(x,y,w,h)) in enumerate(FINISH.items()):
        u,v,noise = field(w,h,7600+i)
        tint,rough = swatches[name]
        grain = noise(w,h)
        if name in (IVORY,TEAL,CLAY,HONEY):
            # Le variazioni d'intensità dello smalto seguono le scanalature
            # e si interrompono sui piccoli crateri dell'ossido di ferro.
            angle = tau*(w*u-10)/(w-20)
            streak = noise(117,11)+.34*noise(363,22)
            spots = noise(w//4,h//3)+.26*grain
            iron = np.clip((spots-1.79)*1.64,0,1)
            halo = np.clip((spots-1.35)*1.07,0,1)
            pit = np.clip((noise(w//2,h//2)-1.81)*1.8,0,1)
            wheel = np.sin(49*tau*v+.58*noise(4,26)+.23*streak)
            flux = .68*noise(30,8)+.53*streak+.26*noise(59,63)
            light = 1+.024*grain+.018*wheel-.78*iron-.135*halo-.23*pit
            light += (.142 if name==TEAL else .043)*flux
            if name==TEAL:
                trough = (.5+.5*np.cos(FLUTES*angle+.17*np.sin(5*angle)
                                     +.24*np.sin(2*angle+v*6.8)))**1.36
                light -= .21*(trough-.42)
            rgb = [c*np.maximum(.04,light) for c in tint]
            if name==TEAL:
                pool = np.clip(.36*flux+.28*noise(251,21)-.05,0,1)
                rgb[0] += .029*pool
                rgb[1] += .042*pool
                rgb[2] += .016*pool
            relief = .116*wheel+.081*flux-.41*iron-.245*pit+.043*grain
            rough += .053*flux+.146*iron+.028*grain+.067*pit
        else:
            grit = noise(w//2,h//2)
            cells = noise(w//7,h//7)
            pores = np.exp(-((cells+.23*grit)/.21)**2)
            wet = np.clip(.39+.38*noise(15,14)-.215*cells,0,1)
            light = .98+.216*cells+.119*grit+.094*grain-.37*pores-.212*wet
            rough += .042*grit-.101*wet
            relief = .914*cells+.561*grit+.19*grain-.76*pores
            if name in (BARK,STRAW):
                splits = noise(28,157)+.55*noise(78,241)
                light += .26*splits
                relief += .64*splits
            if name==PERLITE:
                light = .95+.061*grain+.135*cells-.12*pores
                relief *= .56
            rgb = [c*np.clip(light,.11,1.56) for c in tint]
        value = np.clip(128/255+(rough-.48)/.55,0,1)
        buffers[:,y:y+h,x:x+w] = np.stack((*rgb,relief,value))
    write(folder,"GresFicus",buffers[:3],buffers[3],buffers[4],wrap=False)
