"""Monstera deliciosa. Lamina cordata con fori passanti e lobi di età diverse.

Le due coordinate seguono la venatura. Una parte dalla costa e corre verso
l'orlo, l'altra procede dall'articolazione verso l'apice. Misure in cm.
"""

from math import cos, exp, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np


FIELDS = {
    "jade": (0, 0, 1024, 1024), "moss": (1024, 0, 1024, 1024),
    "back": (0, 1024, 832, 1024), "lime": (832, 1024, 768, 1024),
    "stalk": (1600, 1024, 192, 1024), "stem": (1792, 1024, 128, 864),
    "scar": (1792, 1888, 128, 160),
    "root": (1920, 1024, 128, 1024),
}
# Le principali raccolgono la rete minuta al centro di ogni lobo.
CUTS = (0., .083, .176, .28, .40, .537, .684, .84, 1.)
MID = tuple((a+b)*.5 for a, b in zip(CUTS, CUTS[1:]))
UP = np.array((0., 0., 1.))


def paint(kind, u, v, noise):
    """Fibre lungo il tralcio, sughero sulle radici e cuticola cerosa sul lembo."""
    if kind in ("stem","stalk","root","scar"):
        grain = noise(112,142)
        dots = noise(122,503)
        patch = noise(13,35)
        thread = noise(77,8)
        phase = tau*u+.052*np.sin(tau*v+5*u)
        silk = .38*np.sin(8*phase)+.42*np.sin(17*phase+2*v)+.19*np.sin(42*phase)
        silk += .38*thread+.18*dots
        if kind in ("root","scar"):
            worn = np.maximum(0.,noise(4,98)+.16*dots)
            pores = np.clip((grain+.47*dots-1.64)*1.62,0,1)
            ring = np.sin(6*v+patch*.12)
            light = .81+.17*silk+.09*grain+.21*patch+.065*dots
            wear = np.clip(.088+.093*patch+.128*worn,0,.62)
            if kind=="scar":
                light *= .91+.39*ring
                wear += .12
            rgb = [np.maximum(.002,b*light+wear*w+.05*pores) for b,w in
                   zip((.124,.059,.022),(.29,.194,.083))]
            relief = .55*worn+.229*silk+.15*grain+.067*dots-.21*pores
            return rgb,relief,np.clip(.606+.036*silk+.04*patch,.4,.72)
        knuckle = np.exp(-((v-.915)/.079)**2) if kind=="stalk" else .13
        seam = np.exp(-((u-.51)/.027)**2)
        bleached = np.clip(.16*patch+.07*grain+.24*(1-v)+.37*knuckle,0,.85)
        speck = np.clip((grain+.45*dots-1.6)*1.34,.0,1)
        if kind=="stem":
            bleached += .11*speck
        light = .78+.11*silk+.067*patch-.064*np.sin(phase*3)+.038*dots
        pleat = np.sin(177*v+.71*silk+2*phase)*knuckle
        light += .167*pleat-.147*seam
        rgb = [(b*(1-bleached)+g*bleached)*light+.025*speck
               for b,g in zip((.043,.134,.038),(.241,.341,.074))]
        return rgb,.43*silk+.46*pleat-.54*seam+.04*dots,np.clip(.45+.027*grain+.03*silk,.27,.68)

    base,rib,gloss = {
        "jade": ((.012,.094,.038),(.179,.338,.106),.391),
        "moss": ((.036,.161,.046),(.276,.394,.071),.418),
        "lime": ((.172,.427,.052),(.436,.609,.147),.406),
        "back": ((.077,.203,.096),(.274,.364,.133),.517),
    }[kind]
    d=abs(2*u-1.)
    speck=noise(487,739)
    field=noise(7,12)
    stain=noise(26,41)
    cells=noise(122,176)
    veins=noise(41,81)
    warp=v+.0024*stain*d+.006*np.sin(13*v+3*d)*d
    primary, channel=np.zeros_like(v),np.zeros_like(v)
    for t in MID:
        width=.0052*(1-.59*d)*(1-.23*t)
        primary+=np.exp(-((warp-t)/width)**2)
        channel+=np.exp(-((warp-t)/(width*3.92))**2)
    costa=np.exp(-(d/(.012+.022*(1-v)**3))**2)
    trench=np.exp(-((d-.029)/.015)**2)
    # File sottili di nervature terziarie che si biforcano fra le principali.
    line=(v-.028*d+.023*d*d)*92+.35*field+.104*veins+.049*cells
    thread=np.exp(-(np.sin(pi*line)/.24)**2)
    net=np.exp(-(np.sin(pi*(51*u+13*v+.57*field+.093*veins+.13*cells))/.32)**2)
    micro=.51*thread+.19*net+.21*cells
    edge=np.exp(-((1-d)/.012)**2)
    spots=np.clip((cells+.58*speck-2.03)*.9,0,1)
    dry=np.clip((v**61+.53*d**13+.1*stain+.61*spots-.67)*2.1,0.,1.)
    dry*={"jade":.28,"moss":.79,"lime":.018,"back":.35}[kind]
    sheen=.896+.072*field+.055*micro+.036*stain+.016*speck+.09*np.sin(4*v)
    sheen+=.064*np.tanh((u-.5)*16)-.151*channel-.127*trench
    mask=np.clip(.76*costa+.39*edge+.268*primary+.085*thread+.069*spots,0.,.94)
    rgb=[(b*sheen*(1-mask)+r*mask)*(1-dry)+ochre*dry
         for b,r,ochre in zip(base,rib,(.343,.138,.047))]
    relief=.038*speck+.286*micro-.17*edge+.55*primary-1.23*channel
    relief+=.92*costa-.49*trench-.34*dry+.097*veins
    rough=gloss+.015*cells+.027*field+.026*stain+.041*channel+.17*dry
    return rgb,relief*(-.79 if kind=="back" else 1.),np.clip(rough,.254,.71)


