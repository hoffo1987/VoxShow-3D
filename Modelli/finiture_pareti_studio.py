"""Tessuto teso e noce delle pareti. Campioni periodici, in spazio lineare."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from numpy import cos, exp, pi, sin

from banco_ottico import metal
from superfici import field, write


def cloth(folder):
    # Tela da 32 cm. Due capi d'ordito per punto e una trama a piccole coste.
    # Il rilievo passa sotto il filo accanto, con peli corti sulle creste.
    x,y,noise = field(2048,2048,6901)
    u = 346*x+.061*noise(38,72)+.02*noise(201,124)
    v = 288*y+.064*noise(64,58)+.018*noise(138,241)
    warp = cos(2*pi*u)
    weft = cos(2*pi*v)
    which = .5+.5*np.tanh(4*cos(pi*u)*cos(pi*v))
    nap = noise(2012,2048)
    twist = .39*cos(2*pi*(3*u+2*v))+.61*cos(2*pi*(2*u-3*v))
    # La variazione di tinta segue i due fasci di filati.
    a = .119*noise(346,4)+.051*noise(1412,356)+.038*noise(36,9)
    b = .114*noise(4,288)+.047*noise(435,1363)+.038*noise(17,63)
    thread = which*a+(1-which)*b
    level = which*warp+(1-which)*weft
    valley = np.maximum(0,-level)**2
    body = .772+.141*level-.291*valley+.694*thread+.079*nap+.046*twist
    write(folder,"TramaPareti",(body-.012+.247*thread,body,body+.012-.174*thread),
          .419*level-.157*valley+.121*nap+.074*twist+.042*thread,
          .497+.051*nap+.017*level+.025*twist)


def timber(folder):
    # Noce in sezione longitudinale. La fibra devia e si richiude
    # senza salto sul bordo lungo e anche su quello trasversale.
    x,y,noise = field(4096,1024,6902)
    flow = y+.035*noise(3,6)+.005*noise(11,31)+.0012*noise(31,101)
    for cx,cy,r in ((.17,.23,.089),(.57,.612,.067),(.847,.217,.078)):
        dx = 2.8*sin(pi*(x-cx))/pi
        dy = sin(2*pi*(flow-cy))/(2*pi)
        dy2 = (sin(pi*(flow-cy))/pi)**2
        flow += .69*dy*exp(-(dx*dx+dy2)/r**2)
    grain = noise(216,973)+.49*noise(618,916)
    season = 2*pi*(64*flow+.21*noise(6,37)+.067*noise(22,112)+.023*grain)
    early = (.5+.5*cos(season))**4
    pore = np.maximum(0,noise(501,950)-1.04)*(.39+.61*early)
    wisp = noise(31,278)
    ray = np.clip(noise(372,121)-1.41,0,1.5)
    body = np.maximum(.176,1+.121*noise(3,18)+.088*grain+.084*wisp+
                      .111*sin(season)-.209*early-.171*pore+.081*ray)
    write(folder,"NocePareti",(.236*body,.091*body**1.19,.041*body**1.26),
          .048*grain-.107*pore-.067*early+.041*ray,.514+.037*grain+.054*early+.037*pore)


def generate(folder):
    with TemporaryDirectory(dir=folder) as temp:
        dest = Path(temp)
        metal(dest)
        timber(dest)
        cloth(dest)
        for file in dest.glob("*.png"):
            file.replace(folder/file.name)
