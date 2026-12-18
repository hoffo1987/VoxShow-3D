"""Superfici della casa e della strelitzia. Tutte le tinte sono definite in spazio lineare."""

import numpy as np
from numpy import cos, exp, sin, pi

from tessuto import png, srgb


def generate(folder):
    for surface in (blade, glaze, mulch, acoustic, ceiling, carpet, boards):
        surface(folder)


def field(w, h, seed):
    """Campionamento periodico con interpolazione cubica e rumore ripetibile fra versioni."""
    rng = np.random.default_rng(seed)
    y, x = np.indices((h, w), dtype=np.float32)
    x /= w
    y /= h

    def noise(cols, rows):
        data = rng.standard_normal((rows, cols), dtype=np.float32)
        for axis, source, target in ((0, rows, h), (1, cols, w)):
            p = np.arange(target, dtype=np.float32)*(source/target)
            i = p.astype(np.int32)
            t = (p-i).astype(np.float32)
            t = (t*t*(3-2*t)).reshape((-1,1) if axis == 0 else (1,-1))
            data = (1-t)*data.take(i, axis) + t*data.take((i+1) % source, axis)
        return data

    return x, y, noise


def write(folder, name, rgb, height, roughness, wrap=True, transmission=None):
    """Rilievo in texel. Il verde DirectX cresce nel verso opposto alla V di Blender."""
    def save(kind, data):
        png(folder / f"T_{name}_{kind}.png", data)
    save("Tinta", srgb(np.stack(rgb, axis=-1)))
    u = (np.roll(height,1,1)-np.roll(height,-1,1))*.5
    v = (np.roll(height,-1,0)-np.roll(height,1,0))*.5
    if not wrap:
        u[:,(0,-1)] = 0
        v[(0,-1),:] = 0
    normal = np.stack((u,v,np.ones_like(u)),axis=-1) / np.sqrt(1+u*u+v*v)[:,:,None]
    save("Rilievo", np.rint(127.5+127.5*normal).astype('u1'))
    tone = np.rint(255*np.clip(roughness,0,1)).astype('u1')
    masks = np.repeat(tone[:,:,None],3,axis=-1)
    if transmission is not None:
        masks[:,:,1] = np.rint(255*np.clip(transmission,0,1)).astype('u1')
    save("Ruvido", masks)


def ridge(phase, scale):
    return exp(-(np.sin(pi*phase)/scale)**2)


def blade(folder):
    # Le UV sono quelle della lamina, anche sul rovescio e sui due lati dei tagli.
    x, y, noise = field(1024, 2048, 427)
    signed = 2*np.clip((x*1024-12)/872, 0, 1)-1
    d = abs(signed)
    flank = np.tanh(signed*64)
    stem = exp(-np.square(d/(.008+.026*(1-y))))
    rib = exp(-np.square((d-.034+.022*y)/.009))
    edge = exp(-((1-d)/.022)**2)
    slope = .114*d + .027*d*d + .029*d*cos(y*5.7)
    phase = y - slope + .006*flank + .0013*noise(4,17)
    strand = .35*sin(phase*59) + .27*sin(23*phase+1.6*flank)
    secondary = phase*24+strand
    lines = ridge(secondary,.185)
    threads = ridge(5*secondary+noise(3,78)*.21,.38)
    # Le nervature si perdono sul margine e lungo la costa centrale.
    falloff = (1-stem)*(1-.68*d**2)
    ribbons = (.5+.5*cos(secondary*2*pi))*falloff
    film = noise(640,1450)
    bloom = noise(9,16)
    patches = noise(43,74)
    tint = .69+.09*bloom+.043*patches+.016*film+.079*ribbons+.066*sin(5*y)
    tint += .068*flank*(1-d) - .08*d**3 + (.161*lines + .047*threads)*falloff
    gold = .43*stem+.18*edge+.09*lines*falloff+.055*bloom
    height = 1.12*stem-.19*rib + (.48*lines+.129*threads)*falloff + .033*film+.29*ribbons
    colors = (tint+.85*gold, tint+.28*gold, tint-.4*gold)
    rough = .51+.061*patches+.053*bloom+.049*lines-.19*stem+.065*edge

    # L'ultimo ottavo avvolge il picciolo in 96 texel più 16 di margine per lato.
    # Fibrille e solchi passano senza discontinuità dal piede alla punta della costa.
    strip = np.s_[:, 896:]
    along = y[strip]
    theta = 2*pi*(x[strip]*1024-912)/96
    strands = theta + .033*sin(17*along+sin(theta)) + .019*sin(41*along+3*theta)
    fibers = .45*cos(11*strands+sin(7*along)) + .25*sin(23*strands) + .3*sin(6*strands+1.3)
    keel = exp(-((cos(theta)/.26)**2))
    joint = along-.603+.017*sin(theta)+.0027*fibers
    light = .5+.5*np.tanh(joint/.031)
    band = exp(-np.square((joint+.014)/.026))
    grain = .091*fibers + .029*film[strip] + .043*bloom[strip]+.095*keel
    for channel, base, tip in zip(colors, (.244,.414,.324), (.87,.865,.81)):
        channel[strip] = (base+(tip-base)*light)*(1+grain+.12*band)
    height[strip] = .42*fibers + .048*film[strip] + .27*keel + .15*band
    rough[strip] = .45+.075*fibers+.04*film[strip]-.051*keel+.059*band
    write(folder, 'Lamina', colors, height, rough, wrap=False)


