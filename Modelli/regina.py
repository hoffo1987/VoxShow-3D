"""Atlante della strelitzia a 2048 px. Origine delle UV in basso, colori lineari."""

import sys
from pathlib import Path

import numpy as np
from numpy import cos, exp, pi, sin

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from superfici import field, ridge, write


SIZE = 2048
PAD = 12
# Prima le tre età e il rovescio ceroso, poi le fibre e i pezzi del fiore.
FIELDS = {
    "green": (0, 0, 384, 1600), "old": (384, 0, 384, 1600),
    "young": (768, 0, 384, 1600), "back": (1152, 0, 384, 1600),
    "stalk": (1536, 0, 256, 1600), "sheath": (1792, 0, 256, 1600),
    "spathe": (0, 1600, 1536, 192), "bud": (1536, 1600, 512, 192),
    "orange": (0, 1792, 1024, 256), "blue": (1024, 1792, 896, 256),
    "pollen": (1920, 1792, 128, 256)
}


def uv_at(name, u, v):
    x, y, w, h = FIELDS[name]
    return (x+PAD+(w-2*PAD)*u)/SIZE, (y+PAD+(h-2*PAD)*v)/SIZE


def _leaf(kind, x, y, noise):
    """Nervature quasi parallele, cera sul rovescio e piccole necrosi sul bordo adulto."""
    base, rim, wax = {
        "green": ((.035, .182, .105), (.31, .413, .139), .44),
        "old":   ((.052, .155, .083), (.49, .364, .091), .51),
        "young": ((.128, .342, .107), (.52, .613, .151), .39),
        "back":  ((.105, .238, .167), (.39, .475, .184), .59),
    }[kind]
    u = x*2-1
    d = abs(u)
    vein = exp(-np.square(d/(.011+.028*(1-y))))
    groove = exp(-np.square((d-.047+.028*y)/.009))
    # La geometria ha già una freccia verso la punta. La pendenza qui
    # aggiunge il secondo tratto curvo, senza una griglia simmetrica.
    rate = {"green": 39, "old": 34, "young": 43, "back": 39}[kind]
    phase = y-.079*d-.042*d*d+.019*d*sin(6*y)+.007*np.tanh(u*30)
    axis = rate*phase+.20*cos(35*phase)+.11*noise(4,26)
    primary = ridge(axis, .245)
    filament = ridge(4*axis+.14*noise(3,83), .41)
    pleat = cos(2*pi*axis)
    thin = (1-vein)*(1-.68*d**3)
    patch, grain = noise(10,21), noise(245,897)
    field = .91+.063*patch+.045*noise(32,61)+.018*grain+.076*np.tanh(12*u)
    field += (.12*primary+.074*pleat+.057*filament)*thin-.13*(1-y)**3-.06*d
    glaucous = .008*(noise(6,14)+.46*noise(44,63))*(1.55 if kind == "back" else 1.)
    height = .93*vein-.28*groove+(.46*primary+.15*filament+.21*pleat)*thin+.027*grain
    if kind == "back":
        height *= -.74
    rough = wax+.049*patch+.039*noise(43,70)+.027*primary-.112*vein
    edge = exp(-np.square((1-d)/.019))
    dry = np.zeros_like(y)
    if kind == "old":
        spots = .018*noise(6,49)+.008*noise(12,191)
        dry = np.clip((d-.983+spots+.072*y**23)*32, 0, 1)
        edge += .25*exp(-np.square((1-d-.018-spots)/.048))
    rgb = []
    for i, (color, gold, straw) in enumerate(zip(base, rim, (.265,.134,.042))):
        c = color*field + glaucous*(.35,.8,1.3)[i] + .014*primary*thin
        w = np.minimum(.81*vein+.53*edge, 1.)
        c = c*(1-w)+gold*w
        rgb.append(c*(1-dry)+straw*dry)
    return rgb, height-.16*dry, rough+.24*dry