def _radial(angle):
    a = radians(angle)
    return np.array((cos(a), sin(a), 0.))


def _boundaries(rng, cuts, holes):
    """Due archi intorno alle asole e due labbra separate nei tagli esterni."""
    for i, t in enumerate(CUTS):
        a = .132+.012*sin(2.4*i)+rng.uniform(-.018,.018)
        b = .298+.021*cos(2.1*i)+rng.uniform(-.025,.023)
        c = max(b+.036,.433+.048*sin(2.7*i)+rng.uniform(-.023,.023))
        wave = rng.uniform(-.010,.010) if i not in (0, len(CUTS)-1) else 0
        ap = rng.uniform(.009,.0225)*(1.+.27*t)
        slit = rng.uniform(.013,.022)+.006*t
        if cuts:
            grid = (0.,.033,.090,a,a+(b-a)*.044,a+(b-a)*.155,a+(b-a)*.318,(a+b)*.5,
                    b-(b-a)*.308,b-(b-a)*.144,b-(b-a)*.037,b,(b+c)*.5,c,c+.017,c+.078,
                    c+.139,.742,.822,.899,.964,1.)
        else:
            grid = (0.,.033,.09,.148,.22,.31,.405,.51,.622,.727,.82,.898,.953,.987,1.)
        lower,upper = [],[]
        for q in grid:
            center = t+wave*max(0.,q-.11)
            gap = 0.
            if i in holes and a<q<b:
                f = (q-a)/(b-a)
                gap = ap*sqrt(4*f*(1-f))*(1.24-.47*f)
                center += .003*sin(pi*f)*sin(1.7*i+wave*90)
            if i in cuts and q>c:
                f = (q-c)/(1-c)
                gap = slit*(.71*sqrt(f)+.32*f)
                center += .005*sin(f*pi)*cos(8*t+90*wave)
            lower.append((q,center-gap))
            upper.append((q,center+gap))
        yield lower,upper


def _inset(u,v,du,dv):
    return min(1.,max(0.,u+du)),min(1.,max(0.,v+dv))


def _unit(v):
    return v/np.linalg.norm(v)


