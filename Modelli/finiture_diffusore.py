"""Trama del diaframma in lino e stampa della piastra di amplificazione."""

import subprocess
import sys
from math import cos, sin
from pathlib import Path
from shutil import which
from serigrafia import Plate, DARK, TEAL, GOLD, IVORY, maps


def rear():
    p = Plate((1024,2048),DARK,(512,2048),(64,64))
    p.box(0,29.194,12.419,1.228,TEAL,.181)
    p.mark(-5.238,29.194,.712)
    p.label(-4.301,29.177,"VOXSHOW",.668,IVORY,"arialbd","lm")
    p.label(5.694,29.177,"REGIA   /   R–05",.458,IVORY,"consolab","rm")
    p.line(-6.279,23.829,6.279,23.829,.033,GOLD)
    p.label(0,23.357,"COMPENSAZIONE  AMBIENTE",.464)
    for x,label,db in ((3.553,"ALTI",3),(-3.553,"BASSI",6)):
        p.label(x,22.189-1.159,label,.469,GOLD)
        p.label(x-1.943,22.189,"–2 dB",.388)
        p.label(x+1.696,22.189,"0",.428)
        for i in range(-8,9):
            if not i:
                continue
            a = i*.291
            k = 1.905 if i%2==0 else 1.781
            p.line(x+1.612*sin(a),18.855+1.612*cos(a),x+k*sin(a),18.855+k*cos(a),
                   .064 if i%2==0 else .03,IVORY)
        p.label(x,20.697,"0",.311,GOLD)
        for side in (-1,1):
            p.label(x+side*1.927,17.402,f'{side*db:+d}',.43)
    p.line(-6.272,16.568,6.272,16.568,.032,GOLD)
    p.label(0,16.056,"INGRESSI",.433,GOLD)
    for x,label in ((-4.443,'XLR  •  BIL.'),(-.442,'JACK  •  BIL.'),(4.381,'RCA')):
        p.label(x,11.581,label,.454)
    p.line(-6.272,10.994,6.272,10.994,.032,GOLD)
    p.label(-4.316,10.371,"ACCENSIONE",.399)
    p.label(3.992,10.371,"ALIMENTAZIONE",.399)
    p.label(-4.356,5.755,"TIPO   R–05",.401,GOLD,"consolab")
    p.label(-4.356,5.136,"MONITOR ATTIVO",.346,IVORY,"consolab")
    # Targhetta anteriore nella striscia al di sotto del pannello.
    p.box(0,.93,4.981,.969,TEAL,.106)
    p.mark(-1.805,.93,.413)
    p.label(.327,.934,"VOXSHOW",.484)
    return p.sheet


def flax(folder):
    import numpy as np
    from PIL import Image, ImageDraw
    from superfici import field, write

    n = 1024
    x,y,noise = field(n,n,531)
    rng = np.random.default_rng(535)
    fibres = Image.new("L",(n,n),128)
    draw = ImageDraw.Draw(fibres)
    # Fili corti di stoppa sovrapposti, con venature a due scale.
    for u,v,angle,k,gray in zip(rng.integers(0,n,46594),rng.integers(0,n,46594),
                                rng.uniform(0,6.283,46594),rng.uniform(3.2,28.5,46594),
                                rng.integers(24,245,46594)):
        draw.line((int(u),int(v),int(u+k*cos(angle)),int(v+k*sin(angle))),int(gray))
    straw = np.array(fibres,dtype=np.float32)/127-.989
    pulp = .211*noise(133,118)+.341*noise(469,327)+.393*noise(1024,1024)
    warp = np.sin(2*np.pi*(x*204+.073*noise(19,41)))
    weft = np.sin(2*np.pi*(y*197+.063*noise(42,21)))
    fabric = warp*weft
    light = np.maximum(.237,1+.059*noise(16,16)+.189*pulp+.39*straw+.099*fabric)
    write(folder,"LinoDiffusore",(.463*light,.262*light**1.18,.106*light**1.31),
          .139*straw+.089*pulp+.064*fabric,.64+.057*pulp+.063*straw,False)


def generate(folder):
    if 'bpy' in sys.modules:
        python = which('python')
        if not python:
            raise RuntimeError("Per i diffusori occorrono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        maps(folder,(('PiastraDiffusore',rear()),))
        flax(folder)


if __name__=="__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    generate(dest)
