"""Dracaena trifasciata ‘Laurentii’. Quote in centimetri, vedi docs/arte/077-sansevieria.md."""
from math import cos, sin, tau, radians, pi

import numpy as np

# Le foglie adulte hanno strisce a tutta altezza. Le lamine corte
# e quelle dei polloni usano un passo d'immagine paragonabile.
FIELDS = {str(i):(224*i,0,224,2048) for i in range(7)}
FIELDS.update({"7":(1568,0,240,1024), "8":(1568,1024,240,1024),
               "9":(1808,0,240,1024), "10":(1808,1024,240,512), "11":(1808,1536,240,512)})


def paint(kind, u, v, noise):
    """Fibre fitte e striature trasversali che si frammentano in macchie."""
    k = int(kind)
    age = (1.,.91,.54,.88,.72,.36,.19,.85,.67,.22,.07,0.)[k]
    count = (29,27,34,23,26,34,32,14,13,16,5,7)[k]
    x = 2*u-1
    d = abs(x)
    wax = noise(9,16)
    tissue = noise(52,5)
    streak = noise(169,13)
    thin = noise(197,54)
    pores = noise(215,FIELDS[kind][3])
    grain = noise(133,count*18)
    islands = noise(17,count*4)
    specks = noise(68,count*8)
    # Le fasce chiare si interrompono lungo i fasci di fibre.
    line = count*v+.25*np.sin(31*v+.9*k)+.21*noise(2,count//2+2)
    line += .14*x*cos(3.62*k)+.13*d**2-.16*noise(6,count)+.035*noise(21,count*2)
    line += .042*streak+.023*thin+.078*specks
    pattern = np.sin(tau*line)+.39*np.sin(tau*2*line+.63)+.25*np.cos(tau*line*3.1)
    swatch = .48*islands+.26*noise(6,count*2)+.32*specks+.14*grain+.053*pores
    vein = np.clip(.46+.49*np.tanh(2.15*(pattern+swatch-.17))+.06*specks,.0,1.)
    # Marezzatura argentea in due strati, con screziature indipendenti.
    dots = np.clip((specks*.64+.32*grain+.19*pores+.4*islands-1.11)*1.45,0.,1.)
    variation = .044*noise(4,count)+.038*noise(39,5)
    pale = np.clip(.076+.656*vein+.093*swatch+.079*wax+.39*dots+variation,0.,1.)
    # Le sottili isole di clorofilla più scure invadono le fasce chiare.
    pale *= 1-.51*np.clip((.65*thin+.45*tissue+.4*grain-1.11)*1.37,0,1)
    ink = np.exp(-((pattern+swatch+.43)/.28)**2)
    ribs = .047*tissue+.037*streak+.016*thin+.009*pores+.017*grain
    cuticle = .97+.034*wax+ribs-.061*ink
    # La fascia cambia ampiezza lungo la lama. Alcuni fasci verdi
    # continuano dentro la zona gialla, altri rimangono color lime.
    width = (.116+.051*np.sin(2.09*k+1.55*x)+.028*noise(3,5)+
             .011*tissue+.008*streak+.018*np.sin(10*v+3*x+.9*k))
    width += .044*age+.055*np.exp(-((v-.962)/.088)**2)
    edge = d-1+np.clip(width,.066,.32)
    cream = .5+.5*np.tanh(87*(edge+.005*thin))
    lime = np.exp(-((edge+.016)/.036)**2)
    cream = np.clip(cream-.58*np.clip((1.42*tissue+streak-1.2),0.,1.)*
                    np.exp(-((edge-.008)/.068)**2),0,1)
    thread = np.exp(-((edge+.053)/.021)**2)
    line = .5+.5*np.tanh(114*(d-.972))
    # Leggera decolorazione della guaina nel primo tratto, ombra da contatto.
    foot = np.exp(-(v/(.071 if k<10 else .25))**1.65)
    seedling = 1.-age
    shadow = 1-.64*np.exp(-v*(22 if k<10 else 7))
    rgb = []
    # Il mucrone corneo non si asciuga alla stessa quota su ogni foglia.
    point = .9986-.012*age**3-.0017*sin(1.7*k)
    scar = np.clip((v-point+.0011*pores+.006*x*sin(k))*(284 if k<10 else 145),0,1)
    if k in (0,1,3):
        scar = np.maximum(scar,np.clip((d-.918)*17,0,1)*np.exp(-((v-.77)/.012)**2)*(x>0))
    bruise = np.clip((grain+.32*pores+.2*specks-2.46)*1.8,0.,1.)*age**2
    # Segni di sfregamento corti, con un alone ambrato intorno alla lesione.
    healed = np.zeros_like(u)
    for cx,cy,sx,sy in {1:((-.88,.424,.058,.0056),(-.78,.43,.031,.0032)),
                        4:((.96,.64,.082,.0075),),7:((-.68,.54,.041,.0051),)}.get(k,()):
        distance = ((x-cx)/sx)**2+((v-cy-.018*(x-cx))/sy)**2+.29*grain
        healed = np.maximum(healed,np.exp(-np.maximum(0,distance)*.36))
        scar = np.maximum(scar,np.clip((1.-distance)*1.93,0,1))
    for dark,light,margin,bone,brown in zip((.009,.047,.021),(.19,.331,.191),
                                             (.745,.538,.054),(.855,.696,.308),(.17,.067,.019)):
        leaf = dark+(light-dark)*pale**1.23
        leaf *= (1.19-.26*age+.032*cos(1.7*k))*(1-.15*thread)
        leaf += (.041 if dark>.03 else .009)*seedling
        if k>=10:
            leaf = .58*leaf+.42*margin*(.48+.38*v)
        variegated = margin*(1.+.045*tissue+.03*wax)+.042*seedling
        leaf = (1-cream)*leaf+cream*variegated
        leaf += .38*lime*(margin-leaf)
        leaf += (bone-leaf)*(.57*line+.34*foot*(1-line))
        leaf += .48*healed*(margin-leaf)
        leaf = leaf*cuticle*shadow*(1+.029*streak+.022*tissue)
        damage = np.maximum(scar,bruise*.9)
        rgb.append(np.clip(leaf+(brown-leaf)*damage,.001,.96))
    relief = .19*tissue+.075*streak+.025*grain+.016*pores+.18*line+.068*vein-.19*bruise
    relief += .106*healed-.21*scar+.118*tissue+.037*thin
    rough = .351+.055*age+.025*wax+.021*thin+.024*vein+.064*foot+.105*scar+.067*bruise
    return rgb,relief,np.clip(rough,.24,.68)


# Le due pagine di ogni foglia condividono il contorno, anche in flessione.
CENTERS = ((-8.3,-1.15),(.35,7.85),(8.2,-2.05),(-.58,-8.7),(-9.45,-10.25))
# Azimut, distanza dal centro della rosetta, altezza, apertura, larghezza,
# torsione e deviazione della punta sul lato. Le basi sono sotto il substrato.
ROSETTES = (
    ((189, 4.35, 57, 20.25, 7.2, 72, -3),(257, 4, 75, 16, 8.2, 32, 1),
     (132, 3.8, 80, 21, 8.15, -47, -1),(323.35, 3.67, 64, 6.5, 6.49, -33.17, 3.82),
     (39, 2.7, 79, 6, 6.7, 29, -5),(204, 1.8, 102, 10.3, 7.7, 49, 1),
     (81, 0.5, 48, 3, 4.5, -37, -2)),
    ((86, 4.6, 75, 18, 8.2, 29, 1),(156, 4.25, 87, 16, 7.2, 50, -6),
     (30, 3.95, 91, 24.5, 7.95, 46, 1),(296.08, 3.49, 87, 2.95, 6.73, 33.69, 2.96),
     (204, 2.95, 108, 9, 7.3, 24, -3),(66, 1.85, 118, 7, 8.7, 43, 1),
     (316, 0.6, 64, 3, 4.6, 29, 3)),
    ((346, 4.1, 66, 23, 8.23, -58, -4),(273, 4, 61, 14, 7.3, -33, -3),
     (47, 3.8, 83, 17, 7.6, 44, 2),(214.26, 3.19, 73, 4.41, 6.83, 26.36, 1.77),
     (119.75, 2.74, 85, 1.99, 6.33, -15.57, 0.4),(335, 1.98, 99, 6.7, 7.5, -37, 1),
     (243, 0.48, 42, 4, 4, -29, -1)),
    ((295, 3.35, 36, 13, 6.2, -29, -2),(206, 3.22, 47, 13, 6.6, 34, -1),
     (68.7, 2.57, 42, 0.93, 5, 13.23, 1.82),(324.82, 1.82, 64, 8.29, 7.17, -40.43, 0.96),
     (183, 0.42, 26, 2, 3.3, 19, 0)),
    ((228, 1, 11, 3.1, 2.74, 22, 0),(327.23, 0.92, 17, 0.61, 3.03, -10.27, -0.97),
     (87, 0.35, 9, 0.8, 1.9, 18, 0)),
)
# Diciotto getti nel materiale. I ricacci condividono il movimento
# di una foglia adulta. Il piede resta immobile e la forza è proporzionale alla statura.
GROUPS = ((1,2,3,4,5,6,6),(7,8,9,10,11,12,12),(13,14,15,16,17,18,18),
          (14,2,10,16,4),(1,2,1))
SKINS = ((0,3,4,1,6,2,9),(3,2,1,4,0,5,8),(1,4,2,5,3,6,9),(8,7,9,0,8),(10,11,10))
SIDE = np.array([-1.,-.991,-.961,-.89,-.77,-.63,-.455,-.307,-.176,-.081,0.,
                 .081,.176,.307,.455,.63,.77,.89,.961,.991,1.])
UP = np.array((0.,0.,1.))


def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)


