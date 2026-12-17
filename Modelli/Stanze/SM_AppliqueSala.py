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
    return wall.finish(name, 34000)


if __name__ == "__main__":
    export_static(__file__, build)
