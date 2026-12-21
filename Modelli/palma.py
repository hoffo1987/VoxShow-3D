"""Chamaedorea elegans da interni. Quattro esemplari nello stesso vaso.
Misure e riferimenti fotografici in docs/arte/079-palma.md.
"""

from math import cos, exp, pi, radians, sin, tau
from random import Random

import numpy as np


# Una fogliolina per striscia, dall'inserzione sulla rachide alla punta.
FIELDS = {
    "jade": (0, 0, 320, 2048), "emerald": (320, 0, 320, 2048),
    "young": (640, 0, 288, 2048), "old": (928, 0, 288, 2048),
    "back": (1216, 0, 320, 2048), "stem": (1536, 0, 256, 1056), "spear": (1536,1056,256,448),
    "spine": (1792, 0, 256, 1504), "sheath": (1536, 1504, 288, 544),
    "scar": (1824, 1504, 224, 288), "flower": (1824, 1792, 224, 256),
}
LEAVES = {
    "jade":    ((.023, .142, .045), .382),
    "emerald": ((.014, .099, .045), .363),
    "young":   ((.119, .296, .042), .392),
    "old":     ((.066, .137, .027), .485),
    "back":    ((.086, .209, .083), .534),
}


def paint(kind, u, v, noise):
    """Cuticola satinata, fasci di fibre sul dorso e pori sulla canna."""
    dust=noise(181,437)
    clouds=noise(5,14)
    specks=noise(101,163)
    mottling=noise(25,63)
    if kind in LEAVES:
        base,gloss=LEAVES[kind]
        side=2*u-1
        d=abs(side)
        # I fasci laterali convergono all'apice. La nervatura centrale
        # descrive un rilievo gialloverde continuo sulle due pagine.
        drift=.016*noise(4,17)+.004*noise(12,31)
        f=d*(.87+.185*np.sin(pi*v))+.01*clouds+drift*d
        f+=.014*np.tanh(side*34.)
        keel=np.exp(-(d/(.025+.027*(1-v)))**2)
        crease=np.exp(-((d-.062)/.021)**2)
        main=np.exp(-(np.sin(pi*(3.28*f+.114))/.17)**2)
        hair=np.exp(-(np.sin(pi*(21*f+.17*noise(17,9)))/.29)**2)
        channels=np.sin(tau*(7.4*f+.032*noise(8,38)))
        thread=noise(81,11)
        edge=np.exp(-((1-d)/.022)**2)
        # Segni di secchezza alle estremità delle sole fronde anziane.
        wear=np.clip((v-.989+.012*noise(11,14)+.016*d)*82,0,1)
        wear+=np.clip((d-.995+.011*mottling+.009*dust)*39,0,1)*.52
        wear*=dict(old=.92,jade=.13,emerald=.084,young=.012,back=.17)[kind]
        pores=np.clip((specks+.58*dust-2.37)*1.44,0,1)
        blond=np.clip(.68*keel+.296*edge+.074*main+.048*hair+.124*pores,0,.92)
        light=.915+.10*clouds+.061*mottling+.021*dust+.037*thread
        light+=(.066*main+.049*channels)*(1-keel)-.12*crease-.163*(1-v)**8
        light+=.074*np.tanh(side*21)
        rgb=[]
        for b,yellow,straw in zip(base,(.267,.389,.072),(.324,.132,.029)):
            value=b*light*(1-blond)+yellow*blond
            rgb.append(value*(1-wear)+straw*wear)
        relief=1.16*keel-.48*crease+.204*main+.167*hair+.14*channels+.15*thread
        if kind=="back":
            relief*=-.79
        rough=gloss-.047*keel+.052*clouds+.029*channels+.17*wear+.023*specks
        return rgb,relief+.036*dust-.27*wear,np.clip(rough,.255,.715)

    a=tau*u
    fiber=.48*np.cos(17*a+.54*np.cos(20*v))+.33*np.sin(36*a+.69*clouds)+.26*noise(69,8)
    fold=np.cos(4*a+.24*np.cos(5*v))
    pores=np.clip((specks+.43*dust-1.91)*1.1,0,1)
    if kind=="flower":
        # Tre suture, base giallo pallido e centro bruno.
        seam=np.exp(-(np.cos(1.5*a+.11*np.sin(7*v))/.112)**2)*v**.67
        tip=np.clip((v-.904)*13+.056*clouds,0,1)
        light=.99+.09*clouds+.05*dust-.42*seam
        weight=np.clip(2.42*v+.096*mottling,0,1)
        rgb=[((x+(y-x)*weight)*light)*(1-tip)+b*tip for x,y,b in
             zip((.218,.294,.033),(.998,.609,.026),(.165,.049,.008))]
        return rgb,.08*dust-.69*seam+.098*mottling,np.clip(.4+.032*dust+.16*seam,.28,.66)
    if kind=="scar":
        weight=.5+.5*np.tanh((v-.43+.075*clouds+.037*specks)*15)
        low,high=(.051,.039,.014),(.382,.258,.094)
    elif kind=="spear":
        weight=np.clip(.19+.68*v+.12*clouds+.14*fold,0,1)
        low,high=(.073,.176,.027),(.347,.516,.068)
    elif kind=="sheath":
        weight=np.clip(.067+.27*v**2+.23*fold+.128*clouds+.059*specks,0,1)
        low,high=(.055,.175,.038),(.439,.271,.109)
    elif kind=="spine":
        weight=.47+.31*np.sin(a)+.11*fold+.07*v
        low,high=(.041,.124,.021),(.338,.469,.082)
    else:
        weight=np.clip(1.35*v+.12*clouds+.18*fold+.052*mottling,0,1)
        low,high=(.143,.085,.025),(.048,.15,.036)
    light=.959+.093*fiber+.054*clouds+.031*dust+.054*mottling
    color=[np.maximum(.002,light*(x+(y-x)*weight)+.045*pores) for x,y in zip(low,high)]
    height=.27*fiber+.26*fold+.058*dust-.148*pores+.137*mottling
    return color,height,np.clip(.454+.059*clouds+.035*dust+.09*pores,.253,.73)