def shape(k, i, spec, steps=None):
    """Le due pagine si ricongiungono sul bordo, dalla guaina alla punta."""
    az, radius, height, reach, width, twist, drift = spec
    seed = 2.28*k+4.71*i+.427
    angle = radians(az)
    outward = np.array((cos(angle),sin(angle),0))
    right = np.cross(UP,outward)
    start = np.array((*CENTERS[k],30.62))+radius*outward
    # La parte esposta prende luce e si incurva verso l'esterno. La
    # deviazione si esaurisce prima della punta, senza spostare il colletto.
    flex = {(0,0):3.1,(0,2):-2.74,(0,5):1.91,(1,1):1.45,(1,2):2.73,
            (1,5):-1.81,(2,0):-3.72,(2,5):2.42}.get((k,i),0.)
    rolled = i==len(ROSETTES[k])-1
    juvenile = k==4
    if not steps:
        steps = 30 if juvenile else (57 if height<42 else 75 if height<78 else 94)
    # Più campioni nelle due estremità, compreso il breve apice corneo.
    t = np.linspace(0,1,steps+1)[:,None]
    t = t-.68*np.sin(t*tau)/tau
    def line(v):
        size = min(height/68.,1.)
        bow = (1.42+1.24*sin(seed*.76))*size
        x = reach*(.36*v+.64*v**1.79)+bow*np.sin(pi*v)
        y = drift*v**1.38+size*(.92*np.sin(2.4*pi*v+seed)*v+
                               .71*np.sin(1.7*pi*v)*sin(seed))
        y += flex*np.sin(2.15*pi*v)*np.sin(.81*pi*v)**2
        x += .52*flex*np.sin(2.7*pi*v)*v
        return start+x*outward+y*right+height*v*UP

    p = line(t)
    tangent = unit(line(t+.001)-line(np.maximum(t-.001,0.)))
    turn = radians(twist)*(.16*t+.84*t**1.32)
    turn += .155*np.sin(t*7.7+seed)*np.sin(pi*t)+.088*np.sin(t*14.9-seed)*t
    axis = right*np.cos(turn)-outward*np.sin(turn)
    axis = unit(axis-tangent*(axis*tangent).sum(axis=1,keepdims=True))
    normal = np.cross(tangent,axis)
    # La sezione a doccia si apre lentamente. Il vertice non è centrato
    # perfettamente rispetto alla base e la punta si asciuga prima dei margini.
    s = SIDE[None,:]
    d = abs(s)
    collar = 1.-np.exp(-t*(11.2+1.7*cos(seed)))
    taper = np.maximum(0.,1-t**(7.3+1.76*sin(seed*.67)))**(.79+.13*cos(seed))
    taper *= 1-.49*np.exp(-((1-t)/.048)**2)
    span = width*.5*(.39+.61*collar)*taper
    span *= 1+.067*np.sin(6.7*t+seed)*collar+.026*np.sin(18*t-seed)+.014*np.cos(32*t+seed)
    span += .022+.018*t**36
    p += (width*.11*bool(flex)*sin(seed*2.7)*t**9)*axis
    dist = span*s*(1.+s*.063*np.sin(5.1*t+seed)+.015*d**3*np.sin(19*t+seed+s))
    # Il bordo delle lamine esterne può avere una piccola abrasione.
    if not juvenile and i==0:
        dist *= 1.-.068*(s>0)*d**6*np.exp(-((t-.771)/.013)**2)
    curl = .46+.84*(1-collar)+(.68 if rolled else .0)+.16*np.sin(6.5*t+seed)
    curl *= 1-.48*t**3
    phi = curl*s
    w = dist*np.sinc(phi/pi)
    groove = span*(.077*np.sin(t*9.3+seed+s*2.7)*d**2-.037*np.exp(-11*s*s))
    groove += span*.019*np.sin(26*t+seed+2.28*s)*d**4
    depth = span*(1-np.cos(phi))/curl + groove
    flesh = (.397-.217*t)*(1+.115*np.sin(3*t+seed))*min(1.,width/5.5)
    flesh *= np.maximum(0.,1.-t**9)**.66
    flesh = (flesh+.014)*np.sqrt(np.maximum(0,1-s**4))
    flesh *= .86+.16*np.exp(-7*s*s)+.042*np.cos(s*9.8+t*4+seed)
    flesh[:,[0,-1]]=0.
    # Spessore misurato sulla normale locale dell'arco, anche al colletto.
    profile = (p[:,None,:]+w[:,:,None]*axis[:,None,:]+depth[:,:,None]*normal[:,None,:])
    offset = flesh[:,:,None]*(np.cos(phi)[:,:,None]*normal[:,None,:]-np.sin(phi)[:,:,None]*axis[:,None,:])
    rings = np.concatenate((profile+offset,(profile-offset)[:,-2:0:-1,:]),axis=1)
    return t[:,0],rings


