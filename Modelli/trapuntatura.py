"""Fodera del pannello, trapuntatura a canali, profilo cucito e mostrina."""

from math import cos, sin, exp, pi, dist

from cassetta_acustica import FABRIC, FELT, TWILL, THREAD, plate


PITCH = 4.74
LOW, HIGH = 6.52,85.72
HALF = 3*PITCH


def profile(x,h):
    """Le gole tendono la lana. La travetta comprime ogni costa ai due capi."""
    edge = abs(x)
    body = min(max(0,(h-.476)/2.781),max(0,(92.92-h)/2.486),1.)
    body = 1-(1-body)**3
    radial = abs(cos(pi*x/PITCH))
    swell = .889*(1-radial**4)+.213*(1-radial)
    pull = exp(-((h-LOW)/.589)**2)+exp(-((h-HIGH)/.589)**2)
    if edge<HALF+.001:
        shrink = 1-.842*pull
        y = -2.143-swell*shrink*(1+.123*sin(pi*h/92.87))+.117*pull
        # I piccoli richiami diagonali nascono ai capi della travetta e si
        # spengono prima della parte piana. La stoffa resta continua sotto il filo.
        for peak in (LOW,HIGH):
            t = abs(peak-h)
            if t<5.4:
                y += .068*sin(3.783*x+t*2.347+.08*h)*exp(-t*.694)
    else:
        y = -2.378+.235*exp(-((edge-HALF)/.796)**2)
        y += .184*exp(-((edge-27.379)/.261)**2)
        y += .071*exp(-((edge-26.9)/.144)**2)
        y += .027*cos(1.411*x+h*.228)
        if edge>28.56:
            y += 1.71*((edge-28.56)/.962)**2
    # Pressione del telaio sui bordi superiore e inferiore.
    y += .028*sin(2.77*x+.511*h)*exp(-min(h,93-h)/2.7)
    return y*body-.539*(1-body)


def skin(m):
    # La sezione torna sul lato interno per lasciare la fodera cava.
    half = [PITCH*j/12 for j in range(37)]
    half.extend((14.51,14.843,15.46,18.3,22.64,25.95,26.687,26.922,27.15,
                 27.393,27.57,27.81,28.234,28.464,28.731,28.904,29.073,29.223,
                 29.336,29.401,29.456))
    outline = [-x for x in half[:0:-1]]+half
    rings = []
    heights = [.499,.633,.919,1.262,1.707,2.411,3.257,4.412,
               12.243,17.386,23.671,32.01,40.22,47.614,56.011,68.346,77.722,
               88.162,89.173,90.019,90.984,91.637,92.153,92.492,92.707,92.804]
    for z in (LOW,HIGH):
        heights.extend(z+t for t in (-1.677,-1.101,-.741,-.484,-.268,-.138,0,.138,.268,.484,.741,1.101,1.677))
    for h in sorted(heights):
        border = 1.231*exp(-((h-.499)/1.07)**2)+1.104*exp(-((92.804-h)/1.177)**2)
        row = [(x-border*(x/29.456)**7,profile(x,h),h) for x in outline]
        row += [(29.399-border,.593,h),(29.309-border,.869,h),
                (28.943-border,.914,h),(28.666-border,.801,h),(28.644-border,.16,h)]
        row += [(x*.934,-.154-1.566*min(1,(h-.498)/1.862,(92.805-h)/1.743),h)
                for x in (29.014,27.098,24,0,-24,-27.098,-29.014)]
        row += [(-28.644+border,.16,h),(-28.666+border,.801,h),
                (-28.943+border,.914,h),(-29.309+border,.869,h),(-29.399+border,.593,h)]
        rings.append(row)
    # Sviluppo della stoffa per lunghezza effettiva nella sezione mediana.
    center = rings[len(rings)//2]
    u = [0.]
    for p,q in zip(center,center[1:]+center[:1]):
        u.append(u[-1]+dist(p,q))
    m.cover = len(m.faces),[v/24 for v in u],[row[0][2]/24 for row in rings]
    m.loft(FABRIC,rings)


def sewing(m):
    def stroke(slot,x,h,length,r):
        # Due capi infossati nella piega e tratto centrale teso.
        y = profile(x,h)
        m.tube(slot,[(x,y+1.6*r,h-length*.5,r*.66),(x,y-r*.53,h-length*.35,r),
                     (x,y-r*.53,h+length*.35,r),(x,y+1.6*r,h+length*.5,r*.66)],5)
    for sign in (-1,1):
        for x,r,slot in ((28.134,.136,TWILL),(26.92,.057,FELT)):
            cord = [(x*sign,profile(x,h)+r*.26,h,r) for h in
                    (2.641,3.566,6.52,12.243,17.386,23.671,32.01,40.22,
                     47.614,56.011,68.346,77.722,85.72,89.173,90.741)]
            for k in range(1,7):
                a = k*pi/12
                u = x-1.11*(1-cos(a))
                for n,h in ((0,2.641-.581*sin(a)),(1,90.741+.584*sin(a))):
                    v = (u*sign,profile(u,h)+r*.52,h,r)
                    if n:
                        cord.append(v)
                    else:
                        cord.insert(0,v)
            for n in (0,-1):
                u,y,h,w = cord[n]
                cord[n] = (u,y+r*1.35,h,w)
            m.tube(slot,cord,8)
        for k in range(144):
            stroke(THREAD,sign*27.393,3.126+.605*k,.538,.048)
    for column in range(-3,4):
        x = PITCH*column
        for k in range(121):
            z = 3.714+.706*k
            if min(abs(z-LOW),abs(z-HIGH))>.882:
                stroke(FELT,x,z,.647,.035)
    for end,z in enumerate((LOW,HIGH)):
        for i in range(-3,3):
            x = PITCH*(i+.5)
            # Punti ravvicinati inclinati nella travetta che ferma la costa.
            path = []
            for j in range(17):
                u = x+1.796*(j/8-1)
                path.append((u,profile(u,z)-.014 if 0<j<16 else profile(u,z)+.137,z,.083))
            m.tube(FELT,path,7)
            for j in range(15):
                a = x+(j-7)*.208
                b = profile(a,z)
                m.tube(TWILL,[(a-.066,b+.057,z-.089,.037),
                              (a-.038,b-.092,z-.049,.047),
                              (a+.047,b-.092,z+.049,.047),
                              (a+.092,b+.057,z+.089,.037)],5)
    # Piccolo nastro ripiegato sul bordo della fodera.
    plate(m,TWILL,24.803,-2.433,3.397,5.86,1.672,.236,.163,.087)
    m.label(24.866,-2.575,3.398,5.381,1.441,0)
    for sign in (-1,1):
        for j in range(5):
            x,h = 24.886+sign*2.48,2.934+j*.229
            m.rod(THREAD,(x,-2.625,h),(x,-2.625,h+.143),.032,5)