UP = np.array((0., 0., 1.))


def _unit(v):
    return v / np.linalg.norm(v)


def _ray(angle):
    return np.array((cos(angle), sin(angle), 0.))


def _stalk(c, index):
    """Canna con cicatrici, guaine e lancia plissettata in un solo solido."""
    foot,crown,radius,leaves=STEMS[index]
    rng=Random(7920+index)
    low=np.array((*foot,30.18))
    top=np.array(crown)
    bend=_ray(rng.uniform(0,tau))*rng.uniform(.76,1.66)
    height=top[2]-low[2]
    direction=_ray(radians(leaves[-1][0]+134))
    across=np.cross(UP,direction)

    def center(z):
        t=(z-low[2])/height
        return low+(top-low)*t+bend*sin(pi*t)

    if c is None:
        return center
    root=center(32.8)
    c.root(root[0],root[1],1.61*radius)
    # Il rilievo cresce verso i colletti, sotto ai resti cartacei delle guaine.
    profile=[(30.18,1.27,"stem"),(32.4,1.42,"stem"),(33.25,1.39,"stem"),(34.,1.16,"stem")]
    n=16
    shoulder=top[2]-(len(leaves)-1)*2.87
    steps=max(4,round((shoulder-35.)/3.6))
    for k in range(steps):
        z=35.1+k*(shoulder-35.1)/steps+rng.uniform(-.24,.24)
        size=1.04-.12*(z-35)/height
        for dz,r,field in ((-.62,.99,"stem"),(-.32,1.03,"stem"),(-.21,1.09,"scar"),
                           (-.13,1.145,"scar"),(.063,1.12,"scar"),(.16,1.046,"scar"),(.35,1.,"stem")):
            profile.append((z+dz,r*size,field))
    for k in range(len(leaves)):
        z=shoulder+2.87*k
        for dz,r,field in ((-1.9,.978,"stem"),(-1.28,.998,"stem"),(-.71,1.02,"sheath"),
                           (-.39,1.063,"sheath"),(-.30,1.048,"scar"),(.11,1.016,"sheath"),
                           (.39,.99,"stem")):
            profile.append((z+dz,r,field))
    last=None
    for z,scale,field in profile:
        near=min(len(leaves)-1,max(0,round((z-shoulder)/2.87)))
        bearing=radians(leaves[near][0])
        ring=[]
        for i in range(n):
            a=tau*i/n
            base=exp(-((z-33.)/1.53)**2)
            ridge=.072*cos(6*a+.3*z)*base
            r=radius*scale*(1+ridge+.030*cos(a*3+z*.24)+.013*sin(5*a+z*.16))
            tilt=(.086*sin(a+z*.23)+.031*sin(a*3+z*.29))*(1.4 if z>=shoulder-2. else 1.)
            # La guaina si apre verso il picciolo che sostiene.
            dz=z-shoulder-near*2.87
            if z>=shoulder-1.9:
                lip=max(0.,cos(a-bearing))**3
                r+=.27*lip*exp(-((dz+.16)/.76)**2)
                tilt+=.227*lip*exp(-((dz+.36)/.72)**2)
            else:
                # Lembi di guaina secchi più sollevati sui nodi inferiori.
                seam=max(0.,sin(2*a+z*.13+index))**9
                r+=.17*seam*max(0.,scale-1.)*4
            p=center(z)+r*_ray(a)+UP*tilt
            ring.append(c.vertex(p,0,0.))
        if last is None:
            c.face(ring[::-1],"stem",[(.5+.2*cos(tau*i/n),.2+.11*sin(tau*i/n)) for i in range(n)],False)
        else:
            if field=="scar":
                u,v=(.09,.92) if scale>1.17 else (.05,.77)
            elif field=="sheath":
                u,v=(.11,.81)
            else:
                u,v=(old_z-30.)/height*.92,(z-30.)/height*.92
            _join(c,last,ring,field,u,v)
        old_z,last=z,ring
    # La sezione tonda passa alla lancia pieghettata in fase di apertura.
    length=(37.,28.,26.,22.)[index]
    for j in range(1,28):
        t=j/27
        p=top+UP*(.39+length*t)+direction*length*(.19*t*t+.06*t)+across*1.6*t*t
        ring=[]
        for i in range(n):
            a=tau*i/n-radians(leaves[-1][0]+224)
            fan=sin(pi*t)**.86
            pleat=(.16*cos(6*a)+.08*cos(4*a))*fan
            width=radius*(.86*(1-t)+1.42*fan+.026)
            depth=radius*(.67*(1-t)+.21*fan+.017)
            x=width*cos(a)
            y=-depth*sin(a)+pleat-.37*fan*cos(a)**2
            theta=.84*t+.13*sin(8*t)
            q=p+across*(x*cos(theta)-y*sin(theta))+direction*(x*sin(theta)+y*cos(theta))
            ring.append(c.vertex(q,0,0.))
        _join(c,last,ring,"spear",(j-1)/27,t)
        last=ring
    c.face(last,"spear",[(.5+.2*cos(tau*i/n),.92+.06*sin(tau*i/n)) for i in range(n)],False)
    return center


