"""Doghe in noce e ponte posteriore della sedia di regia."""

from math import cos, sin, tau

from regia import STEEL, DARK, RUBBER, GOLD, TEAL, WOOD
from selleria import backing, sample


def bolt(m,x,y,z,r,axis=(0,1,0)):
    def at(t):
        return tuple(v+n*t*r for v,n in zip((x,y,z),axis))
    m.tube(DARK,[(*at(h),w*r) for h,w in ((-.23,1.241),(.017,1.241),(.106,1.113))],24)
    m.tube(GOLD,[(*at(h),w*r) for h,w in ((.05,1.053),(.227,1.038),(.288,.94),(.313,.837))],28)
    m.rod(DARK,at(.291),at(.339),.521*r,6)
    m.rod(STEEL,at(.326),at(.344),.386*r,6)


def slats(m):
    # Undici doghe con svasatura sulle coste. Anche i due estremi seguono
    # l'arco della scocca e non si prolungano oltre la tappezzeria.
    for i in range(-5,6):
        sections = []
        bound = 1.834+.121*(i/5)**2
        upper = 9.109-.121*(i/5)**2
        for j in range(85):
            t = bound+(upper-bound)*j/84
            p = sample(t)
            z,w,d,center = p
            pitch = .1638*w
            half = pitch*.5-.062
            end = min(j,84-j)
            cap = (.273,.083,.013,0)[min(end,3)]
            section = []
            for side,u,v in ((1,.16,-.312),(1,0,-.132),(1,0,.181),(1,.042,.254),
                             (1,.117,.297),(1,.241,.326),(0,0,.34),
                             (-1,.241,.326),(-1,.117,.297),(-1,.042,.254),
                             (-1,0,.181),(-1,0,-.132),(-1,.16,-.312)):
                x = i*pitch+side*(half-u-cap*.391)
                y = backing(p,x)+v-cap
                section.append((x,y,z))
            sections.append(section)
        m.loft(WOOD,sections)
        if i in (-4,0,4):
            for t in (3.,7.313):
                p = sample(t)
                x = i*.1638*p[1]
                y = backing(p,x)
                bolt(m,x,y+.312,p[0],.422)
    # Listello laterale sul bordo dell'ultima doga.
    for side in (-1,1):
        path = []
        for j in range(82):
            p = sample(2.07+j*6.817/81)
            x = side*.897*p[1]
            path.append((x,backing(p,x)+.209,p[0],.063))
        m.tube(GOLD,path,8)


def bridge(m):
    profile = ((5.69,16.477,36.98,1.944),(5.712,18.061,36.897,1.961),
               (5.825,21.184,36.968,1.946),(5.97,23.789,37.607,1.871),
               (6.053,25.454,38.93,1.807),(6.084,26.262,40.794,1.776),
               (6.139,26.513,43.8,1.732),(6.187,26.348,47.917,1.687),
               (6.292,26.167,51.439,1.623),(6.523,25.982,54.44,1.603),
               (6.92,25.821,58.693,1.484),(6.92,25.993,60.665,1.436),
               (6.92,26.749,63.229,1.384),(6.92,28.164,66.982,1.32),
               (6.92,29.784,70.991,1.271),(6.92,31.291,75.199,1.235),
               (6.92,32.176,78.19,1.167),(6.92,32.23,79.18,1.204),
               (6.92,32.107,79.821,1.331),(6.92,31.587,80.297,1.394),
               (6.92,30.523,80.448,1.455),(6.92,29.353,80.452,1.356))
    for sign in (-1,1):
        # Profilati ovali con gola in ottone lungo il fianco esterno.
        start = len(m.vertices)
        m.tube(DARK,[(sign*x,y,z,r) for x,y,z,r in profile],24)
        for i,v in enumerate(m.vertices[start:]):
            x = sign*profile[i//24][0]
            v.x = x+1.228*(v.x-x)
        m.tube(GOLD,[(sign*(x+1.219*r),y,z,.093) for x,y,z,r in profile[2:-2]],8)
        x = sign*6.92
        for z,y,stop in ((59.9,25.919,23.205),(79.8,32.259,29.264)):
            m.tube(RUBBER,[(x,v,z,r) for v,r in (
                (stop,1.795),(stop+.841,1.813),(stop+1.192,1.679),(y,1.604))],32)
            m.tube(DARK,[(x,v,z,r) for v,r in (
                (y-.981,1.728),(y+1.121,1.727),(y+1.338,1.561))],32)
            bolt(m,x,y+1.331,z,.978)
        # Boccolo di regolazione e rosetta con scanalature radiali.
        y,z = 26.457,45.728
        for slot,u,r in ((RUBBER,7.143,2.437),(DARK,7.689,2.331),
                         (GOLD,7.881,2.113),(TEAL,8.118,1.944)):
            m.rod(slot,(sign*5.36,y,z),(sign*u,y,z),r,32)
        bolt(m,sign*8.116,y,z,1.163,(sign,0,0))
        for i in range(18):
            a = i*tau/18
            key = GOLD if i%6==0 else DARK
            m.rod(key,(sign*8.117,y+1.71*sin(a),z+1.71*cos(a)),
                  (sign*8.157,y+1.71*sin(a),z+1.71*cos(a)),.068,6)
    m.box(DARK,(0,26.381,49.895),(12.787,2.684,4.569),1.103,.783,5)
    # Battuta centrale che chiude il retro dell'innesto dei braccioli.
    m.box(DARK,(0,22.672,50.013),(8.417,7.327,2.823),1.21,.629,5)
    m.box(DARK,(0,27.773,65.6),(14.311,2.421,6.037),.751,.483,5,(-20,0,0))
    m.box(GOLD,(0,28.928,65.18),(11.908,.471,4.773),.198,.161,3,(-20,0,0))
    m.box(TEAL,(0,29.151,65.101),(11.583,.277,4.466),.122,.086,3,(-20,0,0))
    for i,h in enumerate((.9,1.61,2.69,1.29,2.71,1.92,.86)):
        m.box(GOLD,((i-3)*.84,29.323,65.039),(.446,.224,h),.108,.06,3,(-20,0,0))
    for sign in (-1,1):
        bolt(m,sign*4.597,29.284,65.049,.326)
