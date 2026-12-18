"""Finitura dell'opalina e cartellino metallico della spia di regia."""

from pathlib import Path
from shutil import which
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
from serigrafia import Plate, DARK, TEAL, RED, IVORY, GOLD


def plaque():
    p = Plate((1024,512),"#dbd2b8",(512,256),(1024/10.4,512/5.2))
    p.box(0,1.729,10.4,1.757,TEAL)
    p.mark(-4.085,1.764,.949,GOLD)
    p.label(-3.001,1.707,"VOX",.996,IVORY,"arialbd","lm")
    p.label(4.752,1.91,"REGIA",.506,IVORY,"consolab","rm")
    p.label(4.752,1.406,"SEGNALAZIONE LUMINOSA",.324,IVORY,"consolab","rm")
    p.box(0,.83,10.4,.109,RED)
    p.label(-4.717,.122,"SPIA DI REGISTRAZIONE",.465,DARK,"arialbd","lm")
    p.label(4.722,.122,"TIPO   S 24",.399,DARK,"consolab","rm")
    p.line(-4.746,-.391,4.739,-.391,.044,DARK)
    p.label(-4.704,-.944,"24 V",.627,DARK,"arialbd","lm")
    p.line(-3.036,-.882,-2.324,-.882,.06,DARK)
    for i in range(3):
        p.line(-3.036+.259*i,-1.035,-2.87+.259*i,-1.035,.059,DARK)
    p.label(-1.118,-.944,"6 W",.627,DARK,"arialbd")
    p.box(2.524,-.891,4.351,.763,DARK,.08)
    p.label(2.524,-.895,"SERIE  059 / 024",.371,IVORY,"consolab")
    p.line(-4.746,-1.42,4.739,-1.42,.042,DARK)
    p.label(-4.706,-1.927,"DISINSERIRE PRIMA DI APRIRE",.347,DARK,"consolab","lm")
    for x,label in ((2.146,"+"),(2.84,"−"),(3.55,"1"),(4.26,"2")):
        p.box(x,-1.923,.568,.568,TEAL,.142)
        p.label(x,-1.915,label,.421,IVORY,"arialbd")
    return p.sheet


def textures(folder):
    import numpy as np
    from superfici import field, write
    _,_,noise = field(1024,1024,5901)
    fleck = noise(1024,1024)
    ripple = noise(27,39)
    milk = .947+.017*fleck+.028*ripple+.016*noise(9,8)
    write(folder,"OpalinaSpia",(milk,milk,milk),.022*fleck+.077*ripple,
          .5+.047*fleck+.031*ripple)
    sheet = plaque()
    _,_,noise = field(1024,512,5902)
    brush = noise(14,486)
    grain = noise(1024,512)
    dark = np.asarray(sheet.convert('L'),dtype='f')[::-1]<122
    rgb = np.asarray(sheet,dtype='f')[::-1]/255
    rgb = ((rgb+.055)/1.055)**2.4
    rgb *= (1+.025*grain+.047*brush)[:,:,None]
    write(folder,"TargaSpia",tuple(rgb[:,:,i] for i in range(3)),
          .039*brush+.014*grain+.071*dark,
          .5+.059*brush+.027*grain+.081*dark,False)


def generate(folder):
    if 'bpy' in sys.modules:
        python = which('python')
        if not python:
            raise RuntimeError("Per la targa della spia occorrono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        textures(folder)


if __name__=="__main__":
    generate(Path(sys.argv[1]))