def _join(c,lower,upper,kind,u,v):
    n=len(lower)
    for i in range(n):
        k=(i+1)%n
        a,b=i/n,(i+1)/n
        c.face((lower[i],lower[k],upper[k],upper[i]),kind,((a,u),(b,u),(b,v),(a,v)))


def _leaflet(c,kind,group,weight,frame,length,width,angle,sign,rng,prev,base_radius):
    """Le prime dieci coordinate sono della rachide, sulle due pagine."""
    origin,axis,span,up=frame
    origin=origin+sign*span*base_radius*.95106
    turn=rng.uniform(-.041,.039)*length
    arc=length*rng.uniform(.122,.196)
    rise=rng.uniform(.046,.19)
    curl=rng.uniform(.193,.35)
    sweep=_unit(cos(angle)*axis+sign*sin(angle)*span+rise*up)
    across=_unit(np.cross(up,sweep))
    phase=rng.uniform(0,tau)
    bank=sign*rng.uniform(-.18,.16)
    twist=rng.uniform(-.44,.44)
    offsets=(0.,.327,.50,.673,1.)
    t=0.
    for v in (.024,.053,.101,.17,.248,.331,.422,.519,.621,.717,.8,.874,.933,.977,1.):
        # Una piccola piega a V vicino al colletto, bordi distesi verso la punta.
        mid=origin+sweep*(length*v)+up*arc*v*(1-v)-UP*(length*curl*v**2.8)
        mid+=across*turn*v*v
        tangent=_unit(length*sweep+up*arc*(1-2*v)-UP*(2.8*length*curl*v**1.8)+across*2*turn*v)
        normal=_unit(np.cross(tangent,across))
        roll=bank+twist*v+.087*sin(phase+6*v)
        right=np.cross(normal,tangent)*cos(roll)+normal*sin(roll)
        # Alla base la sezione è parallela alla rachide. Prima che
        # si allarghi, il colletto esce dal dorso della fronda.
        mix=1.-exp(-(v/.116)**2)
        right=_unit(right*mix-sign*axis*(1.-mix))
        normal=_unit(np.cross(tangent,right))
        outline=.016+.158*(1-v)**7+sin(pi*v)**.777*(1.16-.46*v)
        half=width*.5*outline
        flex=weight+(1.-weight)*.78*v**1.23
        row=[]
        for j,u in enumerate(offsets):
            s=2*u-1
            r=half*s*(1+.085*s*sin(4*v+phase))
            fold=half*((.17+.164*(1-v)**3)*(1.-abs(s))-.046*(j in (1,3))-.023*s*s)
            fold+=half*.043*s*s*sin(12*v+phase+s)
            h=(.019+.013*(j==2)+.014*(1-v))*(1-.66*v**7)
            core=mid+right*r+normal*fold
            row.append(tuple(c.vertex(core+normal*h*d,group,flex,v,sign*v) for d in (1,-1)))
        for j in range(4):
            a,b=offsets[j:j+2]
            uv=((a,t),(a,v),(b,v),(b,t))
            # Stessa diagonale sul fronte e sul dorso anche in torsione.
            quad=prev[j],row[j],row[j+1],prev[j+1]
            for a0,b0,d0 in ((0,1,2),(0,2,3)):
                c.face((quad[a0][0],quad[b0][0],quad[d0][0]),kind,(uv[a0],uv[b0],uv[d0]))
                c.face((quad[d0][1],quad[b0][1],quad[a0][1]),"back",(uv[d0],uv[b0],uv[a0]))
        c.face((prev[0][0],prev[0][1],row[0][1],row[0][0]),kind,
               ((.008,t),(0,t),(0,v),(.008,v)),False)
        c.face((prev[-1][0],row[-1][0],row[-1][1],prev[-1][1]),kind,
               ((.992,t),(.992,v),(1,v),(1,t)),False)
        prev,t=row,v
    for j in range(4):
        a,b=offsets[j:j+2]
        c.face((row[j][1],row[j+1][1],row[j+1][0],row[j][0]),kind,
               ((a,.996),(b,.996),(b,1.),(a,1.)),False)


