"""Terracotta della Chamaedorea, in centimetri. Il motivo principale guarda verso −Y."""
from math import atan2, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import numpy as np

from vaso import BARK, CLAY, EARTH, FINISH, HONEY, IVORY, PEAT, PERLITE, STRAW, TEAL, _turn


FLUTES = 24


def _cone(a,z):
    t = (z-5.3)/20.3
    r = 13.46+4.78*t+.29*sin(pi*t)
    # La costa si allarga nella parte alta. Il dorso è più largo e dolce
    # rispetto all'incavo, con i due estremi rientrati nella pasta.
    phase = FLUTES*(a+pi/2)+.066*sin(5*a+.07*z)
    fold = (.5-.5*cos(phase))**1.62
    weight = min(1.,t*7,(1.-t)*7)
    weight *= weight*(3.-2.*weight)
    return r+weight*(.27-(.45+.23*t)*fold)+.036*cos(3*a+.16*z)


def _band(a,z):
    return 18.81+.043*(z-27.46)+.039*sin(3*a+.15*z)+.026*cos(6*a-.08*z)


def _profile():
    # Le anse sul fondo e il foro sono parte della parete, senza chiusure sovrapposte.
    foot = [
        (2.03,1.31,CLAY), (2.03,9.82,CLAY), (1.92,10.43,CLAY),
        (1.66,10.79,CLAY), (1.40,10.98,CLAY), (1.34,11.17,CLAY),
        (1.34,12.34,CLAY), (1.43,12.55,CLAY), (1.64,12.67,CLAY),
        (3.45,12.81,CLAY), (3.64,12.93,TEAL), (3.88,13.21,TEAL),
        (4.11,13.36,TEAL), (4.37,13.43,TEAL), (4.62,13.39,TEAL),
        (4.89,13.32,TEAL), (5.08,13.36,TEAL),
    ]
    curve = [(z,_cone,TEAL) for z in (5.3,5.72,6.26,6.93,7.77,8.36,10.4,
                                         13.5,17.1,20.33,22.58,23.21,24.,24.67,25.22,25.6)]
    collar = [
        (25.78,18.31,TEAL), (25.92,18.46,TEAL), (26.11,18.69,TEAL),
        (26.32,18.82,TEAL), (26.54,18.84,TEAL), (26.71,18.79,TEAL),
        (26.88,18.67,TEAL), (27.06,18.66,TEAL), (27.27,18.77,TEAL),
        (27.46,_band,TEAL), (28.85,_band,TEAL), (30.26,_band,TEAL),
        (31.77,_band,TEAL), (32.20,_band,TEAL), (32.41,19.01,TEAL),
        (32.59,18.94,TEAL), (32.76,18.93,TEAL), (32.92,19.02,TEAL),
        (33.09,19.10,TEAL), (33.36,19.12,TEAL), (34.17,19.15,TEAL),
        (34.42,19.23,TEAL), (34.67,19.50,TEAL), (34.88,19.59,TEAL),
        (35.17,19.58,TEAL), (35.46,19.43,TEAL), (35.71,19.12,TEAL),
        (35.87,18.76,TEAL), (35.93,18.37,TEAL), (35.87,18.02,TEAL),
        (35.72,17.72,TEAL), (35.43,17.52,TEAL), (35.04,17.43,TEAL),
        (33.64,17.39,TEAL), (32.57,17.35,TEAL), (31.19,17.25,CLAY),
    ]
    inner = [
        (26.12,16.91,CLAY), (21.34,15.92,CLAY), (14.33,14.23,CLAY),
        (7.41,12.31,CLAY), (5.33,11.78,CLAY), (4.28,10.68,CLAY),
        (3.84,9.41,CLAY), (3.63,1.84,CLAY), (3.48,1.31,CLAY),
        (3.31,1.17,CLAY), (2.34,1.17,CLAY),
    ]
    return foot+curve+collar+inner,9,len(foot+curve+collar)-1


