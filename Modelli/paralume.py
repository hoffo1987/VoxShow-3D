"""Atlante della piantana. In centimetri la geometria, in texel le isole con margine per i mip."""

import sys
from pathlib import Path

import numpy as np
from numpy import cos, exp, sin, pi

sys.path.insert(0, str(Path(__file__).resolve().parent / "Personaggi"))
from superfici import field, write


FOLDS = 72
SIZE = 2048
# Rettangoli dal basso a sinistra. La seta percorre tutto il giro, il nastro
# si ripete sei volte. I bordi replicati proteggono le cuciture delle isole.
REGIONS = {
    "silk": (0, 0, 2048, 768),
    "ribbon": (0, 768, 2048, 160),
    "stem": (0, 928, 416, 1120),
    "foot": (416, 928, 736, 736),
    "braid": (1152, 928, 144, 1120),
    "brass": (1296, 928, 752, 480),
    "bronze": (1296, 1408, 384, 256),
    "rubber": (1680, 1408, 368, 256),
    "lining": (416, 1664, 736, 384),
    "thread": (1296, 1664, 256, 192),
    "teal": (1552, 1664, 240, 192),
    "bulb": (1792, 1664, 256, 192),
    "ceramic": (1296, 1856, 384, 192),
    "ink": (1680, 1856, 368, 192),
}
METALS = {"brass", "bronze"}
LIT = {"silk", "bulb", "lining"}
MARGIN = 12


def atlas_uv(region, u, v):
    x, y, w, h = REGIONS[region]
    return ((x+MARGIN+u*(w-2*MARGIN))/SIZE, (y+MARGIN+v*(h-2*MARGIN))/SIZE)


def weave(u, v, noise):
    warp = sin(2*pi*(579*u + .13*noise(87, 12)))
    weft = cos(2*pi*(224*v + .14*noise(9, 58)))
    lint = noise(1120, 11) + .64*noise(37, 451)
    return .39*warp + .28*weft + .32*warp*weft + .27*lint + .18*noise(1595, 654)


def silk(u, v, noise):
    """I fili doppi nella valle e il risvolto in alto filtrano più luce della cresta."""
    yarn = weave(u, v, noise)
    phase = 2*pi*FOLDS*u
    valley = (.5-.5*cos(phase))**1.5
    fold = cos(phase-.48) + .18*sin(2*phase)
    rim = exp(-np.minimum(v, 1-v)*27)
    seam = exp(-((u-.75)*540)**2)
    cloudy = noise(94, 8)
    shade = .91+.036*cloudy+.055*yarn-.17*valley-.17*rim-.11*seam
    rgb = [shade*c for c in (.93, .785, .544)]
    height = .145*yarn + .21*fold + .6*seam
    emission = (.245+.43*exp(-((v-.493)*2.65)**2))*(1+.29*fold-.21*valley)
    emission *= (1-.55*rim-.43*seam)*(1+.053*cloudy+.07*yarn)
    return rgb, height, .73+.08*yarn, emission


def ribbon(u, v, noise):
    """Gallone tessuto. Ogni sole si posa su due onde sfalsate fra i filetti di seta."""
    x = (u*4+.5) % 1-.5
    y = v-.45
    grain = noise(1024, 116)
    stitch = sin(2*pi*(450*u + 10*v))*.43 + cos(2*pi*(47*v-6*u))*.22 + .27*grain
    base = .97+.11*stitch+.032*noise(119, 8)
    dist = np.hypot(x*3.1, y)
    disc = np.clip((.184-dist)*116, 0, 1)*(y > 0)
    rays = (.5+.5*cos(14*np.arctan2(y, x*3.1)))**6
    gold = rays*(dist > .21)*(dist < .314)*(y > .008)
    for sign in (-1, 1):
        gold += exp(-((v-.5-sign*.374)/.014)**2)
    wave = .062*cos(2*pi*x)
    gold += exp(-((y+.049-wave)/.017)**2)+.78*exp(-((y+.12-wave)/.011)**2)
    # Impuntura delle cimose.
    gold += exp(-((abs(v-.5)-.431)/.012)**2)*np.clip(1.7*cos(2*pi*u*64), 0, 1)
    gold = np.clip(gold, 0, 1)
    rgb = [(c*(1-gold)*(1-disc) + d*disc + e*gold)*base
           for c,d,e in zip((.025,.105,.112), (.83,.239,.062), (.88,.53,.184))]
    return rgb, .66*gold+.4*disc+.2*stitch, .81-.34*gold+.06*grain, 0


