"""Impasto sablé al burro. Atlante in pixel a partire dall'angolo inferiore sinistro."""

import sys
from pathlib import Path

import numpy as np
from numpy import exp, sin, cos

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from superfici import field, write


# Centri e raggi di taglio in cm. Le stesse coordinate guidano lo scavo nella pasta
# e la tostatura che circonda il cioccolato. Le schegge più sottili restano a filo.
MORSELS = (
    (-1.24, 1.31, .213), (-.68, 1.58, .109), (.46, 1.74, .216), (1.38, 1.06, .168),
    (-1.77, .39, .142), (-.42, .83, .263), (.07, .64, .102), (.84, .57, .15),
    (.63, .28, .089), (1.82, .33, .244), (-1.22, -.18, .24), (-.39, -.22, .163),
    (.36, -.56, .223), (1.34, -.77, .181), (1.62, -.49, .095), (-1.63, -.93, .123),
    (-.83, -1.02, .159), (-.69, -1.69, .25), (.27, -1.59, .119), (.95, -1.46, .217)
)
UNDERSIDE = ((-.86, .56, .23), (.66, .32, .19), (-1.17, -1.86, .125),
             (1.58, -.84, .275), (-.31, -1.62, .096), (1.05, 1.44, .156))


def generate(folder):
    """Una pezza per viso, fondo e fianco, con un campione a parte per il cioccolato."""
    u, v, noise = field(1024, 2048, 4505)
    px, py = u*1024, v*2048
    face = py < 1024
    wall = py > 1752
    dark = (px >= 722) & ~face & ~wall
    x = np.where(face, (px-512)/166, (px-360)/116)
    y = np.where(face, (py-512)/166, (py-1388)/116)
    radius = np.hypot(x, y)
    angle = np.arctan2(y, x)
    depth = (py-1800)/142
    speck = noise(970, 1932)
    grain = noise(486, 994)
    crumb = noise(188, 376)
    clumps = noise(74, 152)
    oven = .63*noise(9, 18)+.37*noise(24, 48)
    # Le bollicine rotte e lo zucchero emergono a scale diverse.
    pore = np.clip(-1.32-.97*crumb-.41*clumps-.25*grain, 0, 1)
    fleck = np.clip(.77*grain+.51*speck-1.42, 0, 1)
    # Fratture ramificate. Le tracce si interrompono nelle aree meno asciutte.
    fissure = noise(13, 26)+.26*noise(43, 82)+.098*clumps+.046*crumb
    crack = exp(-(fissure/.044)**2)*np.clip(.33+.81*noise(14, 28), 0, 1)
    fissure = noise(31, 62)+.26*clumps+.093*crumb
    crack += .6*exp(-(fissure/.075)**2)*np.clip(.18-.56*oven, 0, 1)
    crease = exp(-((radius-2.235-.034*sin(16*angle))/.051)**2)
    edge = np.clip((radius-1.56-.076*sin(16*angle))/1.08, 0, 1)
    roast = np.where(face, .89*edge**2+.41*crease, .66+.38*edge)
    # Il fondo conserva la lieve zigrinatura della teglia.
    waffle = (.5+.5*cos(84*x))*(.5+.5*cos(84*y))*(~face & ~wall)
    roast += .13*waffle
    roast[wall] = (.47+.48*abs(2*depth[wall]-1)**2)
    roast = np.clip(roast-.32*oven-.13*clumps, -.37, 1.53)
    # Alone di cacao e ombra di contatto, limitati alla zona del pezzetto.
    cocoa = np.zeros_like(u)
    for points, cx, cy, scale in ((MORSELS,512,512,166), (UNDERSIDE,360,1388,116)):
        for a,b,r in points:
            ix, iy = int(cx+a*scale), int(cy+b*scale)
            d = int(2.2*r*scale)
            patch = np.s_[iy-d:iy+d+1,ix-d:ix+d+1]
            dist = np.hypot(x[patch]-a,y[patch]-b)/r+.09*clumps[patch]
            cocoa[patch] += exp(-(dist/1.12)**4)
    tone = np.clip(1+.119*clumps+.154*crumb+.104*grain+.046*speck
                   -.52*pore-.53*crack-.62*cocoa, .14, 1.64)
    h = (1.58*clumps+.68*crumb+.268*grain+.111*speck
         -1.33*pore-1.46*crack+.62*fleck-.47*waffle)
    rough = .51+.084*grain-.23*fleck+.034*crumb
    # Il cioccolato è più liscio e ha poche striature di burro di cacao.
    smear = noise(10, 84)
    chocolate = np.clip(1+.19*oven+.11*smear+.045*crumb+.021*speck, .6, 1.47)
    h[dark] = (.061*grain[dark]+.13*crumb[dark]+.25*smear[dark])
    rough[dark] = .45+.091*smear[dark]+.053*crumb[dark]
    rgb = []
    for tint, browning, sugar, chip in ((.695,.53,.21,.057),(.341,.96,.20,.019),(.105,1.37,.14,.009)):
        baked = tint*exp(-browning*roast)*tone+sugar*fleck
        rgb.append(np.where(dark, chip*chocolate, baked))
    write(folder, "Frolla", rgb, h, rough)