def _frond(c,group,origin,azimuth,start,end,size,pairs,kind):
    """Un'unica superficie dal picciolo alle punte, anche in flessione."""
    rng=Random(78900+group)
    along=_ray(radians(azimuth))
    transverse=np.cross(UP,along)
    angle0,bend=radians(start),radians(end-start)
    length=size*54.5
    lean=rng.uniform(-.29,.29)
    roll=rng.uniform(-.53,.53)
    drift=rng.uniform(-3.1,3.1)
    thickness=rng.uniform(.96,1.08)*size**.43
    petiole=rng.uniform(.244,.313)
    spacing=(.981-petiole)/(pairs-.53)

    def frame(t):
        theta=angle0+bend*t
        p=origin+along*(length*(cos(angle0)-cos(theta))/bend)
        p=p+UP*(length*(sin(theta)-sin(angle0))/bend)+transverse*(drift*t*t)
        tangent=_unit(along*sin(theta)+UP*cos(theta)+transverse*(2*drift*t/length))
        normal=_unit(np.cross(tangent,transverse))
        bank=lean+roll*t
        span=np.cross(normal,tangent)*cos(bank)+normal*sin(bank)
        return p,tangent,span,np.cross(tangent,span)

    def radius(t):
        return thickness*(.422-.326*t+.214*exp(-24*t)+.042*exp(-((t-petiole)/.075)**2))

    def flex(t):
        return .917*max(0.,(t-.116)/.884)**1.39

    # Due finestre sfalsate su facce opposte. Le sezioni intermedie restano
    # continue fra le pinne. Sopra e sotto si condivide lo stesso peso.
    n=10
    last=None
    def ring(t,opening=-1):
        nonlocal last,old_t
        p,_,side,normal=frame(t)
        r=radius(t)
        current=[]
        for i in range(n):
            angle=tau*(i-.5)/n
            h=sin(angle)-.093*max(0.,sin(angle))**6
            q=p+side*(r*cos(angle))+normal*(r*h)
            current.append(c.vertex(q,group,flex(t)))
        if last is None:
            c.face(current[::-1],"spine",[(.5+.32*cos(tau*i/n),.10+.06*sin(tau*i/n)) for i in range(n)],False)
        else:
            for i in range(n):
                if i==opening:
                    continue
                a,b=i/n,(i+1)/n
                k=(i+1)%n
                c.face((last[i],last[k],current[k],current[i]),"spine",((a,old_t),(b,old_t),(b,t),(a,t)))
        last,old_t=current,t
        return current

    old_t=0.
    for u in (0.,.026,.061,.092,.116,.16,.198):
        ring(u)
    for i in range(pairs):
        q=i/(pairs-1)
        for sign in (-1,1):
            t=petiole+spacing*(i+.219*sign+rng.uniform(-.032,.032))
            spread=65-14*q-16*q**4+rng.uniform(-1.35,1.35)
            if kind=="young":
                spread*=.82
            reach=(14.8+9.92*sin(pi*q**.86)-1.13*q)*size*rng.uniform(.91,1.081)
            width=size**.55*(2.38+.645*sin(q*pi)-.435*q**4)*rng.uniform(.902,1.09)
            # Negli archi più densi le pinne centrali ruotano a ventaglio.
            if end>90 and pairs>=11:
                width*=.866
                spread+=2.1*sin(tau*q)*sin(pi*q)
            shade=kind
            if shade in ("jade","emerald") and rng.random()<.14:
                shade="emerald" if shade=="jade" else "jade"
            opening=0 if sign==1 else 5
            delta=min(.145*spacing,.285/length)
            base=[]
            for j in range(5):
                r=ring(t+(j-2)*delta*.5,opening if j else -1)
                base.append((r[1],r[0]) if sign==1 else (r[5],r[6]))
            if sign==1:
                base.reverse()
            _leaflet(c,shade,group,flex(t),frame(t),reach,width,radians(spread),sign,rng,base,radius(t))
    ring(1.)
    c.face(last,"spine",[(.5+.32*cos(tau*i/n),.9+.06*sin(tau*i/n)) for i in range(n)],False)


