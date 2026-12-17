"""Luce lineare indiretta incassata nella piega del rivestimento della platea."""

from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from SM_PannelloSala import Bay, joint, point, steel, shadow
from comune import export_static


def cove(wall):
    # La piega centrale lascia una gola continua di 11,3 cm. Il profilo
    # sale seguendo la curva delle vele, con il centro luminoso al 60%.
    def sweep(material, outline, start, end, steps, smooth=True):
        rings = []
        for i in range(steps+1):
            h = start+(end-start)*i/steps
            x = joint(2,h)
            rings.append([point(x+u,d,h) for u,d in outline])
        wall.loft(material,rings,smooth)

    # Canalina nera, schiena continua e risvolto riflettente inclinato.
    channel = [(-5.24,3.21),(-5.31,9.12),(-4.84,9.79),(-3.9,10.05),
               (3.66,10.03),(4.78,9.68),(5.18,9.06),(5.05,3.18)]
    sweep(shadow,channel,6.17,87.58,14)
    sweep(shadow,channel,102.42,399.07,42)
    sweep(steel,[(-4.88,9.32),(-4.81,10.48),(-4.33,10.94),(-3.31,11.44),
                 (2.95,13.18),(3.43,12.71),(3.26,9.18)],136,350,48)
    # Il lato che guarda la sala ha un solo bordo di luce. Il resto del
    # vetro rimane dietro il labbro in lamiera e illumina la gola di lato.
    lens = [(-2.87,10.98),(-3.03,12.26),(-2.91,13.53),(-2.62,14.18),
            (-2.03,14.74),(-1.28,15.08),(-.32,15.28),(1.71,15.44),
            (2.78,15.37),(3.45,15.06),(3.74,14.42),(3.71,10.84)]
    sweep("MI_Opale",lens,138.3,347.7,48)
    # Risvolto liscio della lamiera, supporto del vetro e guarnizione.
    hood = [(-.74,15.76),(-.82,16.12),(-.61,16.59),(-.08,16.96),
            (.68,17.08),(3.22,17.06),(4.11,16.89),(4.76,16.42),
            (5.03,15.69),(4.96,9.12),(3.56,9.18),(3.38,15.57)]
    sweep(steel,hood,136.69,349.31,48)
    sweep(shadow,[(-.29,15.19),(-.48,15.89),(.76,15.97),(.83,15.22)],138,348,44)
    for lower,upper in ((135.42,138.44),(347.56,350.58)):
        sweep(steel,[(-4.72,9.26),(-4.67,13.22),(-4.21,14.96),(-3.46,15.82),
                     (-2.25,16.32),(2.92,16.48),(4.12,15.67),(4.31,9.17)],lower,upper,2)
    for h in (136.97,349.06):
        x = joint(2,h)-2.13
        wall.rod(steel,point(x,16.16,h),point(x,16.54,h),.7,14)
        wall.rod(shadow,point(x,16.44,h),point(x,16.62,h),.29,6)


def build(name):
    wall = Bay()
    wall.upholstery()
    cove(wall)
    return wall.finish(name, 34000)


if __name__ == "__main__":
    export_static(__file__, build)
