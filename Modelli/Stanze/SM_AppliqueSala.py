"""Illuminazione radente schermata, incorporata nella piega della campata acustica."""

from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from SM_PannelloSala import Bay, joint, point, steel, shadow
from comune import export_static


def cove(wall):
    # La piega centrale lascia una gola di 12,76 cm. L'asse della luce è
    # a quota 243 cm prima di adattare la campata alla pendenza della platea.
    def sweep(material, outline, start, end, steps, end_roll=0):
        levels = [(start+(end-start)*i/steps,1) for i in range(steps+1)]
        if end_roll:
            levels = [(start,.88),(start+.32*end_roll,.967),(start+end_roll,1)]+levels[1:-1]
            levels += [(end-end_roll,1),(end-.32*end_roll,.967),(end,.88)]
        center = sum(x for x,d in outline)/len(outline)
        back = min(d for x,d in outline)
        rings = [[point(joint(2,h)+center+(x-center)*s,back+(d-back)*s,h)
                  for x,d in outline] for h,s in levels]
        wall.loft(material,rings)

    # Profilo portante in alluminio. Il fondello resta in ombra, i labbri
    # esterni sono risvoltati per raccogliere un riflesso radente.
    body = [(-5.82,9.73),(-5.91,14.74),(-5.81,16.33),(-5.52,17.1),
            (-5.06,17.58),(-4.63,17.61),(-4.28,17.27),(-4.21,16.59),
            (-4.04,13.58),(-3.76,13.08),(3.38,13.13),(3.81,13.48),
            (3.85,17.64),(4.43,18.43),(5.69,18.11),(5.78,9.7)]
    sweep(steel,body,131.8,354.2,32,1.08)
    seat = [(-4.05,12.88),(-4.17,15.01),(-3.84,16.05),(-3.2,16.71),
            (3.09,16.95),(3.69,16.47),(3.96,12.9)]
    sweep(shadow,seat,135,351,32)

    # Vetro acidato a calotta ellittica. Il dorso è inserito nella sede
    # elastica, la faccia curva resta leggibile anche guardando dalla fila.
    lens = [(-3.26,16.18),(-3.63,16.93),(-3.69,17.84),(-3.51,18.71),
            (-3.04,19.5),(-2.39,20.05),(-1.61,20.41),(-.57,20.63),
            (.76,20.65),(1.83,20.39),(2.69,19.87),(3.26,18.94),
            (3.37,17.68),(3.11,16.1)]
    sweep("MI_Opale",lens,136.28,349.72,32,1.27)

    # Aletta di taglio satinata con una gola per il profilo di ritegno.
    # La visiera copre la metà del vetro rivolta verso il fondo della sala.
    hood = [(-.12,21.21),(-.21,21.66),(.04,22.07),(.58,22.37),
            (1.43,22.49),(2.77,22.46),(3.15,22.31),(3.23,22.05),
            (3.47,22.01),(3.62,22.26),(3.98,22.19),(4.77,21.57),
            (5.4,20.52),(5.77,19.1),(5.73,15.42),(3.76,15.48),
            (3.68,19.06),(3.24,20.19),(2.63,20.82),(.52,20.98)]
    sweep(steel,hood,135.73,350.27,32,.66)
    sweep(shadow,[(3.17,21.95),(3.21,22.14),(3.42,22.19),
                  (3.51,22.03),(3.45,21.82)],136.6,349.4,32)

    # Una seconda battuta sulla visiera mantiene il bordo chiaro in controluce.
    # Dietro al labbro un isolante nero separa il diffusore dal riflettore.
    sweep(shadow,[(.75,22.31),(.94,22.62),(1.83,22.77),(2.93,22.71),
                  (3.14,22.43),(2.91,22.25)],137.12,348.88,32,.37)
    sweep(steel,[(1.11,22.63),(1.31,22.97),(1.81,23.18),(2.29,23.21),
                 (2.68,22.94),(2.73,22.58)],137.34,348.66,32,.44)
    sweep(steel,[(-5.65,17.04),(-5.56,18.79),(-5.16,19.36),(-4.77,19.55),
                 (-4.47,19.32),(-4.43,18.91),(-4.81,17.14)],137.4,348.6,32,.51)
    # Paraluce di testa a gradini. Le alette a ponte lasciano visibile il
    # vetro a tutta altezza. Battuta a sinistra e innesto sotto la visiera.
    blade = [(-5.12,19.05),(-5.12,20.44),(-4.21,21.39),(-2.87,22.02),
             (-1.63,22.33),(.62,22.21),(.64,21.62),(-1.61,21.59),
             (-2.72,21.32),(-3.85,20.87),(-4.59,19.13)]
    for sign in (-1,1):
        for i in range(7):
            h = 243+sign*(103.18-i*3.48)
            sweep(steel,blade,h-.41,h+.41,1,.18)
        # Linguetta di ritegno del cavo sotto il coprifilo.
        for i in range(2):
            h = 243+sign*(119+9*i)
            sweep(shadow,[(-3.72,8.94),(-3.69,10.31),(-2.91,11.38),
                          (2.91,11.38),(3.69,10.31),(3.72,8.94)],h-2,h+2,3,.43)
            for dx in (-2.09,2.09):
                x = joint(2,h)+dx
                wall.rod(steel,point(x,11.28,h),point(x,11.73,h),.81,12)
                wall.rod(shadow,point(x,11.58,h),point(x,11.81,h),.38,6)

    # Cappellotti smontabili con bordo arrotondato, giunto elastico e vite a brugola.
    cap = [(-5.78,12.46),(-5.87,17.12),(-5.67,18.92),(-5.21,20.19),
           (-4.41,21.32),(-3.21,22.09),(-1.67,22.39),(2.73,22.61),
           (4.04,22.32),(5.03,21.53),(5.61,20.28),(5.84,18.72),(5.68,12.37)]
    for sign in (-1,1):
        h = 243+sign*109.31
        sweep(steel,cap,h-2.57,h+2.57,3,1.05)
        joint_z = h-sign*2.47
        sweep(shadow,[(x*.974,12+(d-12)*.961) for x,d in cap],
              joint_z-.27,joint_z+.27,1)
        x = joint(2,h)-1.44
        wall.rod(shadow,point(x,22.03,h),point(x,22.62,h),1.04,16)
        wall.tube(steel,[(*point(x,d,h),r) for d,r in
                         [(22.47,.85),(22.72,.84),(22.87,.67)]],16)
        wall.rod(shadow,point(x,22.79,h),point(x,22.94,h),.36,6)


def build(name):
    wall = Bay()
    wall.upholstery()
    cove(wall)
    return wall.finish(name, 48000)


if __name__ == "__main__":
    export_static(__file__, build)