def _ceramic(m,unwrap):
    # Sottovaso a tesa con un solco sottile sotto il risvolto.
    _turn(m,unwrap,112,(
        (.18,10.47,CLAY), (.14,11.09,CLAY), (.03,11.31,CLAY),
        (0,11.54,CLAY), (0,13.07,CLAY), (.07,13.34,CLAY),
        (.28,13.48,CLAY), (.40,14.52,TEAL), (.59,15.22,TEAL),
        (.87,15.81,TEAL), (1.57,16.54,TEAL), (2.37,17.07,TEAL),
        (2.54,17.10,TEAL), (2.70,17.08,TEAL), (2.86,17.19,TEAL),
        (3.02,17.46,TEAL), (3.27,17.59,TEAL), (3.48,17.55,TEAL),
        (3.64,17.37,TEAL), (3.67,17.08,TEAL), (3.54,16.76,TEAL),
        (3.17,16.41,TEAL), (2.37,15.79,TEAL), (1.64,14.89,TEAL),
        (1.39,14.05,TEAL), (1.34,13.37,TEAL),
    ),117/tau)
    profile,start,end = _profile()
    rings = []
    n = 7*FLUTES
    for z,size,_ in profile:
        ring = []
        for j in range(n):
            a = tau*j/n
            r = size(a,z) if callable(size) else size
            dz = .047*sin(3*a+.044*z)+.022*cos(7*a+.05*z) if z>4 else 0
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


def _pearl(m,slot,a,r,z,size,thick,tall):
    # Perla modellata nella stessa pasta dell'orlo, parzialmente affondata.
    rings = []
    for h in (-.94,-.68,0.,.68,.94):
        ring = []
        scale = sqrt(1-h*h)
        for j in range(9):
            b = tau*j/9
            x,y = r+thick*scale*cos(b),size*scale*sin(b)
            ring.append((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z+tall*h))
        rings.append(ring)
    m.loft(slot,rings)


def _frond(m,bearing):
    """Una fronda di barbottina con tre piccoli fiori di ocra, senza iscrizioni."""
    def point(x,z,depth):
        a = bearing+x/18.92
        r = _band(a,z)+depth
        return r*cos(a),r*sin(a),z

    def trace(path,count,stem=False):
        rings = []
        for i in range(count+1):
            t = i/count
            x,z = path(t)
            dx,dz = np.subtract(path(t+.01),path(t-.01))
            size = hypot(dx,dz)
            nx,nz = -dz/size,dx/size
            if stem:
                width,lift = .117-.093*t,.118-.042*t
            else:
                width = .023+.185*sin(pi*t)**.83
                lift = .043+.127*sin(pi*t)**.75
            rings.append([point(x+s*nx*width,z+s*nz*width,d)
                          for s,d in ((1,-.089),(1,.021),(.55,lift*.76),(0,lift),
                                      (-.55,lift*.76),(-1,.021),(-1,-.089))])
        m.loft(IVORY,rings)

    def center(x):
        return 29.87+.116*x-.014*x*x
    trace(lambda t:(-5.87+11.72*t,center(-5.87+11.72*t)),25,True)
    for side in (-1,1):
        for i in range(7):
            x0 = -3.86+1.15*i+.24*side
            reach = 1.15+.068*i
            height = (1.34-.064*i+.43*sin(pi*i/6))*(.82 if side>0 else 1.)
            def blade(t):
                x = x0+reach*(.54*t+.46*t*t)
                z = center(x)+side*(.205+height*(t+.148*sin(pi*t)))
                return x,z
            trace(blade,7)
    for x,z,d in ((-5.82,29.52,.244),(-5.22,29.98,.295),(-5.86,30.39,.175)):
        a = bearing+x/18.92
        _pearl(m,HONEY,a,_band(a,z),z,d,d*.59,d)

