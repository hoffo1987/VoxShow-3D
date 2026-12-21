"""Gesso microforato, trama interna e grana della pittura. Passo in millimetri."""
import numpy as np
from banco_ottico import walnut, metal
from superfici import field, write


def textures(folder):
    folder.mkdir(exist_ok=True,parents=True)
    metal(folder)
    walnut(folder)
    x,y,noise=field(1024,1024,7018)
    d=np.hypot((x*10%1-.5)*18,(y*10%1-.5)*18)
    grain=noise(1024,1024)
    paint=noise(436,436)
    chalk=noise(30,26)
    crown=np.exp(-((d-4.34)/.29)**2)
    throat=np.clip((4.28-d+.021*paint)/.65,0,1)
    fabric=.019+.003*grain+.003*noise(130,124)
    tint=(1-throat)*(.937+.018*chalk+.035*paint+.039*grain+.095*crown)+throat*fabric
    height=.043*grain+.058*paint+.055*chalk-4*throat+.18*crown
    write(folder,'ForiStudio',(tint,tint,tint),height,.49+.062*paint+.054*grain+.22*throat)
