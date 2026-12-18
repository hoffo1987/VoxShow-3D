"""Sartoria della poltrona da regia. Tutte le quote sono espresse in cm."""

from bisect import bisect_right
from math import cos, exp, pi, sin, sqrt, tau

from mathutils import Vector

from regia import DARK, GOLD, WOOD

LEATHER = "MI_PelleSedia"
TRIM = "MI_BordoSedia"
THREAD = "MI_FiloSedia"
CHANNELS = (-12.8,-4.21,4.21,12.8)


def seam(m,points,normal,*,loop=False,pitch=.613,r=.041):
    """I punti seguono l'ascissa curvilinea. Le due estremità rientrano nella pelle."""
    line = [Vector(v) for v in points]
    if loop:
        line.append(line[0])
    dist = [0.]
    for a,b in zip(line,line[1:]):
        dist.append(dist[-1]+(b-a).length)
    count = max(1,round(dist[-1]/pitch))
    step = dist[-1]/count
    for i in range(count):
        stitch = []
        for phase,height in ((.086,-1.23),(.217,.23),(.566,.23),(.726,-1.23)):
            d = (i+phase)*step
            j = min(len(line)-2,bisect_right(dist,d)-1)
            t = (d-dist[j])/(dist[j+1]-dist[j])
            p = line[j]*(1-t)+line[j+1]*t
            n = normal(p) if callable(normal) else normal
            v = p+Vector(n).normalized()*(r*height)
            stitch.append((*v,r))
        m.tube(THREAD,stitch,5)


def welt(m,curve,radius,slot=TRIM):
    points = [Vector(p) for p in curve]
    rings = []
    for i,p in enumerate(points):
        tangent = (points[(i+1)%len(points)]-points[i-1]).normalized()
        axis = Vector((0,0,1)) if abs(tangent.z)<.87 else Vector((0,1,0))
        u = tangent.cross(axis).normalized()
        v = tangent.cross(u)
        rings.append([p+radius*(u*cos(tau*j/10)+v*sin(tau*j/10)) for j in range(10)])
    m.loft(slot,rings,closed=True)


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def outline(a):
    x,y = cos(a),sin(a)
    k = (abs(x)**3.62+abs(y)**3.62)**(-1/3.62)
    return x*k*(1-.088*max(y*k,0)),y*k


def press(x,y):
    # La sponda anteriore scende dolcemente dietro le ginocchia.
    return -.853*max(-y/24.4,0)**4-.16*max(y/24.4,0)**3


def seat(m):
    def shell(w,d,h):
        return [(w*x,d*y,h+press(w*x,d*y)) for x,y in plan[::4]]
    plan = [outline(j*tau/512) for j in range(512)]
    m.loft(DARK,[shell(*args) for args in (
        (19.8,19.5,39.3),(21.89,21.612,39.467),(22.91,22.608,39.756),(23.234,22.89,40.174),
        (23.436,23.063,40.746),(23.248,22.86,40.832))])
    m.loft(WOOD,[shell(*args) for args in (
        (22.946,22.685,39.892),(23.574,23.174,40.394),(23.955,23.487,41.02),
        (23.967,23.518,41.304),(23.74,23.32,41.491))])
    m.loft(GOLD,[shell(23.842,23.404,40.763),shell(23.961,23.498,40.912),
                 shell(23.98,23.53,41.021)])
    # Le pieghe corte del risvolto si attenuano prima del piano di seduta.
    def edge(w,d,h):
        ring = []
        for j,(u,v) in enumerate(plan):
            a = tau*j/len(plan)
            weight = exp(-((h-45.97)/1.713)**2)
            roll = .326+.66*(sin(4*a+.66)**4)
            fold = weight*roll*(.054*sin(46*a+.463*h+1.6*sin(8*a))
                                +.033*sin(79*a-.353*h+1.073*sin(14*a)))
            x,y = u*(w+fold),v*(d+fold)
            ring.append((x,y,h+press(x,y)+.291*fold))
        return ring
    rings = [edge(*section) for section in (
        (22.586,22.24,40.942),(23.867,23.438,41.166),(24.342,23.956,41.47),
        (24.705,24.237,42.074),(24.881,24.437,42.808),(24.899,24.499,43.306),
        (24.845,24.446,43.542),(24.899,24.487,43.731),(24.921,24.483,44.162),
        (24.873,24.425,44.804),(24.759,24.321,45.533),(24.561,24.094,46.139),
        (24.245,23.846,46.743),(23.833,23.408,47.182),(23.441,23.005,47.577),
        (22.899,22.484,47.937),(22.231,21.854,48.25),(21.413,21.039,48.464))]
    # L'impronta naturale è più profonda sotto il bacino. Piccole tensioni
    # diagonali salgono dal bordo e seguono la curvatura dei fianchi.
    for j in range(79,0,-1):
        t = j/80
        ring = []
        for u,v in plan:
            x,y = u*21.413*t,v*21.039*t
            sag = -.809*exp(-((x/12.449)**2+((y-3.68)/12.012)**2))
            rim = .16*exp(-((t-.815)/.131)**2)
            load = exp(-((abs(x)-16.489)/3.213)**2)*exp(-((y-4.684)/13.541)**2)
            # Le increspature si raccolgono in pochi punti fra bordo e conca.
            phase = y+.447*sin(.452*y+.179*x)
            gather = .23+.74*sin(.311*y+.293*x)**4
            ripple = load*gather*(.065*sin(2.07*phase+.14*x+.218*abs(x))+
                                  .029*sin(3.177*y+.503*x))
            h = 48.716+press(x,y)-.292*t**11+sag+rim+ripple
            ring.append((x,y,h))
        rings.append(ring)
    m.loft(LEATHER,rings)
    # Il cappello al centro del sedile ha una ventola di triangoli esplicita.
    cap = m.faces.pop()
    m.surface.pop()
    index = len(m.vertices)
    m.vertices.append(Vector((0,0,48.716-.809*exp(-(3.68/12.012)**2))))
    for a,b in zip(cap,cap[1:]+cap[:1]):
        m.face((a,b,index),LEATHER,True)
    welt(m,[(x*1.003,y*1.003,z) for x,y,z in rings[6]],.146)
    seam(m,rings[8],lambda p:(p.x,p.y,1.117),loop=True,r=.037)
    seam(m,rings[13],lambda p:(p.x,p.y,20.72),loop=True,r=.046)
    seam(m,rings[14],lambda p:(p.x,p.y,27.04),loop=True,r=.039)