def _blade(c, joint, angle, pitch, roll, length, width, group, age, seed):
    """La costa è nello spessore. Una finestra sul dorso riceve il ginocchio."""
    rng = Random(seed)
    radial = _radial(angle)
    tangent = radial*cos(radians(pitch))+UP*sin(radians(pitch))
    axis = _radial(angle+90)
    side = axis*cos(radians(roll)) + np.cross(tangent, axis)*sin(radians(roll))
    normal = np.cross(tangent,side)
    bend = rng.uniform(.084,.138)
    curl = rng.uniform(-.11,.105)
    phase = rng.uniform(0.,tau)
    field = "lime" if group==18 else ("moss","moss","jade","jade")[age]
    uv,back,vertices,boundary = {},{},{},{}
    port = {}
    apertures = 0

    def point(q,t,slot):
        key = (round(q,9),round(t,9))
        if key in vertices:
            return vertices[key]
        if slot:
            # Addolcire i quattro angoli del foro di innesto insieme al dorso.
            i,j=slot
            q*=sqrt(1-.42*((i-4)/2)**2)
            t=.036+(t-.036)*sqrt(1-.42*(j/2)**2)
        d = abs(q)
        # Il seno profondo e le spalle larghe si assottigliano in una punta
        # breve. Ogni lobo è convesso intorno alla sua venatura secondaria.
        w = .032-.028*t**7+1.19*(1-exp(-18*t))*(1-t)**.718
        x = w*q*(1+.035*q*sin(9*t+phase)+.008*sin(42*t+phase)*d**4)
        y = t+abs(x)*(-.787*exp(-5.43*t)+.45*t+.036*abs(x))*(1-exp(-9*d*d))
        vein = sum(exp(-((t-mid)/(.011+.012*mid))**2) for mid in MID)
        lift = bend*sin(pi*y)-.081*d**2.11*w+.069*abs(x)+curl*x*t
        lift += w*(.022*sin(38*t+phase+3*q)*d*d-.0127*vein*d)
        lift += .012*sin(68*t+phase)*w*d**5+.028*w*sin(14*t+phase+q*4)*d**2
        lift += .0028*sin(107*t+2*q+phase)*d**3*w
        if group==18:
            # Foglia che si sta dispiegando, più arrotolata su un lato.
            opening=.97+.32*q
            lift += w*d*d*opening*.30
            x *= 1-.20*d*d*opening
        rib = exp(-(abs(width*x)/(.13+.25*(1-t)))**2)
        pos = joint+length*(y*tangent+lift*normal)+width*x*side
        weight = min(1.,.51+.43*t+.11*d)
        thick = (.052-.021*t)*(1.-.24*d**8)
        up = c.vertex(tuple(pos+normal*(thick+.041*rib*(1-t))), group,weight,t,q)
        uv[up]=((q+1)*.5,t)
        if not (slot and 2<slot[0]<6 and abs(slot[1])<2):
            low = c.vertex(tuple(pos-normal*(thick+.244*rib*(1-t)**1.39*(1-exp(-t*10)))),group,weight,t,q)
            back[up]=low
            uv[low]=uv[up]
            if slot:
                port[slot]=low
        vertices[key]=up
        return up

    def triangle(i,j,k,skip):
        c.face((i,j,k),field,(uv[i],uv[j],uv[k]))
        if not skip:
            c.face((back[k],back[j],back[i]),"back",(uv[k],uv[j],uv[i]))
        for a,b in ((i,j),(j,k),(k,i)):
            if (b,a) in boundary:
                del boundary[b,a]
            else:
                boundary[a,b]=True

    for hand in (1,-1):
        split=([],[2,4,5],[1,2,3,4,5],[1,2,3,4,5,6])[age][:]
        if split and rng.random()<.57:
            split.remove(rng.choice((split[0],split[-1])))
        holes=[i for i in split if i<=5 and rng.random()<(0.,.12,.62,.97)[age]]
        apertures += len(holes)
        curves=list(_boundaries(rng,split,holes))
        for band,((_,lo),(hi,_)) in enumerate(zip(curves,curves[1:])):
            n = 8 if band==0 else (6 if age else 5)+(1 if band==7 else 0)
            # Meno rientro sulle lamine piccole per non invertire i triangoli
            # del fianco all'estremità del lobo.
            rounding=(.090 if age==3 else .074)+.014*sin(phase+2.7*band+hand)
            for i in range(n+1):
                f = .5-.5*cos(pi*i/n)
                if band==0:
                    f=(0,.008,.015,.024,.036,.048,.057,.068,CUTS[1])[i]/CUTS[1]
                row=[]
                for j,((x,y),(u,v)) in enumerate(zip(lo,hi)):
                    q=x+(u-x)*f
                    t=y+(v-y)*f
                    # Arrotondare i lobi conservando la saldatura prima del taglio.
                    inset=(exp(-f*6.4) if i<n and band in split else 0.)
                    inset+=(exp(-(1-f)*6.4) if i>0 and band+1 in split else 0.)
                    if q>.68:
                        q-=rounding*inset*((q-.68)/.32)**1.56
                    slot=(i,j*hand) if band==0 and 2<=i<=6 and j<=2 else None
                    row.append(point(hand*q,t,slot))
                if i:
                    for j in range(len(row)-1):
                        a,b,h,g = prev[j],row[j],row[j+1],prev[j+1]
                        if hand<0:
                            g,b = b,g
                        skip=band==0 and 3<=i<=6 and j<2
                        triangle(a,b,h,skip)
                        triangle(a,h,g,skip)
                prev=row

    for i,j in boundary:
        u,v = uv[i]
        s,t = uv[j]
        size=.003/sqrt((s-u)**2+(t-v)**2)
        du,dv=(t-v)*size,(u-s)*size
        c.face((j,i,back[i],back[j]),field,
               ((s,t),(u,v),_inset(u,v,du,dv),_inset(s,t,du,dv)),False)
    neck=([port[r,-2] for r in range(2,6)]+[port[6,j] for j in range(-2,2)]+
          [port[r,2] for r in range(6,2,-1)]+[port[2,j] for j in range(2,-2,-1)])
    return neck,normal,tangent,apertures