def _flowers(c,start):
    """Piccola pannocchia eretta con boccioli trilobati direttamente sui rami."""
    counts=[]
    rng=Random(7991)
    forward=_ray(radians(-71))
    right=np.cross(UP,forward)

    def stalk(t):
        return start+forward*(20*t+2*sin(3*t))+UP*24*t+right*4.4*t*t

    c.tube("spine",[stalk(i/20) for i in range(21)],[.286-.187*i/20 for i in range(21)],0,0.,sides=10)
    for i in range(9):
        t=.43+i*.069
        d=_ray(radians(-95+142*i))
        axis=_unit(.64*d+UP)
        lateral=np.cross(UP,d)
        normal=np.cross(axis,lateral)
        reach=rng.uniform(9.2,12.6)*(1.36-.61*t)
        base=stalk(t)
        count=rng.randint(9,13)
        counts.append(count)

        def branch(s):
            return base+reach*(s*axis+(.31*d-.39*UP)*s*s)

        c.tube("spine",[branch(j/12) for j in range(13)],
               [.115-.053*j/12 for j in range(13)],0,0.,sides=7)
        for j in range(count):
            u=.174+.793*(j+rng.uniform(-.135,.135))/(count-1)
            a=2.40*j+.31*i
            r=rng.uniform(.191,.259)*(1-.19*u)
            at=branch(u)
            out=_unit(lateral*cos(a)+normal*sin(a)+.21*UP)
            right1=_unit(np.cross(out,axis))
            down=np.cross(out,right1)
            layers=((0.,.26),(.46,.79),(1.,1.),(1.68,.78),(1.88,.43),(1.94,.18))
            for h,(k,w) in enumerate(layers):
                ring=[]
                for b in range(12):
                    angle=tau*b/12
                    lobe=cos(angle*3)
                    center=at+out*r*(k+.066*lobe*(h>=3))
                    p=center+r*w*(1+.085*lobe)*(right1*cos(angle)+down*sin(angle))
                    ring.append(c.vertex(p,0,0.))
                if h==0:
                    c.face(ring[::-1],"flower",[(.5+.32*cos(tau*b/12),.11+.08*sin(tau*b/12)) for b in range(12)])
                else:
                    _join(c,last,ring,"flower",(h-1)/5,h/5)
                last=ring
            c.face(last,"flower",[(.5+.32*cos(tau*b/12),.98+.01*sin(tau*b/12)) for b in range(12)])
    return counts