# Quota, semilarghezza, semispessore, distanza dall'asse del pistone.
PROFILE = (
    (52,9.21,.258,21.934),(52.327,13.348,1.716,21.495),
    (53.5,18,3.2,20.8),(57.5,20.3,4.1,19.9),(62.5,20.7,4.5,19.9),
    (69,21.8,4.45,22),(76,24.2,4.6,24.8),(82,24.5,4.55,26.35),
    (86,23.1,4,27.1),(89.1,19.4,3.05,27.5),(90.2,14.8,1.6,27.8),
    (90.534,10.18,.63,27.9),(90.6,6.86,.125,27.94))


def sample(t):
    i = min(len(PROFILE)-2,int(t))
    k = t-i
    return tuple(b+.5*k*((c-a)+k*((2*a-5*b+4*c-d)+k*(3*b-3*c+d-a)))
                 for a,b,c,d in zip(PROFILE[max(i-1,0)],PROFILE[i],PROFILE[i+1],
                                     PROFILE[min(len(PROFILE)-1,i+2)]))


def backing(profile,x):
    z,w,d,center = profile
    return center+d*max(0,1-abs(x/w)**3.59)**.346-.009*x*x


def front(profile,x):
    z,w,d,center = profile
    edge = abs(x)/w
    base = center-d*max(0,1-edge**3.61)**.323-.009*x*x
    taper = ease((z-52)/3.22)*ease((90.585-z)/3.289)*ease((1-edge)*5.528)
    # Quattro riprese cucite e rinforzo esterno dello schienale.
    dx = min(abs(abs(x)-4.21),abs(abs(x)-12.8))
    pull = .585*exp(-(dx/.71)**2)+.246*exp(-(dx/.266)**2)
    tension = .027*sin(z*2.412+x*.814)*exp(-(dx/1.82)**2)
    phase = z+.647*sin(.53*z+.18*x)
    weight = exp(-((edge-.814)/.119)**2)*(.25+.694*sin(.217*z+.082*x)**4)
    folds = .049*sin(2.08*phase+.87*abs(x)+.61*sin(.92*z))*weight
    roll = .534*exp(-((abs(x)-16.737)/2.917)**2)
    pad = .22*exp(-((z-62.97)/6.94)**2)
    return base+taper*(pull+tension+folds-roll-pad-.373)


def back(m):
    profiles = [sample(j/16) for j in range(193)]
    rings = []
    for p in profiles:
        z,w,_,_ = p
        xs = [-w*cos(pi*j/272) for j in range(272)]
        line = [(x,front(p,x),z) for x in xs]
        line.extend((x,backing(p,x),z) for x in (w*cos(pi*j/88) for j in range(88)))
        rings.append(line)
    first = len(m.faces)
    m.loft(LEATHER,rings)
    for j in range(len(rings)-1):
        for i in range(272,360):
            m.surface[first+j*360+i] = (TRIM,True)
    # Per evitare fili sospesi, ricavare le traiettorie direttamente dalle
    # sezioni triangolate del cuscino nei due lati di ciascuna cucitura.
    for groove in CHANNELS:
        for delta in (-.265,.265):
            x = groove+delta
            path = []
            for line in rings:
                if not 53.77<line[0][2]<88.697:
                    continue
                j = bisect_right([v[0] for v in line[:273]],x)
                a,b = line[j-1],line[j]
                y = a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
                path.append((x,y,line[0][2]))
            seam(m,path,(0,-1,0),pitch=.573,r=.036)
    for side in (-1,1):
        # Il guardolo scorre dalla base lombare alle spalle del sedile.
        path = [(side*w,center-.009*w*w,z,.164) for z,w,d,center in profiles]
        m.tube(TRIM,path,12)
        i = 23 if side<0 else 249
        seam(m,[line[i] for line in rings[12:-19]],(side*.681,-1,0),pitch=.602,r=.039)
    # Il bordino si chiude con due risvolti sui cappelli.
    for p in (profiles[0],profiles[-1]):
        z,w,d,center = p
        m.tube(TRIM,[(w*t,center-.009*(w*t)**2,z,.164) for t in (j/18 for j in range(-18,19))],12)
