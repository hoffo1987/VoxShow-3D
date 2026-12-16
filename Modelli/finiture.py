"""Superfici continue del legno e del tessuto, riproducibili nel processo Blender di esportazione."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from tessuto import png, srgb


def generate(folder):
    # Le frequenze intere e le derivate circolari conservano il raccordo fra le copie.
    rng = np.random.default_rng(1321)
    n = 1024
    y, x = np.indices((n, n), dtype=np.float32) * (2*np.pi/n)
    sin, cos = np.sin, np.cos

    def noise(h, w):
        # Valori smussati fra campioni periodici. Frequenze diverse lungo trama e ordito.
        field = rng.standard_normal((h, w), dtype=np.float32)
        for axis, count in enumerate((h, w)):
            f = np.arange(n, dtype=np.float32)*count/n
            k = f.astype(int)
            t = (f-k).astype(np.float32)
            t = (t*t*(3-2*t)).reshape((-1, 1) if axis == 0 else (1, -1))
            field = (1-t)*field.take(k, axis=axis) + t*field.take((k+1)%count, axis=axis)
        return field

    def save(name, value, height, warmth):
        shade = 1-value
        tint = np.stack((value, value-warmth*shade, value-1.6*warmth*shade), axis=-1)
        png(folder / (name+"_Tinta.png"), srgb(tint))
        # Normale tangente DirectX. Le coordinate dei PNG scritti da Blender partono in basso.
        u = (np.roll(height, 1, 1)-np.roll(height, -1, 1))*.5
        v = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*.5
        unit = np.stack((u, v, np.ones_like(v)), axis=-1) / np.sqrt(1+u*u+v*v)[:, :, None]
        png(folder / (name+"_Rilievo.png"), np.rint(127.5+127.5*unit).astype('u1'))

    # Rovere oliato. Gli anelli deviano sui nodi, con pori allungati e raggi midollari corti.
    warp = .046*sin(x+sin(2*y)) + .014*sin(3*x-5*y) + .008*noise(13, 4)
    for cx, cy in ((1.24, 2.03), (4.72, 4.65)):
        warp += .16*sin(y-cy)*np.exp(2.4*(cos(x-cx)-1)+10*(cos(y-cy)-1))
    v = y + warp + .002*noise(124, 9)
    phase = 32*v + 2.9*sin(7*v+x) + .84*sin(13*v)
    ring = (.5+.5*cos(phase))**6
    pores = noise(350, 50)
    grain = .04*noise(80, 5) + .024*pores + .023*noise(450, 180)
    shade = .777 + grain + .05*sin(phase) - .16*ring + .042*noise(7, 3)
    save("T_Vena", shade, -.12*ring+.028*pores+.35*grain, .24)

    # La chenille è più larga sulle creste dei fili. Su un quadrato di 24 cm si incrociano 144 fili.
    a = 144*x+.27*noise(6, 90)+.12*sin(16*y)
    b = 144*y+.27*noise(90, 6)+.12*sin(13*x)
    over = cos(.5*a)*cos(.5*b)
    weave = np.maximum(cos(a)+over, cos(b)-over)
    flecks = noise(900, 900)
    slub = .036*noise(9, 144)+.036*noise(144, 9)+.032*noise(24, 24)
    save("T_Fibra", .727+.105*weave+.084*flecks+slub, .24*weave+.12*flecks+slub, .04)
    # Spazzolatura lunga e porosità irregolare della vernice a polvere.
    streaks = noise(700, 9)
    bead = .03*noise(n, n)+.019*streaks+.011*noise(135, 120)
    save("T_Studio_Satinato", .893+bead, 1.15*bead+.025*streaks, .025)
    harbour(folder)
    prints(folder)
    console(folder)


def harbour(folder):
    """Fotogramma di 'Il traghetto'. Fondali a strati e riflessi spezzati disegnati in coordinate UV."""
    rng = np.random.default_rng(42)
    w, h = 2048, 1152
    y, x = np.ogrid[:h, :w]
    x, y = x.astype('f') / w, y.astype('f') / h
    img = np.empty((h, w, 3), 'f')
    for c, colors in enumerate(((250, 230, 69, 12), (153, 114, 55, 24), (93, 88, 104, 57))):
        img[:, :, c] = np.interp(y, [.33, .48, .79, 1], colors)

    def paint(mask, rgb):
        img[np.broadcast_to(mask, (h, w))] = rgb

    def rect(l, b, r, t, rgb):
        img[round(b*h):round(t*h), round(l*w):round(r*w)] = rgb

    glow = (255, 228, 163)
    ink = (14, 25, 50)
    for i in range(220):
        a, b = rng.integers(0,w), rng.integers(int(.7*h), h-2)
        img[b:b+2, a:a+2] += rng.uniform(16, 95)
    paint(((x-.712)*16/9)**2 + (y-.583)**2 < .147**2, glow)
    for i in range(19):
        a, b = rng.uniform(.04,.96), rng.uniform(.48,.84)
        dx = rng.uniform(.03,.13)
        rect(max(0,a-dx), b, min(1,a+dx), b+rng.uniform(.001,.006), (190,107,117))
    for i, rgb in enumerate(((155,84,108),(87,62,99),(44,46,79),(19,35,61))):
        n = 29 + i*11
        edge = np.interp(x, np.linspace(0,1,n), rng.uniform(-.041,.039,n))
        ridge = .435-i*.038 + (.27+.032*i)*abs(x-.65) + edge + .032*np.sin(21*x+i)
        paint(y < ridge, rgb)
    for i in range(135):
        a = rng.uniform(0,1)
        if .47 < a < .82:
            continue
        t = rng.uniform(.375, .428)+.115*abs(a-.7)
        rect(a, .34, a+.018, t, (23,33,59))
        for z in np.arange(.36,t-.01,.016):
            if rng.random() < .32:
                rect(a+.003, z, a+.005, z+.004, glow)
    sea = .353
    tide = rng.normal(0,.042,(round(sea*h),1)).astype('f')
    water = y[:len(tide)]/sea
    for c, k in enumerate((154,77,64)):
        img[:len(tide), :, c] = (16,32,55)[c] + (k*water**2 + 84*tide)*np.exp(-7*(x-.64)**2)
    for i in range(2500):
        a, b = rng.random(), rng.uniform(0,sea)
        dx = rng.uniform(.002,.047)*(.45+sea-b)
        light = abs(a-.712)<rng.uniform(.01, .06+.28*(sea-b))
        rect(a, b, a+dx, b+rng.uniform(.0006,.0032), (251,162,94) if light else (35,46,75))
    # Faro con balconata, pontile e traghetto a due ponti.
    paint((abs(x-.19) < .01+.041*(.67-y)) & (y>.36) & (y<.67), ink)
    for b in (.63,.666):
        rect(.173,b,.207,b+.008,ink)
    rect(.182,.642,.198,.661,glow)
    rect(.189,.67,.191,.716,ink)
    rect(0,.273,.307,.291,ink)
    for a in np.arange(.01,.31,.037):
        rect(a,.11,a+.009,.314,ink)
    paint((y>.239) & (y<.292) & (x>.444+.14*(.292-y)) & (x<.608-.41*(.292-y)), ink)
    for i in range(2):
        b, l, r = .292+i*.034, .451+.028*i, .586-.012*i
        rect(l,b,r,b+.034,ink)
        rect(l-.005,b+.031,r+.004,b+.038,ink)
        for a in np.arange(l+.004,r-.005,.009):
            rect(a,b+.009,a+.006,b+.023,glow)
    rect(.49,.36,.509,.402,ink)
    rect(.549,.36,.551,.438,ink)
    rect(.54,.399,.56,.403,ink)
    for a,b in ((.42,.74),(.45,.69),(.49,.729),(.464,.76)):
        d = abs(x-a)
        paint((d<.014)&(abs(y-b-1.6*d+54*d*d)<.003-.14*d),ink)
    # Due lampade di banchina, ringhiera e cime fra le bitte sul pontile.
    for a in (.046,.269):
        rect(a-.0013,.287,a+.0013,.384,ink)
        rect(a-.006,.376,a+.006,.393,glow)
        rect(a-.009,.392,a+.009,.398,ink)
        halo = np.exp(-((x-a)*62)**2-((y-.384)*35)**2)
        img += halo[:,:,None]*np.array([78,48,14],dtype='f')
    for a in np.arange(.01,.29,.037):
        u=(x-a-.004)/.037
        paint((u>=0)&(u<1)&(abs(y-.309+.056*u*(1-u))<.0017),ink)
    for a,b in ((.19,.651),(.712,.583)):
        halo = np.exp(-((x-a)*18)**2-((y-b)*10)**2)
        img += halo[:,:,None]*np.array([46,31,9],dtype='f')
    img += rng.normal(0, 3, (h, w, 1)).astype('f')
    png(folder / "T_Studio_Porto.png", np.clip(img, 0, 255).astype('u1'))


def prints(folder):
    """Serigrafie complementari. Il disco della prima diventa il sole sul molo nella seconda."""
    n = 1024
    y,x = np.ogrid[:n,:n]
    x,y = x.astype("f")/n,y.astype("f")/n
    cream, blue, red, gold, green = (250,223,174),(22,49,60),(203,72,37),(246,156,62),(33,125,124)
    paper = np.empty((n,n,3),'f')
    paper[:] = blue

    def ink(mask, rgb):
        paper[np.broadcast_to(mask,(n,n))]=rgb

    def rect(l,b,r,t,rgb):
        paper[round(b*n):round(t*n),round(l*n):round(r*n)] = rgb

    def radius(a,b):
        return np.hypot((x-a)*.77,y-b)

    # La voce. Un microfono a nastro con griglia stampata a due colori.
    disc = radius(.5,.596)
    ink(disc<.319, red)
    for i in range(7):
        ink(abs(disc-.243-i*.009)<.0017, gold)
    for i in range(29):
        r = (i-14)/15
        h = (.058+.084*(.6+.4*np.cos(17*r))**3)*(1-r*r)
        a = .5+.031*(i-14)
        rect(a-.011,.227-h,a+.011,.227+h,green if i%4 else gold)
    rect(.47,.1,.53,.398,cream)
    rect(.32,.08,.68,.112,cream)
    arc = np.hypot(.77*(x-.5),np.maximum(0,.558-y))
    ink((arc<.199)&(arc>.172)&(y<.592),cream)
    ink((abs(y-.572)<.014)&(abs(x-.5)<.277),gold)
    mic = np.hypot(.77*(x-.5),np.maximum(0,abs(y-.61)-.087))
    ink(mic<.147,blue)
    ink(mic<.136,cream)
    for j in range(-5,6):
        w = min(.136,.17-abs(j)*.011)
        rect(.5-w,.603+j*.031,.5+w,.616+j*.031,blue)
    rect(.485,.431,.515,.791,cream)
    for i in (-1,0,1):
        ink(radius(.5+.059*i,.429)<.012,red)
    voice = paper.copy()

    # Il traghetto. Raggi fra due promontori e fasce di colore sull'acqua.
    paper[:] = gold
    ink(y>.75,red)
    ink(y>.906,blue)
    ink(radius(.69,.672)<.163,cream)
    ink((y>.595+.15*x)&(y<.611+.21*x)&(x>.293),cream)
    ink(y<.37+.17*np.abs(np.sin(5*x+1.6))+.032*np.sin(23*x),green)
    ink(y<.31+.118*np.abs(np.sin(7*x+1)),blue)
    ink(y<.334,green)
    for i in range(13):
        b = .033+.024*i
        w = .045+.13*np.abs(np.cos(i*13.47))
        rect(.679-w,b,.677+w,b+.013,cream if i%3 else gold)
        rect(.04,b,.33+.17*np.sin(i*3.47),b+.012,blue)
    ink(y<.32-.49*np.maximum(0,x-.32),blue)
    ink((abs(x-.27)<.048+.092*(.624-y))&(y>.312)&(y<.643),cream)
    for i in range(3):
        ink((abs(x-.27)<.048+.092*(.624-y))&(abs(y-.35-.101*i)<.022),red)
    for z in (.625,.715):
        rect(.181,z,.359,z+.019,blue)
    rect(.211,.644,.33,.717,blue)
    rect(.229,.662,.312,.7,cream)
    ink((y>.728)&(y<.792-.73*abs(x-.27)),blue)
    rect(.262,.78,.277,.834,blue)
    for u,v in ((.66,.794),(.723,.843),(.815,.782)):
        d=abs(x-u)
        ink((d<.054)&(abs(y-v-.7*d+6*d*d)<.005),blue)
    image = np.concatenate((voice,paper),axis=1)
    rng = np.random.default_rng(413)
    image += rng.normal(0,7,(n,2*n,1)).astype('f')
    png(folder / "T_Studio_Stampa.png",np.clip(image,0,255).astype('u1'))


def console(folder):
    """Anteprima grafica del progetto sul monitor. I titoli e la scelta delle luci arrivano da Unreal."""
    w,h = 1024,576
    image = np.empty((h,w,3),'u1')
    image[:]=(16,29,39)

    def rect(l,b,r,t,rgb):
        image[b:t,l:r]=rgb

    mint,orange,paper = (116,218,191),(242,132,73),(251,213,154)
    rect(0,452,w,h,(30,52,61))
    rect(42,443,982,446,mint)
    for x in range(53,980,29):
        rect(x,406,x+2,416 if (x-53)%116 else 425,(89,119,124))
    for k,color in enumerate((orange,mint)):
        # Coppia di meter con tenuta del picco, ai lati della tinta selezionata.
        for i in range(16):
            z = 264 + i*8
            for x in (74,920):
                a=x+18*k
                rect(a,z,a+13,z+6,color if i<12-k*3 or i==14-k*3 else (44,64,78))
    rect(48,119,976,235,(25,46,57))
    for x in range(48,975,58):
        rect(x,119,x+2,235,(45,68,76))
    for i in range(172):
        t = i/172
        amp = 3+int(48*(.3+.7*abs(np.cos(110*t)))*abs(np.sin(14*t))*abs(np.sin(43*t)))
        a = 70+i*5
        rect(a,177-amp,a+3,177+amp,mint if t<.61 else (100,125,134))
    rect(593,111,597,243,orange)
    rect(585,237,605,246,orange)
    for x,color in ((70,orange),(86,paper),(102,mint)):
        rect(x,59,x+9,82,color)
    for x in (873,899,925):
        rect(x,63,x+16,79,(97,129,137))
    png(folder / "T_Studio_Regia.png",image)