def glaze(folder):
    # Lievi segni del tornio, inclusioni di ferro e variazioni di smalto.
    x, y, noise = field(1024,1024,284)
    flow = noise(9,4)
    iron = np.clip((noise(132,132)-1.81)*2.6,0,1)
    sand = np.clip((noise(440,440)-2.01)*1.6,0,1)
    pits = np.clip((noise(218,218)-2.25)*2,0,1)
    powder = noise(984,984)
    wheel = sin(2*pi*y*78+.95*flow+.46*noise(3,48))
    shade = .869+.029*flow+.014*wheel+.019*noise(36,26)+.017*powder-.30*sand-.58*iron-.24*pits
    write(folder,'Smalto',(shade+.027,shade,shade-.041-.07*iron),
          .097*wheel+.034*powder-.165*iron-.44*pits+.046*sand,
          .5+.047*flow+.02*wheel+.092*iron+.17*pits+.023*powder)


def mulch(folder):
    x, y, noise = field(1024,1024,8911)
    clod = noise(46,57)
    chip = noise(117,199)
    crumbs = noise(383,357)
    powder = noise(918,918)
    # Aggregati di terra poco compatti, con fenditure, inclusioni e punte di mica.
    cracks = exp(-((clod+.28*chip+.12*crumbs)/.18)**2)
    grains = np.tanh(.76*chip+.69*crumbs+.23*powder)
    fleck = np.clip((noise(183,167)+.29*powder-1.6)*2,0,1)
    wet = np.clip(.46+.22*noise(9,12)-.17*clod,0,1)
    shade = .72+.13*noise(20,18)+.21*grains+.16*clod+.089*powder-.21*wet
    shade = np.clip(shade*(1-.56*cracks)+.41*fleck,.086,.98)
    write(folder,'Humus',(shade+.10*fleck,shade,shade-.12*fleck+.05*wet),
          1.07*grains+.74*clod+.24*powder+.87*fleck-.78*cracks,
          .58+.093*grains+.067*clod-.27*wet+.08*powder)


def acoustic(folder):
    # Larghezza di un pannello 80 cm. Il bordo rientra sotto una doppia impuntura.
    x, y, noise = field(2048,2048,971)
    seam = ridge(x*2,.021)
    welt = ridge(2*x-.02,.008)+ridge(2*x+.02,.008)
    yarn = noise(1503,1627)
    weave = sin(2*pi*529*x+.41*noise(48,22))*cos(2*pi*421*y)
    flake = noise(330,202)
    cross = .034*noise(216,8)+.02*noise(9,244)
    tone = .782+.046*weave+.059*yarn+.036*flake+.03*noise(13,10)+cross
    tone *= 1-.64*seam+.065*welt
    write(folder,'Fono',(tone-.018,tone,tone+.024),
          .089*yarn+.094*weave+.061*flake-.99*seam+.16*welt, .52+.074*flake+.031*weave-.095*seam)


def ceiling(folder):
    x, y, noise = field(1024,1024,1991)
    joint = np.maximum(ridge(2*x,.026),ridge(2*y,.026))
    holes = ridge(60*x,.35)*ridge(60*y,.35)*(1-joint)
    grain = noise(925,925)
    tone = (.8+.037*grain+.03*noise(30,40))*(1-.66*holes-.49*joint)
    write(folder,'Cielo',(tone,tone,tone),.08*grain-1.6*holes-1.34*joint,.5+.033*grain+.25*holes)


def carpet(folder):
    # I due bordi seguono il corridoio da 360 cm, centrato a Y = 0.
    x, y, noise = field(2048,2048,2653)
    side = np.minimum(y,1-y)*400
    salt = noise(1845,1714)
    pile = noise(621,703)
    herringbone = cos(2*pi*(197*y+1.8*abs(2*(x*26%1)-1)))
    fog = noise(23,16)
    tone = .64+.042*herringbone+.042*fog+.066*pile+.092*salt
    # Filo doppio e piccoli rombi in ocra desaturato, riquadrati in verde.
    stripe = ((side>143)&(side<154)).astype(np.float32)
    line = np.maximum(exp(-((side-142)/.57)**4),exp(-((side-155)/.57)**4))
    motif = np.clip(11*(1-abs(side-148.5)/3.3-abs((x*32)%1-.5)*3.1),0,1)
    trim = np.maximum(line,motif)
    write(folder,'Passatoia',(tone*(.52-.26*stripe)+.45*trim,tone*(.69+.12*stripe)+.10*trim,
                               tone*(.79+.01*stripe)-.24*trim),
          .128*pile+.21*salt+.128*herringbone+.18*trim,.51+.063*pile-.098*trim)


def boards(folder):
    # Due assi per fila, testate sfalsate. L'intero modulo occupa 320 cm.
    x,y,noise = field(2048,2048,2057)
    index = np.floor(16*y)
    key = 2*x + (index*.381966)%1
    grade = np.random.default_rng(23).uniform(-.076,.076,(16,2)).astype(np.float32)
    drift = grade[index.astype(int),np.floor(key).astype(int)%2]
    joint = np.maximum(ridge(key,.0072),ridge(16*y,.053))
    grain = noise(76,871)
    warp = y+.0047*noise(6,23)+.001*noise(14,116)
    phase = 99*warp+.34*sin(19*2*pi*warp+cos(6*pi*x))
    pores = ridge(phase,.32)
    tone = .747+.047*grain+.044*noise(11,319)+.062*cos(phase*2*pi)-.117*pores+drift
    tone *= 1-.75*joint
    write(folder,'Parquet',(tone+.024,tone,tone-.058),.047*grain-.13*pores-.92*joint,
          .5+.065*grain+.068*pores+.19*joint+.38*drift)