STEMS = (((-5.,2.8),148,90.,113), ((5.6,2.),26,86.,263), ((-.8,-5.7),269,96.,337))


def _stem(c,base,lean,height,phase):
    """Tralcio con i cuscinetti delle guaine e qualche cicatrice bruna."""
    origin = np.array((*base, 31.))
    if c is not None:
        c.root(*base, 1.68)

    def center(z):
        f = (z-31)/(height-31)
        return (origin+(z-31)*UP+f*(_radial(lean)*5)
                +_radial(phase)*sin(9*f)*.57+_radial(phase+90)*sin(6*f)*.36)

    if c is None:
        return center

    # Le cicatrici percorrono il nodo in rilievo sotto ciascuna guaina.
    parent=(113,263,337).index(phase)
    nodes=[36.5,40.5]+sorted(spec[1] for spec in LEAVES if spec[0]==parent)
    profile=[(30.42,1.,False),(32.4,1.08,False),(33.7,1.,False)]
    for z in nodes:
        for h,r,rim in ((-2.,1.,False),(-1.3,1.088,False),(-1.03,1.16,True),
                        (-.91,1.175,True),(-.78,1.136,True),(-.5,1.13,False),(.24,1.11,False)):
            profile.append((z+h,r,rim))
    profile.extend(((height-.24,.84,False),(height,.44,False)))
    last=None
    n=22
    for z,mult,rim in profile:
        radius=(1.61-.76*(z-31)/(height-31))*mult
        ring=[]
        for i in range(n):
            angle=tau*i/n
            a=angle+.13*sin(.16*z)
            x=radius*(1+.064*sin(3*a+z*.106)+.024*cos(5*angle+.41*z))
            h=.147*sin(angle+.291*z)+.045*sin(angle*3+.081*z)
            p=center(z)+x*np.array((cos(a),sin(a),0))+h*UP
            ring.append(c.vertex(tuple(p),0,0.))
        if last is None:
            c.face(ring[::-1],"stem",[(.5+.2*cos(tau*j/n),.10+.06*sin(tau*j/n)) for j in range(n)],False)
        else:
            field="scar" if rim and old_rim else "stem"
            lo,hi=(.1,.9) if field=="scar" else ((old_z/32)% .47,(old_z/32)% .47+(z-old_z)/44)
            for i in range(n):
                j=(i+1)%n
                a,b=i/n,(i+1)/n
                c.face((last[i],last[j],ring[j],ring[i]),field,((a,lo),(b,lo),(b,hi),(a,hi)))
        old_z,old_rim,last=z,rim,ring
    c.face(ring,"stem",[(.5+.2*cos(tau*j/n),.8+.06*sin(tau*j/n)) for j in range(n)],False)
    for z,az,distance in AIR_ROOTS[parent]:
        _root(c,center(z),z,az,distance)
    return center


AIR_ROOTS=(((55,194,12.7),(84,102,12.)),((55,76,12.4),(84,-27,12.3)),
           ((55,224,12.),(91,324,13.)))


def _root(c,p,z,az,distance):
    # Le radici avventizie escono di lato e deviano attorno al colletto
    # prima di entrare nella terra. La punta è sempre sotto la superficie.
    tip=_radial(az)*distance+30.55*UP
    out=_radial(az+12)
    path,radii=[],[]
    for j in range(40):
        v=(j/39)**1.39
        arch=4.82*(1-exp(-21*v))*(1-v)
        q=p*(1-v)+v*tip+arch*out+UP*(z-30.55)*v*(1-v)*.81
        q+=sin(3*pi*v)*_radial(az+85)*.73
        path.append(tuple(q))
        radii.append(.284+.227*(1-v)**3+.048*sin(37*v)+.023*sin(65*v))
    a,b=np.array(path[-2:])
    foot=b+(a-b)*(32.8-b[2])/(a[2]-b[2])
    c.root(foot[0],foot[1],.53)
    c.tube("root",path,radii,0,0.,12)