def _stem(kind, x, y, noise):
    phase = 2*pi*x+.031*sin(9*y+2*pi*x)
    grain = noise(188,843)
    fibers = .41*sin(11*phase)+.37*sin(27*phase+2*sin(12*y))+.22*sin(42*phase)
    fold = cos(4*phase)+.53*cos(7*phase)
    if kind == "sheath":
        bleach = np.clip((1-y)**2+.13*fold+.16*noise(8,7), 0, 1)
        rgb = [a+(b-a)*bleach for a,b in zip((.083,.209,.081),(.36,.297,.137))]
    else:
        joint = .5+.5*np.tanh((y-.597+.009*sin(phase))/.025)
        rgb = [a+(b-a)*joint for a,b in zip((.055,.165,.074),(.31,.433,.168))]
    light = .92+.139*fibers+.061*fold+.031*grain+.05*noise(8,14)
    return [c*light for c in rgb], .41*fibers+.24*fold+.035*grain, .47+.071*fibers+.025*grain

def _flower(kind, x, y, noise):
    """X segue l'asse del fiore. La spata sfuma dalla chiglia agli orli ripiegati."""
    striae = y+.009*sin(10*x+6*pi*y)
    thread = .54*sin(92*pi*striae)+.26*cos(52*pi*striae)+.2*noise(4,119)
    grain = noise(117,106)
    light = .94+.056*thread+.036*grain+.047*noise(7,14)
    relief = .14*thread+.025*grain
    rough = .42+.037*thread+.019*grain
    if kind == "spathe":
        s = 1-abs(sin(2*pi*(y+.013)))
        blush = np.clip(.04+.83*s+.8*x**6+.052*noise(12,9), 0, 1)
        lip = np.clip((s-.58)*3.1+.65*x**9+.031*noise(21,8), 0, 1)
        # Tracce sottili di nettare sotto il labbro.
        trace = x+.022*sin(7*y)+.002*noise(9,14)
        drops = exp(-((trace-.185)/.004)**2)+.64*exp(-((trace-.231)/.003)**2)
        drops *= np.clip((s-.14)*1.7+.23*noise(38,23), 0, 1)
        light *= 1-.21*drops
        rough -= .13*drops
        rgb = []
        for a,b,c in zip((.038,.128,.097), (.43,.36,.119), (.52,.062,.047)):
            body = a+(b-a)*blush
            rgb.append(body+(c-body)*lip)
        relief += .27*lip
    elif kind == "pollen":
        rgb = (.98,.73,.365)
        rough += .22
    else:
        keel = exp(-np.square(np.sin(2*pi*(y+.25))/.12))
        edge = np.abs(cos(2*pi*y))**5
        base = .5-.5*np.tanh((x-.22+.032*cos(6*pi*y))/.066)
        if kind == "orange":
            rgb = (.98-.14*x**4, .071+.204*edge+.078*sin(pi*x)+.074*keel, .003+.014*edge)
            rough += .04
        elif kind == "blue":
            base *= .48
            rgb = (.025+.093*edge, .052+.154*keel+.067*edge, .377+.33*edge+.18*keel)
            rough -= .065
        else:
            rgb = (.42+.29*x, .181+.046*keel, .034+.062*edge)
        rgb = [a*(1-base)+b*base for a,b in zip(rgb, (.89,.69,.377))]
        relief += .36*keel
    return [c*light for c in rgb], relief, rough


def atlas(folder):
    # La ruvidità nel materiale è .48 + .55 * (campione - 128/255).
    buffers = np.zeros((5, SIZE, SIZE), dtype=np.float32)
    for i, (name, (x, y, w, h)) in enumerate(FIELDS.items()):
        u, v, noise = field(w, h, 4200+i)
        u = np.clip((u*w-PAD)/(w-2*PAD), 0, 1)
        v = np.clip((v*h-PAD)/(h-2*PAD), 0, 1)
        painter = _flower if y else _stem if name in ("stalk", "sheath") else _leaf
        rgb, height, rough = painter(name, u, v, noise)
        buffers[:, y:y+h, x:x+w] = np.stack((*rgb, height, 128/255+(rough-.48)/.55))
    write(folder, "Strelitzia", buffers[:3], buffers[3], buffers[4], wrap=False)
