"""Superfici continue del legno e del tessuto, riproducibili nel processo Blender di esportazione."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from tessuto import blur, png, srgb
from superfici import generate as generate_surfaces


def _noise(rng, n, rows, columns, v=None):
    """Campo periodico. La coordinata v opzionale segue le fibre anche attorno ai nodi."""
    field = rng.standard_normal((rows, columns), dtype=np.float32)
    x = np.arange(n, dtype="f") / n
    u = x * columns
    i = u.astype(np.int32)
    t = u - i.astype("f")
    t = t*t*(3-2*t)
    strips = (1-t)*field[:, i] + t*field[:, (i+1) % columns]
    if v is None:
        v = x[:, None]
    result = np.empty((n, n), dtype="f")
    # Calcolo per fasce per limitare il picco di memoria nell'esportazione da Blender.
    samples = np.arange(n)
    for band in range(0, n, 128):
        area = slice(band, band+128)
        coord = v[area] * rows
        j = np.floor(coord)
        t = coord - j
        t = t*t*(3-2*t)
        j = j.astype(np.int32) % rows
        lower, upper = strips[j, samples], strips[(j+1) % rows, samples]
        result[area] = lower + (upper-lower)*t
    return result


def _save_finish(folder, name, value, height, warmth, roughness):
    """La tinta moltiplica il colore del materiale. Il rosso lineare modula la ruvidità."""
    shade = warmth*(1-value)
    pixels = np.empty((*value.shape, 3), dtype="u1")
    for channel, scale in enumerate((0., 1., 1.6)):
        pixels[:, :, channel] = srgb(value-scale*shade)
    png(folder / (name+"_Tinta.png"), pixels)
    # Normale tangente DirectX. Le coordinate dei PNG scritti da Blender partono in basso.
    u = (np.roll(height, 1, 1)-np.roll(height, -1, 1))*.5
    v = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*.5
    scale = 127.5 / np.sqrt(1+u*u+v*v)
    for channel, component in enumerate((u, v, 1)):
        pixels[:, :, channel] = np.rint(127.5+scale*component)
    png(folder / (name+"_Rilievo.png"), pixels)
    rough = np.clip(np.rint(128+roughness-roughness.mean()), 0, 255).astype("u1")
    png(folder / (name+"_Ruvido.png"), np.broadcast_to(rough[:, :, None], pixels.shape))


def _oak(folder):
    """Rovere oliato, campione di circa un metro. La fibra corre lungo U."""
    n = 2048
    rng = np.random.default_rng(1321)
    x = np.arange(n, dtype="f")[None, :] / n
    y = x.T

    def noise(rows, columns, v=None):
        return _noise(rng, n, rows, columns, v)

    # La vena si apre a fiamma sulle facce tangenziali e si serra su quelle radiali.
    flow = y + .009*noise(8, 3) + .0023*noise(25, 6) + .00054*noise(88, 14)
    for cx, cy, width, rise in ((.22, .095, .041, .073), (.65, .42, .056, -.086),
                                (.94, .71, .031, .046)):
        cross = np.sin(np.pi*(flow-cy))/(np.pi*width)
        along = np.sin(np.pi*(x-cx))/.63
        flow += rise*np.exp(-cross*cross-along*along)*(1+.45*np.sin(2*np.pi*(x-cx)))

    # L'inserzione dei piccoli rami devia la fibra. Il cuore è più scuro e duro.
    knots = np.zeros_like(flow)
    burl = noise(140, 72)
    for cx, cy, length, radius in ((.74, .174, .022, .010), (.145, .55, .013, .008),
                                    (.46, .842, .028, .013)):
        dx = np.sin(np.pi*(x-cx))/(np.pi*length)
        dy = np.sin(np.pi*(y-cy))/(np.pi*radius)
        flow -= radius*dy*np.exp(-.044*dx**2-.15*dy**2)
        dist = np.sqrt(dx*dx+(dy+.3*dx)**2)*(.95+.092*burl)
        knots += np.exp(-dist*dist)*(.85+.15*np.cos(19*dist+1.6*burl))

    # Anelli irregolari, pori più aperti lungo la fascia di accrescimento primaverile.
    phase = 2*np.pi*(77*flow + .81*noise(37, 2, flow) + .087*noise(154, 18, flow))
    early = (.5+.5*np.cos(phase))**5
    lines = noise(610, 22, flow)
    fibres = noise(1540, 234, flow) + .41*noise(1422, 464)
    pores = np.clip((fibres+.24*lines-.555)*(.34+.68*early), 0, 1)
    rays = np.clip(noise(320, 52, flow)-1.46, 0, 1)
    satin = noise(42, 4, flow)
    colour = (.778 + .055*noise(12, 3, flow) + .043*satin + .037*lines + .032*fibres
              + .018*np.sin(phase) - .095*early*(1+.31*satin) - .215*pores
              + .108*rays - .323*knots)
    relief = .063*lines + .046*fibres - .31*pores - .16*early + .074*rays - .26*knots
    rough = 24*early + 76*pores - 25*rays - 14*satin - 9*lines - 25*knots + 9*noise(16, 11)
    _save_finish(folder, "T_Vena", np.maximum(colour, .29), relief, .22, rough)


def _cloth(folder):
    """Chenille fiammata. 144 fili di ordito e 136 passate su 24 cm."""
    n = 2048
    rng = np.random.default_rng(2483)
    x = np.arange(n, dtype="f")[None, :] * (2*np.pi/n)
    y = x.T

    def noise(rows, columns):
        return _noise(rng, n, rows, columns)

    # La torsione dei fili e le variazioni di passo e di spessore interrompono
    # la regolarità della tela anche sotto la luce radente.
    a = 144*x + .84*noise(9, 23) + .33*noise(27, 128)
    b = 136*y + .83*noise(24, 8) + .31*noise(117, 31)
    warp = noise(13, 144)
    weft = noise(136, 12)
    over = np.cos(.5*a)*np.cos(.5*b)
    vertical = np.cos(a) + .85*over + .23*warp
    horizontal = np.cos(b) - .85*over + .23*weft
    weave = blur(np.maximum(vertical, horizontal))
    twist = np.where(vertical > horizontal, np.cos(2*a-b+warp), np.cos(a+2*b+weft))
    yarn = np.where(vertical > horizontal, warp, weft)
    nap = .66*noise(430, 890) + .66*noise(932, 443)
    dye = noise(34, 36) + .52*noise(9, 11)
    colour = .735 + .102*weave + .024*twist + .051*yarn + .064*nap + .04*dye
    relief = .49*weave + .069*twist + .127*nap + .046*yarn
    rough = -17*weave + 12*yarn + 13*nap + 11*dye
    _save_finish(folder, "T_Fibra", colour, relief, .054, rough)


def _satin(folder):
    """Satinatura dei comandi e dei metalli della regia."""
    n = 1024
    rng = np.random.default_rng(630)

    def noise(rows, columns):
        return _noise(rng, n, rows, columns)

    # Segni direzionali di diversa lunghezza sotto la finitura a polvere.
    brushing = .73*noise(914, 13) + .6*noise(554, 52)
    polish = .68*noise(47, 7) + .53*noise(11, 9)
    grain = noise(742, 789)
    pits = np.clip(.84*grain+noise(358, 329)-1.41, 0, 1)
    colour = .898 + .026*brushing + .019*polish + .027*grain - .108*pits
    relief = .081*brushing + .057*grain - .126*pits
    rough = 17*brushing - 21*polish + 13*grain + 32*pits
    _save_finish(folder, "T_Studio_Satinato", colour, relief, .025, rough)


def cinema_surfaces(folder):
    """Campioni continui, separati dalle finiture di casa. Luce e scala in centimetri in scena."""
    n = 2048
    rng = np.random.default_rng(353507)
    x = np.arange(n, dtype="f")[None, :] / n
    y = x.T
    tau = 2*np.pi

    def field(rows, columns, flow=None):
        return _noise(rng, n, rows, columns, flow)

    # Moquette a bouclé. Le asole serrate catturano la luce sulle sommità,
    # interrotte da piccole zone di pelo tagliato più chiaro. Campione da 72 cm.
    strand = field(931, 680)
    line = field(84, 232)
    wool = rng.standard_normal((n,n), dtype="f")
    lay = np.tanh(.94*field(12, 21)+.36*field(64, 46))
    a = 198*x+.066*line+.018*strand
    b = 223*y+.23*np.cos(a*np.pi)+.093*field(201, 88)
    loop = (.5+.5*np.cos(tau*a))**.62*(.66+.34*np.cos(tau*b))
    knot = np.clip(field(301, 233)-1.12, 0, 1)
    nap = .035*lay+.05*line+.08*strand+.064*wool
    _save_finish(folder, "T_MoquetteCinema", np.clip(.57+.23*loop+nap+.138*knot,.17,1),
                 .75*loop+.29*strand+.17*wool+.19*knot, .063,
                 15*strand-46*loop-23*lay+11*wool)
    del strand, line, lay, a, b, loop, knot, nap

    # Pannello in fibra pressata con fori sfalsati. Il bordo compresso
    # è più liscio e più chiaro, nel fondo scuro resta il velo fonoassorbente.
    q = 48*y
    du = (42*x+.5*(np.floor(q) % 2)) % 1-.5
    dv = q % 1-.5
    distance = np.sqrt((du*1.14)**2+dv**2)
    core = np.clip((.184-distance)*20, 0, 1)
    lip = np.exp(-((distance-.195)*30)**2)
    fibre = .54*field(1093, 384)+.36*field(551, 1370)+.46*wool
    dye = .029*field(15, 42)+.026*field(151, 53)
    _save_finish(folder, "T_FonoCinema", np.clip((.739+dye+.066*fibre)*(1-.9*core)+.085*lip,.027,1),
                 -2.52*core+.226*lip+.117*fibre+.053*wool,.026,40*core+18*fibre-49*lip)
    del du, dv, core, lip, fibre, dye, distance

    # Noce segato in quarti. I pori seguono la curvatura della vena anziché
    # attraversarla. Il taglio delle singole doghe è deciso nelle UV del parquet.
    flow = y+.011*field(6,3)+.002*field(17,7)+.00074*field(77,19)
    ring = tau*(68*flow+.39*field(51,4,flow)+.067*field(176,21,flow))
    early = (.5+.5*np.cos(ring))**6
    band = field(102,5,flow)
    filament = field(901,69,flow)
    pores = np.clip(field(1228,235,flow)+.4*filament-.81,0,1)*(.51+.49*early)
    ray = np.clip(field(413,46,flow)-1.57,0,1)
    value = .723+.074*band+.045*filament+.067*field(13,3,flow)-.141*early-.25*pores+.13*ray
    _save_finish(folder,"T_NoceCinema",np.clip(value,.24,1.),
                 .05*filament-.14*early-.37*pores+.065*ray+.015*wool,.165,
                 17*early-16*band+92*pores-29*ray+6*wool)
    del flow, ring, early, band, filament, pores, ray, value

    # Vernice a polvere, con buccia d'arancia e minime variazioni di gloss.
    paint = field(377,403)+.49*field(875,811)
    coat = field(28,19)+.38*field(117,94)
    _save_finish(folder,"T_SmaltoCinema",np.clip(.862+.019*coat+.035*paint+.011*wool,.65,1),
                 .142*paint+.032*wool,.021,13*coat+17*paint+4*wool)


def booth(folder):
    """Campioni periodici della sola cabina. Tutti i passi sono cicli per campione."""
    n = 2048
    rng = np.random.default_rng(350035)
    x = np.arange(n, dtype="f")[None, :] / n
    y = x.T
    tau = 2*np.pi

    def field(rows, columns, flow=None):
        return _noise(rng, n, rows, columns, flow)

    def save(name, value, height, warmth, rough):
        _save_finish(folder, "T_"+name+"Cabina", np.clip(value,.04,1), height, warmth, rough)

    # La porosità aperta del frassino segue l'accrescimento, anche lungo
    # il ventaglio. I listelli del parquet ruotano le loro UV con la fibra.
    dust = rng.standard_normal((n,n), dtype="f")
    f = y+.024*field(4,3)+.0045*field(18,9)+.0008*field(61,14)
    curl = 47*f+.38*field(21,5,f)+.026*field(334,37,f)
    ring = (.5+.5*np.cos(tau*curl))**7
    pore = np.clip(field(1087,158,f)-.5,0,1)*(.13+.87*ring)
    grain = field(815,53,f)
    tone = field(45,4,f)
    save("Frassino", .81+.067*tone+.044*grain-.14*ring-.36*pore+.028*field(11,7),
         .054*grain-.385*pore-.121*ring+.028*dust,.121,13*grain+76*pore-12*tone+4*dust)
    del f, curl, ring, pore, grain, tone

    # Panno a coste. Ordito e trama si scambiano il rilievo a ogni incrocio.
    u = x*278+.053*field(23,88)
    v = y*244+.048*field(167,27)
    a,b = np.cos(tau*u),np.cos(tau*v)
    twist = np.cos(np.pi*u)*np.cos(np.pi*v)
    thread = .28*(a+b)+.24*twist+.19*(a-b)*twist
    clump = field(201,86)
    save("Panno", .724+.19*thread+.045*clump+.032*dust,
         thread+.063*dust+.034*clump,.025,16*dust-26*thread+9*clump)
    del u,v,a,b,twist,thread,clump

    # Pannelli del soffitto in fibre di legno mineralizzate.
    strand = field(1067,124)+.57*field(113,1080)
    holes = ((71*x+.031*field(53,92)) % 1-.5)**2+((65*y) % 1-.5)**2
    dimples = np.exp(-105*holes)
    fleck = np.clip(field(788,956)-1.21,0,1)
    save("Fibra", .742+.047*strand+.023*dust+.041*field(54,73)-.42*dimples-.19*fleck,
         .15*strand+.078*dust-1.6*dimples-.29*fleck,.04,13*strand+24*fleck+31*dimples)
    del strand,holes,dimples,fleck

    # Piastra spazzolata. I segni di utensile si interrompono lungo il profilo.
    brush = field(1720,9)+.47*field(901,81)
    hair = np.clip(field(1953,6)-1.56,0,1)
    cast = field(41,5)
    save("Binario",.823+.054*brush-.095*hair+.012*cast+.027*dust,
         .102*brush-.08*hair+.04*dust,.005,25*brush+9*dust+31*hair-6*cast)
    del brush,hair,cast

    # Grana del vinile stampato. Creste compresse e pelle fra i solchi.
    skin = field(284,238)+.58*field(465,393)
    crease = np.exp(-np.square(2.87*skin))
    save("Vinile",.764-.161*crease+.031*dust+.032*field(16,23),
         -.352*crease+.054*dust+.062*skin,.032,39*crease+9*dust-11*skin)
    del skin,crease

    # Linoleum da taglio con inclusioni di sughero e tracce superficiali.
    cork = field(815,724)+.44*field(1012,1085)
    vein = np.tanh(.57*field(58,26)+.33*field(236,120))
    score = np.zeros_like(dust)
    for i in range(23):
        u,v = rng.uniform(.14,.86,2)
        a = rng.uniform(-1.6,1.6)
        half = rng.uniform(.016,.117)
        ix,iy = int(u*n),int(v*n)
        s = np.s_[iy-250:iy+251,ix-250:ix+251]
        dy,dx = np.ogrid[-250:251,-250:251]
        cross = dx*np.sin(a)-dy*np.cos(a)
        along = (dx*np.cos(a)+dy*np.sin(a))/(half*n)
        score[s] += np.exp(-cross**2*1.54)*np.clip(1-along**2,0,1)
    save("Linoleum",.734+.057*cork+.029*dust+.063*vein+.132*score,
         .095*cork+.041*dust-.234*score,.032,11*dust+13*cork-19*score+11*vein)
    del cork,vein,score

    # Laccatura satinata delle carenature con buccia fine e fondo steso.
    base = field(31,11)+.34*field(137,84)
    enamel = field(643,582)+.39*field(1151,983)
    save("Lacca",.907+.016*base+.017*enamel+.011*dust,
         .09*enamel+.022*dust+.023*base,.014,14*enamel+9*base+4*dust)


def cinema(folder):
    """Velluto spazzolato e tessuto a spina di pesce. Ogni mappa si richiude sui quattro bordi."""
    cinema_surfaces(folder)
    booth(folder)
    n = 2048
    rng = np.random.default_rng(4708)
    x = np.arange(n, dtype="f")[None, :] / n
    y = x.T
    fibres = rng.standard_normal((n,n), dtype="f")
    # Il pelo pettinato si apre in ciuffi. Dove cambia verso prende più luce
    # radente. A distanza restano solo i passaggi larghi della spazzola.
    streak = _noise(rng,n,12,123)
    slant = .011*_noise(rng,n,7,9)
    nap = _noise(rng,n,11,26)+.45*_noise(rng,n,42,49)
    comb = np.tanh(1.38*(nap+.27*streak+.15*_noise(rng,n,94,149)))
    filament = _noise(rng,n,483,1694,y+.003*streak+.14*slant)
    tuft = _noise(rng,n,195,512)+.58*filament
    warp = np.sin(np.pi*2*(293*x+slant*7))*np.cos(np.pi*2*227*y)
    tone = .766+.017*streak+.061*comb+.079*fibres+.032*warp+.062*tuft
    pile = .19*fibres+.105*warp+.27*filament+.19*tuft+.14*comb
    _save_finish(folder,"T_Velluto",np.clip(tone,.32,1.),pile,.12,
                 -38*comb+21*fibres+8*streak+17*tuft)
    del comb, filament, tuft, warp, pile, nap, tone
    # Armatura a saia spezzata. Una zona di inversione stretta fra le coste
    # evita discontinuità nella normale quando la mappa si ripete.
    u = x + slant*.035 + .00021*_noise(rng,n,46,74)
    v = y + .00038*_noise(rng,n,56,22)
    direction = np.abs((u*32)%1-.5)
    rib = .5+.5*np.cos(2*np.pi*(v*62+direction*2.0)+.15*streak)
    # I due fili affiorano a turno, con leggere fiammature.
    warp = np.cos(2*np.pi*352*u)
    weft = np.cos(2*np.pi*310*v)
    yarn = np.maximum(warp+1.15*(rib-.5), weft-1.15*(rib-.5))
    fleck = _noise(rng,n,299,51)*.54+_noise(rng,n,47,357)*.46
    dye = .031*fleck+.021*_noise(rng,n,14,13)
    tone = .548+.131*rib+.087*yarn+.064*fibres+dye
    _save_finish(folder,"T_Damasco",np.clip(tone,.18,1.),
                 .65*rib+.45*yarn+.16*fibres+.07*fleck,.076,
                 15*fibres-38*rib-17*yarn+13*fleck)


def generate(folder):
    cinema(folder)
    _oak(folder)
    _cloth(folder)
    _satin(folder)
    harbour(folder)
    prints(folder)
    console(folder)
    generate_surfaces(folder)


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
