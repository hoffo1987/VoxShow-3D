"""Feltro agugliato, noce e metallo per la nicchia numerata."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from banco_ottico import metal, walnut
from superfici import field, write


def felt(folder):
    x,y,noise = field(2048,2048,711)
    rng = np.random.default_rng(719)
    # Filamenti liberi orientati in tutte le direzioni e sovrapposti su
    # una massa più morbida. Ogni filo attraversa il bordo periodico.
    hairs = np.zeros(x.shape,np.float32)
    count = 379000
    u,v = rng.uniform(0,2048,(2,count))
    direction = rng.uniform(0,np.pi*2,count)
    length = rng.uniform(4.5,26.5,count)
    curl = rng.uniform(-.951,.951,count)
    value = rng.uniform(-.962,1.034,count)
    for i in range(31):
        t = i/30
        angle = direction+t*curl
        u += np.cos(angle)*length/30
        v += np.sin(angle)*length/30
        np.add.at(hairs,(v.astype(int)%2048,u.astype(int)%2048),value*np.sin(np.pi*t))
    nap = .66*noise(2048,2048)+.39*noise(943,798)+.126*noise(411,328)
    body = .799+.067*noise(137,101)+.039*noise(38,33)+.052*noise(12,9)+.139*nap+.163*hairs
    write(folder,"FeltroNicchia",(body+.019*hairs,body,body-.033*hairs),
          .132*nap+.166*hairs,.49+.046*nap+.029*hairs)


def generate(folder,full):
    with TemporaryDirectory(dir=folder) as temp:
        dest = Path(temp)
        metal(dest)
        if full:
            walnut(dest)
            felt(dest)
        for file in dest.glob("*.png"):
            file.replace(folder/file.name)
