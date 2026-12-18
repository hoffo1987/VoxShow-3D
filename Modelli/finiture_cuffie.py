"""Superfici delle cuffie. Una tavoletta per le due calotte, grana fine e rete acustica."""

from pathlib import Path
import sys

import numpy as np
from numpy import cos, exp, sin, pi

sys.path.insert(0, str(Path(__file__).resolve().parent / "Personaggi"))
from superfici import field, write


def shell(folder):
    # Il taglio obliquo delle fibre affiora intorno al centro della fresatura.
    x, y, noise = field(1536, 1536, 491)
    a, b = x-.35, y-.595
    ripple = .023*noise(4, 6)+.003*noise(9, 18)
    depth = (.33*a*a + .91*b*b + .004)**.5
    v = y + .17*sin(4.72*x+2.49*y) + .038*sin(12*x-5.7*y) + ripple
    fine = noise(117, 1410)
    wave = 17.9*(v-.465*depth) + .53*sin(13.5*v) + .042*fine
    late = (.5+.5*cos(2*pi*wave))**5
    vessel = np.maximum(0,noise(406,1379)-.98)
    fiber = noise(37, 513)
    tone = 1.+.118*noise(5, 6)+.061*noise(8, 63)+.096*fine+.065*fiber
    tone += .119*sin(2*pi*wave)-.216*late-.186*vessel+.032*cos(18*pi*wave)
    tone = np.maximum(.11,tone)
    write(folder,"Calotta",(.207*tone,.072*tone**1.14,.026*tone**1.28),
          .048*fine-.143*vessel+.025*fiber-.051*late,.51+.049*fine+.041*vessel-.024*late,False)


def hide(folder):
    # Cicatrici di fiore naturale, con ramificazioni più fini e punti di porosità.
    x, y, noise = field(1024, 1024, 492)
    grain = noise(193, 176)
    fine = noise(1024, 1024)
    line = exp(-(noise(83, 91)*2.5+.43*grain)**2)
    cell = exp(-(grain*1.95+.13*fine)**2)
    stain = noise(8, 9)
    t = .94+.076*fine+.036*stain+.046*grain-.108*line-.104*cell
    write(folder,"Nappa",(.051*t,.029*t,.0215*t),.091*fine+.09*grain-.381*line-.197*cell,
          .5+.042*stain-.048*grain+.082*line+.058*fine)


def cloth(folder):
    x, y, noise = field(1024,1024,493)
    fuzz = noise(997,1024)
    u = (x+y)*pi*48+.056*noise(56,80)
    v = (y-x)*pi*48+.056*noise(80,56)
    warp = (.5+.5*cos(u*2))**.45
    weft = (.5+.5*cos(v*2))**.45
    t = np.maximum(warp*(.88+.12*cos(v)*cos(u)),weft*(.88-.12*cos(v)*cos(u)))
    value = .24+.9*t+.065*fuzz
    write(folder,"ReteCuffie",(.025*value,.026*value,.027*value),.9*t+.059*fuzz,
          .52+.13*fuzz-.1*t)


def generate(folder):
    for surface in (shell, hide, cloth):
        surface(folder)