# Piede, corona, raggio e fronde dal palco più vecchio al più recente.
# Per ogni fronda azimut, due angoli dalla verticale, scala, coppie e maturità.
STEMS=(
    ((-1.6,3.8),(-1.,4.7,99.),.82,(
        (-106,45,119,.916,12,"jade"), (43,37,96,.917,12,"emerald"),
        (159,34,105,.926,12,"jade"), (-44,28,84,1.02,13,"jade"),
        (111,22,78,1.006,13,"emerald"), (240,19,43,1.052,12,"young"))),
    ((-7.4,-1.2),(-12.4,-.6,79.),.701,(
        (231,36,128,.81,10,"old"), (76,33,102,.86,11,"emerald"),
        (186,21,81,.86,12,"jade"), (252,8,37,.845,10,"jade"))),
    ((6.5,2.7),(12.3,4.,74.),.674,(
        (42,43,131,.74,10,"jade"), (341,36,128,.805,11,"emerald"),
        (355,26,91,.83,11,"jade"), (62,15,76,.72,10,"young"))),
    ((.8,-7.2),(1.6,-12.1,59.),.61,(
        (298,49,139,.75,9,"old"), (184,43,125,.78,10,"jade"),
        (337,22,87,.742,10,"emerald"), (218,14,54,.756,10,"young"))),
)


def layout():
    group=0
    for i,(_,crown,_,leaves) in enumerate(STEMS):
        center=_stalk(None,i)
        for k,spec in enumerate(leaves):
            group+=1
            yield group,i,center(crown[2]-(len(leaves)-1-k)*2.87),spec


def grow(c):
    for i in range(len(STEMS)):
        _stalk(c,i)
    for group,i,origin,spec in layout():
        _frond(c,group,origin,*spec)
    _flowers(c,_stalk(None,0)(72.8))