def _bed(m, roots, rng):
    """Traccia il letto poligonale e restituisci la quota reale sulle sue facce."""
    count,steps = 120,40
    dr,da = 17.51/steps,tau/count
    def level(x,y,r):
        gap = min((hypot(x-u,y-v)-s for u,v,s in roots),default=100.)
        bank = .39*exp(-((gap-.09)/.68)**2)-.23*exp(-((r-16.7)/.85)**2)
        lumps = (.167*sin(.57*x-.39*y)+.105*cos(1.56*y+.73*x)
                 +.094*sin(2.19*x+1.37*y)+.051*sin(3.21*y-2.67*x))
        return 32.8-.00087*r*r+bank+lumps+rng.uniform(-.082,.082)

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
    rng = Random(79174)
    rand = rng.uniform
    height = _bed(m,roots,rng)
    occupied = {}

    def place(radius):
        for trial in range(24):
            a = tau*rng.random()
            r = sqrt(rng.random())*(17.1-radius)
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
    for _ in range(39):
        length = rand(.36,.86)
        pos = place(length*1.14)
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

    # Zolle di torba, grani di perlite e granelli di terra fra le fibre.
    choices = (PERLITE,PERLITE,PEAT,PEAT,EARTH,EARTH,EARTH,BARK,STRAW)
    for total,lo,hi in ((172,.36,.83),(307,.16,.36),(343,.081,.16)):
        for _ in range(total):
            size = rand(lo,hi)
            pos = place(size)
            if not pos:
                continue
            x,y = pos
            z = height(x,y)
            slot = rng.choice(choices if size<.43 else (PEAT,PEAT,EARTH,EARTH,EARTH))
            n = rng.choice((5,6,7))
            width,turn = rand(.52,1.),rand(0,tau)
            thick = size*rand(.44,.94)
            outline = []
            for j in range(n):
                a = tau*(j+rand(-.16,.16))/n
                r = size*rand(.73,1.)
                s,t = r*cos(a),width*r*sin(a)
                outline.append((s*cos(turn)-t*sin(turn),s*sin(turn)+t*cos(turn),rand(-.12,.15)))
            m.loft(slot,[[(x+u*scale,y+v*scale,z+h+dz*thick) for u,v,dz in outline]
                         for scale,h in ((.33,-size*.64-.045),(1,.21*thick),(.51,.83*thick))],
                   smooth=slot in (EARTH,PEAT))

    # I riccioli seguono le asperità, rientrando sotto la terra ad ambo i capi.
    for _ in range(110):
        az = tau*rng.random()
        length = rand(.85,3.27)
        width,bow = rand(.018,.042),rand(-.35,.49)
        for trial in range(16):
            turn = tau*rng.random()
            r = sqrt(rng.random())*(17.02-length*.53)
            x,y = r*cos(turn),r*sin(turn)
            if all(hypot(x-u,y-v)>s+length*.56+.12 for u,v,s in roots):
                break
        else:
            continue
        path = []
        for j in range(7):
            t = j/6
            s,u = (t-.5)*length,bow*sin(t*pi)+.063*sin(9*t)
            xx,yy = x+s*cos(az)-u*sin(az),y+s*sin(az)+u*cos(az)
            z = height(xx,yy)+.143*sin(pi*t)-.281*(2*t-1)**4
            path.append((xx,yy,z,width*(.61+.39*sin(pi*t))))
        m.tube(rng.choice((STRAW,STRAW,BARK)),path,5)


def pot(m,roots):
    unwrap = []
    _ceramic(m,unwrap)
    # Il filetto di perle ha piccoli scarti di pressione e di posizione.
    for j in range(60):
        a = tau*j/60
        z = 33.743+.039*sin(3*a+1.54)+.023*cos(7*a+1.69)
        _pearl(m,TEAL,a,19.103,z,.682+.017*cos(13*a),.448+.019*sin(21*a),.531)
    for a in (-pi/2,pi/2):
        _frond(m,a)
    _mix(m,roots)
    m.collision((0,0,17.5),(31,31,35))
    return unwrap


