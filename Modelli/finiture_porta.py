"""Campioni dell'anta. Tranciato tangenziale di rovere e ottone spazzolato."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from numpy import cos, exp, sin, pi
from banco_ottico import metal, walnut
from superfici import field, write


def veneer(folder):
    # Un foglio largo 42 cm e lungo 230 cm. Le coppie aperte a libro
    # usano tagli vicini dello stesso foglio, sfalsati di pochi mm.
    u,v,noise = field(1024,4096,6701)
    grain = noise(835,191)+.592*noise(873,637)
    heart = u+.012*noise(6,7)+.0017*noise(31,19)+.00035*noise(231,49)
    knot = np.zeros_like(heart)
    for x,z,w,h in ((.832,.26,.022,.0063),(.147,.711,.018,.0058),(.712,.916,.014,.004)):
        a,b = (heart-x)/w,(v-z)/h
        eye = a*a+b*b
        heart -= .63*w*a*exp(-eye*.071)
        knot += exp(-eye)*(1+.153*noise(432,2085))
    # La sezione obliqua interseca anelli ellittici. Le fibre minute
    # deviano attorno ai piccoli nodi e seguono il margine di ogni fiamma.
    x = heart-.391-.043*sin(8*v)-.052*noise(1,5)
    y = .055+.144*v+.032*cos(9.86*v+.73)+.059*noise(1,4)
    line = np.sqrt(x*x+y*y)
    wave = 2*pi*(45.4*line+.217*noise(17,8)+.035*noise(132,61))
    summer = (.5+.5*cos(wave))**5
    pore = np.clip(grain-.616,0,1.63)*(.32+.68*summer)
    ray = np.clip(noise(157,1527)-1.789,0,1)
    fleck = noise(1024,4096)
    body = 1+.093*sin(wave)+.066*noise(18,3)+.052*noise(269,17)+.058*grain
    body += -.181*summer-.163*pore+.081*ray-.371*knot+.027*fleck
    body = np.maximum(.11,body)
    write(folder,"RoverePorta",(.392*body,.181*body**1.19,.069*body**1.31),
          .052*grain-.142*pore+.045*ray-.049*summer+.016*fleck,
          .5+.043*grain+.091*pore-.042*ray+.033*fleck,False)


def brass(folder):
    u,v,noise = field(1024,1024,6702)
    brush = noise(19,976)+.41*noise(6,576)
    grain = noise(1024,1024)
    satin = noise(47,11)
    nick = np.clip(noise(18,842)-2.4,0,1.8)
    base = .912+.031*brush+.023*grain+.013*satin-.115*nick
    write(folder,"OttonePorta",(base,base,base),
          .027*brush+.018*grain-.133*nick,.5+.078*brush+.032*grain+.033*satin+.116*nick)


def finish(folder,leaf=False):
    # Telaio e anta possono essere esportati contemporaneamente.
    with TemporaryDirectory(dir=folder) as temp:
        dest = Path(temp)
        metal(dest)
        brass(dest)
        if leaf:
            walnut(dest)
            veneer(dest)
        for file in dest.glob("*.png"):
            file.replace(folder/file.name)