def walnut(u, v, noise):
    """Taglio tangenziale del noce oliato. I pori lunghi seguono le fibre, anche nelle fiammature."""
    bent = u+.012*noise(8,3)+.002*noise(27,11)+.011*sin(2*pi*(v+2*u))
    rings = 2*pi*(34*bent+2.6*sin(5*bent+1.6*v)+.8*sin(19*bent-3*v))
    pores = np.maximum(0,noise(245,135)-.85)**1.4
    grain = sin(rings) + .34*sin(2*rings+.35)+.16*sin(4*rings)
    fine = noise(324, 21)
    vein = np.maximum(0,cos(rings+.7))**8
    cut = (.98+.13*grain+.12*noise(18,3)+.083*fine+.058*noise(353,149)
           -.18*pores-.26*vein+.043*sin(430*pi*bent))
    tone = np.clip(cut,.24,1.58)
    return [c*tone**p for c,p in ((.236,1.),(.086,1.28),(.035,1.43))], (
        .048*grain-.12*pores+.034*fine-.055*vein), .33+.074*fine+.17*pores, 0


def cord(u, v, noise):
    # Due fasci incrociati. Il filo superiore cambia verso a ogni passaggio.
    a, b = 8*u+76*v, 8*u-76*v
    pa, pb = cos(2*pi*a), cos(2*pi*b)
    over = np.where(cos(pi*a)*cos(pi*b)>0, pa, pb)
    ridges = .41*over+.22*(pa+pb)
    pick = .14*noise(102,947)
    color = (1+.38*ridges+.11*sin(6*pi*a)+pick)
    strand = (.5+.5*cos(2*pi*(u*2+19*v)))**16
    return [color*(c+d*strand) for c,d in zip((.048,.025,.016),(.113,.055,.022))], (
        .32*ridges+.19*pick), .78+.1*over, 0


def surface(key, u, v, noise):
    shades = {
        "brass": ((.72, .404, .139), .275),
        "bronze": ((.258, .114, .046), .46),
        "rubber": ((.038, .022, .017), .43),
        "teal": ((.018, .112, .121), .22),
        "ink": ((.012, .008, .007), .61),
        "bulb": ((.98, .911, .785), .15),
        "ceramic": ((.69, .558, .396), .21),
        "thread": ((.687, .389, .137), .68),
        "lining": ((.72, .551, .343), .79),
    }
    color, roughness = shades[key]
    grain = noise(296,214)
    stain = noise(19,15)
    relief = .028*grain
    tone = 1+.017*grain+.018*stain
    light = 0
    if key in METALS:
        polish = noise(6,425)
        wear = np.maximum(0, .53*stain+.47*noise(178,132)-.78)
        tone += .052*polish-.34*wear+.04*stain
        roughness += .085*polish+.132*wear
        relief += .037*polish-.066*wear
    elif key == "lining":
        light = .31+.43*sin(pi*v)
        tone += .026*noise(504, 14)
    elif key == "bulb":
        light = .98
    elif key == "thread":
        relief += .12*sin(2*pi*(61*u-4*v))
    return [c*tone for c in color], relief, roughness+.048*grain, light


def generate(folder):
    maps = np.zeros((6, SIZE, SIZE), dtype=np.float32)
    functions = {"silk": silk, "ribbon": ribbon, "foot": walnut, "stem": walnut, "braid": cord}
    for i, (key, (x, y, width, height)) in enumerate(REGIONS.items()):
        u, v, noise = field(width-2*MARGIN, height-2*MARGIN, 4300+i)
        values = functions[key](u, v, noise) if key in functions else surface(key, u, v, noise)
        color, bump, roughness, light = values
        for layer, value in zip(maps, (*color, bump, roughness, light)):
            layer[y:y+height,x:x+width] = np.pad(np.broadcast_to(value, u.shape), MARGIN, mode="edge")
    write(folder, "Piantana", maps[:3], maps[3], maps[4], wrap=False, transmission=maps[5])