def blade(c,k,i,spec):
    group = GROUPS[k][i]
    skin = SKINS[k][i]
    field = str(skin)
    height = spec[2]
    stations,rings = shape(k,i,spec)
    side = [*SIDE,*SIDE[-2:0:-1]]
    n = len(side)
    # La terra sale attorno al colletto e si interrompe sotto la foglia.
    for j in (3,10,17):
        x,y,_ = rings[0,j]
        c.root(x,y,.41 if k<4 else .18)
    for j,t in enumerate(stations):
        weight = min(height/84,1.)*max(0,(height*t-6)/(height-6))**1.38
        ring = [c.vertex(tuple(p),group,weight,float(t),float(s)) for p,s in zip(rings[j],side)]
        if j:
            for a in range(n):
                b = (a+1)%n
                u,v = .5+.5*side[a],.5+.5*side[b]
                c.face((previous[a],ring[a],ring[b]),field,((u,last),(u,t),(v,t)))
                c.face((previous[a],ring[b],previous[b]),field,((u,last),(v,t),(v,last)))
        if j==0 or j==len(stations)-1:
            # La base ricurva è chiusa per strisce, evitando un ventaglio
            # che attraverserebbe il dorso nella parte concava.
            for a in range(n//2):
                b=a+1
                ids=list(dict.fromkeys((a,b,n-b,(-a)%n)))
                cap=[ring[q] for q in ids]
                coords=[(.5+.5*side[q],t+(.004 if j==0 else -.004)*(q>n//2)) for q in ids]
                c.face(cap[::-1] if j else cap,field,coords[::-1] if j else coords,False)
        last,previous=t,ring


def grow(c):
    for k,row in enumerate(ROSETTES):
        for i,spec in enumerate(row):
            blade(c,k,i,spec)
