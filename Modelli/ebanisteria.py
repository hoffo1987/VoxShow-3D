"""Noce oliato. Campione da settanta centimetri tagliato a specchio sul piano."""

import sys
from pathlib import Path

import numpy as np
from numpy import exp, sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from superfici import field, write


def generate(folder):
    u,v,noise = field(2048,2048,4541)
    # La marezzatura si stringe e si allarga intorno a occhi e fiammature.
    warp = v+.034*noise(2,4)+.011*noise(3,8)+.002*noise(6,23)
    heart = np.zeros_like(u)
    for x,y,r in ((.465,.34,.104),(.669,.625,.063),(.22,.765,.064),(.78,.89,.081)):
        dx = (u-x)/(3.1*r)
        dy = (v-y)/r
        falloff = exp(-1.3*(dx*dx+dy*dy))
        warp -= r*dy*falloff*.84
        heart += .64*falloff+.39*exp(-19*(dx*dx+dy*dy))
    rings = 68*warp + .11*noise(4,17)+.038*noise(18,103)
    t = 2*pi*rings
    latewood = exp(-((cos(t)-1)/.32)**2)
    # I pori sono piccole linee nelle fibre di primavera.
    fibres = sin(t*6+.68*noise(6,215))*.6+.48*sin(10*t+.54*noise(7,335))
    pores = np.maximum(0,noise(258,1517)-1.12)**1.35*(.32+.68*latewood)
    grain = noise(1390,1871)
    tone = (.985+.11*noise(3,19)+.052*noise(6,89)+.043*noise(19,483)
            -.164*latewood-.045*sin(t)-.069*cos(.5*t)+.061*fibres
            -.32*heart-.17*pores+.033*grain+.064*noise(2,5))
    tone = np.clip(tone,.19,1.56)
    rgb = [scale*tone**power for scale,power in ((.261,1.08),(.092,1.27),(.034,1.42))]
    height = .117*tone+.038*fibres-.24*pores+.018*grain
    rough = .506+.062*latewood+.074*pores+.036*grain-.049*tone+.023*noise(28,186)
    write(folder,"Radica",rgb,height,rough)