def _clay(u,v,noise):
    """Albicocca toscano, granelli chiari nella pasta e sali concentrati al piede."""
    profile,start,end = _profile()
    path = [(r(0.,z) if callable(r) else r,z) for z,r,_ in profile[start:end+1]]
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    z = np.interp((v*448-10)*54/428,length,np.asarray(path)[:,1]).astype('f')
    a = tau*(2048*u[:1]-10)/2028
    phase = FLUTES*(a+pi/2)+.066*np.sin(5*a+.07*z)
    lines = (.5-.5*np.cos(phase))**1.62
    fluted = np.clip((z-5.3)*.51,0,1)*np.clip((25.6-z)*.51,0,1)
    sand = noise(2048,448)
    mineral = noise(876,264)+.21*sand
    fired = noise(39,14)+.51*noise(107,31)
    pits = np.clip((mineral-1.67)*1.62,0,1)
    flecks = np.clip((-mineral-1.64)*1.8,0,1)
    clay = noise(96,57)+.46*noise(317,146)
    rings = np.sin(47*tau*v+.51*noise(8,26))+.46*np.sin(106*tau*v+.89*noise(8,43))
    porous = .043*sand+.051*clay+.043*fired+.014*rings
    light = .984+porous-.56*pits+.19*flecks+.163*fluted*(.44-lines)
    # L'acqua risale a chiazze sopra la base e lascia depositi opachi.
    bloom = np.exp(-((z-5.69+.38*clay+.63*fired)/1.07)**2)
    bloom += .27*np.exp(-((z-26.68+.21*clay)/.61)**2)
    bloom += .29*np.exp(-((z-35.62+.14*clay)/.54)**2)
    salt = np.clip(.44+.37*noise(28,16)+.28*clay+.16*sand,0,1)
    salt = np.clip((.7*bloom+.18*np.maximum(0.,fired-1))*salt,0,.68)
    tint = (.538,.211,.119)
    rgb = [(1-salt)*c*np.maximum(.09,light)+h*salt
           for c,h in zip(tint,(.761,.618,.474))]
    relief = .08*rings+.11*clay+.092*sand-.32*pits+.181*flecks+.24*salt
    rough = .585+.049*fired+.024*sand+.054*salt+.029*clay
    return rgb,relief,rough


def glaze_atlas(folder):
    """Atlante dedicato alla palma. Tutti i colori sono lineari."""
    from superfici import field,write

    swatches = {
        IVORY: ((.747,.434,.247),.53), CLAY: ((.324,.102,.056),.61),
        HONEY: ((.816,.361,.073),.342), EARTH: ((.057,.026,.012),.664),
        BARK: ((.162,.056,.021),.657), PEAT: ((.027,.013,.008),.715),
        STRAW: ((.371,.173,.057),.65), PERLITE: ((.659,.608,.483),.713),
    }
    buffers = np.zeros((5,2048,2048),dtype=np.float32)
    for i,(name,(x,y,w,h)) in enumerate(FINISH.items()):
        u,v,noise = field(w,h,7920+i)
        if name==TEAL:
            rgb,relief,rough = _clay(u,v,noise)
        else:
            tint,rough = swatches[name]
            grain = noise(w,h)
            patches = noise(38,28)
            grit = noise(w//2,h//2)
            cells = noise(w//8,h//8)
            if name in (IVORY,HONEY,CLAY):
                spots = np.clip((.23*grain+grit-1.72)*1.74,0,1)
                light = 1+.067*patches+.038*cells+.042*grain-.47*spots
                rgb = [c*np.maximum(.04,light) for c in tint]
                rough += .031*patches+.017*grain+.094*spots
                relief = .059*cells+.071*grain-.24*spots
            else:
                cavities = np.exp(-((cells+.22*grit)/.21)**2)
                light = .98+.278*cells+.143*grit+.146*grain-.43*cavities
                rough += .038*grit-.042*patches
                relief = 1.046*cells+.473*grit+.22*grain-.82*cavities
                if name in (BARK,STRAW,PEAT):
                    threads = noise(24,145)+.74*noise(47,218)
                    cracks = np.clip((threads-1.2)*1.51,0,1)
                    light += .229*patches-.46*cracks+.089*threads
                    relief += .57*threads-.74*cracks
                if name==PERLITE:
                    pits = np.clip((grit+.24*cells-1.04)*1.66,0,1)
                    light = .931+.061*grain+.114*cells-.308*pits
                    relief = relief*.53-.55*pits
                rgb = [c*np.clip(light,.11,1.58) for c in tint]
                if name==EARTH:
                    sand = np.clip((.51*grain+grit-1.86)*1.41,0,1)
                    for channel,c in zip(rgb,(.359,.226,.134)):
                        channel += c*sand
                    relief += .336*sand
        value = np.clip(128/255+(rough-.48)/.55,0,1)
        buffers[:,y:y+h,x:x+w] = np.stack((*rgb,relief,value))
    write(folder,"GresPalma",buffers[:3],buffers[3],buffers[4],wrap=False)
