"""Impiallacciatura fiammata, fresature e pori del noce. UV0 lungo fibra."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from numpy import pi, sin, cos, exp

sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parent/'Personaggi'))
from superfici import field, write
from banco_ottico import metal


def figured(folder):
    # Un foglio di 2,12 per 0,94 m. Due quarti aperti attorno al taglio.
    x,y,n = field(3072,1536,660)
    s = .81*x+.15+.024*n(4,4)+.003*n(13,16)
    t = y-.48+.047*sin(5.8*x)+.023*n(4,6)+.003*n(6,23)+.00085*n(17,89)
    arc = np.sqrt((s*.48)**2+t*t*1.12)
    track = t+.077*sin(4*arc+2*x)+.007*n(3,14)
    # Piani di taglio tangenziale irregolari, pori più aperti alla ripresa annuale.
    cycle = 31*arc+6*track+1.04*sin(9*arc)+.27*sin(24*arc+1.2)+.184*n(8,21)
    late = (.5+.5*cos(2*pi*cycle))**4.3
    ray = n(511,193)*.45+n(65,762)*.5
    stock = n(9,99)*.53+n(5,24)*.47
    dust = n(2748,1419)
    line = sin(2*pi*(472*t+.135*n(34,260)))
    pit = np.maximum(0,n(572,1448)+.33*dust+.3*late-1.08)**1.37
    shade = .86+.112*stock+.074*ray-.185*late+.039*line+.041*dust-.16*pit
    shade = np.clip(shade+.053*sin(25*track+2.25*x)+.072*cos(6.7*arc),.14,1.32)
    write(folder,'PiumaNoce',(.315*shade,.124*shade**1.19,.052*shade**1.4),
          .048*line+.033*dust-.218*pit-.047*late+.026*stock,.48+.065*ray+.031*dust+.078*pit)


def textures(folder):
    with TemporaryDirectory(dir=folder) as temp:
        dest=Path(temp)
        metal(dest)
        figured(dest)
        for img in dest.glob('*.png'):
            img.replace(folder/img.name)


if __name__=='__main__':
    from finiture import _oak, _cloth, _satin
    dest=Path(__file__).resolve().parents[1]/'Saved'/'066'/'Modello'
    dest.mkdir(parents=True,exist_ok=True)
    for bake in (_oak,_cloth,_satin,textures):
        bake(dest)