def _petiole(c,origin,neck,normal,tangent,group,length):
    """Il picciolo si inserisce nella finestra del dorso con un anello condiviso."""
    aperture = np.array([tuple(c.model.vertices[i]) for i in neck])
    end=aperture.mean(axis=0)
    out=_unit((end-origin)*np.array((1.,1.,0.)))
    start=origin+.18*out
    direction=_unit(normal+.16*tangent)
    reach=np.linalg.norm(end-start)
    ctrl=start+UP*(end[2]-start[2])*.48+out*min(reach*.23,6.6)
    approach=end-direction*min(reach*.26,8.6)
    # Il ginocchio porta pieghe sottili fra il tratto scanalato e la costa.
    fractions=[j*.74/17 for j in range(18)]+[.74+.26*j/21 for j in range(1,21)]
    path=[(1-x)**3*start+3*x*(1-x)**2*ctrl+3*x*x*(1-x)*approach+x**3*end
          for x in fractions+[1.]]
    r=.30+.0127*length
    n=len(neck)
    last=neck
    axis=aperture[0]-end
    for j in reversed(range(len(fractions))):
        x=fractions[j]
        v=fractions[j+1] if j+1<len(fractions) else 1.
        z=_unit(path[j+1]-path[max(j-1,0)])
        axis=_unit(axis-z*np.dot(z,axis))
        y=np.cross(z,axis)
        elbow=exp(-((x-.91)/.075)**2)
        radius=r*(1.14-.54*x+.28*elbow+.34*exp(-(x/.12)**2))
        ring=[]
        for i in range(n):
            angle=tau*i/n
            pleat=.051*cos(177*x+.46*sin(angle*3))
            thick=radius*(1.+elbow*pleat+.054*cos(3*angle)-.098*exp(-((angle-pi)*3)**2))
            cross=thick*(axis*cos(angle)+y*sin(angle))
            # Raccordo progressivo dal cilindro alla sezione ovale sotto la costa.
            mix=exp(-((1-x)/.037)**2)
            p=path[j]+cross*(1-mix)+(aperture[i]-end)*mix
            weight=.51*max(0,(x-.118)/.882)**1.62
            ring.append(c.vertex(tuple(p),group,weight))
        for i in range(n):
            k=(i+1)%n
            a,b=i/n,(i+1)/n
            c.face((ring[i],ring[k],last[k],last[i]),"stalk",((a,x),(b,x),(b,v),(a,v)))
        last=ring
    c.face(last[::-1],"stalk",[(.5+.2*cos(tau*i/n),.10+.06*sin(tau*i/n))
                               for i in range(n)],False)


def leaf(c,origin,group,spec):
    _,_,direction,r,h,angle,pitch,roll,length,width,age=spec
    joint=r*_radial(direction)+h*UP
    neck,normal,tangent,count=_blade(c,joint,angle,pitch,roll,length,width,group,age,75100+group)
    _petiole(c,origin,neck,normal,tangent,group,length)
    return count


# Tralcio, nodo Z, azimut, distanza e quota del ginocchio, orientamento,
# caduta, rotazione, lunghezza dalla costa, semilarghezza, maturità.
LEAVES = (
    (0,  45, 165, 32, 63, 168,-47, 12, 17,  8, 0),
    (2, 47, 212, 24, 68, 208,-43, -7, 18,  8, 0),
    (2, 52, 276, 32, 69, 294,-36, 15, 20,  9, 1),
    (1, 45, 342, 32, 60, 352,-54, -9, 17,  8, 0),
    (1, 50,  45, 28, 69,  47,-57,  8, 19,  9, 0),
    (0,  51, 104, 29, 75, 110,-39,-15, 18,  8, 1),
    (0,  58, 182, 29, 84, 183,-31, -7, 24, 11, 1),
    (2, 60, 250, 28, 91, 242,-50, 12, 26, 13, 2),
    (1, 59, 310, 29, 90, 318,-41,-15, 25, 12, 2),
    (1, 68,  20, 27, 91,  21,-40,  7, 26, 13, 2),
    (1, 74,  75, 29, 98,  86,-44,-18, 24, 12, 1),
    (0,  68, 130, 27, 96, 128,-41, 16, 29, 14, 2),
    (0,  77, 198, 24,114, 222,-44,-18, 32, 15, 3),
    (1, 85, 357, 19,114, 337,-48, 15, 34, 16, 3),
    (1, 79,  74, 23,128,  75,-42, 6, 33, 16, 2),
    (0,  89, 140, 16,131, 135,-31, 14, 36, 17, 3),
    (2, 83, 276, 20,127, 263,-55,  7, 36, 18, 3),
    (2, 95,  11,  6,140,  42, 34, 40, 22,  9, 0),
)

def grow(c):
    centers=[_stem(c,*spec) for spec in STEMS]
    for group,spec in enumerate(LEAVES,1):
        parent,z=spec[:2]
        origin=centers[parent](z)
        leaf(c,origin,group,spec)
