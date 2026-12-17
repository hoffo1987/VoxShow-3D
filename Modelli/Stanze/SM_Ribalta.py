"""Pedana a tre ordini. I profili seguono l'ellisse delle collisioni della ribalta."""
import sys
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    for i in range(3):
        a,b,z = 915-30*i,265-29*i,i*16
        def strip(mat, profile, start=-1.56, end=1.56, count=120):
            # Si sposta il profilo lungo la normale, per mantenere costante
            # lo spessore anche quando la curva si chiude ai lati.
            rings = []
            for n in range(count+1):
                t = start+(end-start)*n/count
                s,c = sin(t),cos(t)
                r = ((s*b)**2+(c*a)**2)**.5
                rings.append([(s*(a+d*b/r),-c*(b+d*a/r),z+h) for d,h in profile])
            m.loft(mat,rings)

        # Sezione in senso orario nel piano sporgenza / altezza.
        strip("MI_Tela",[(-2,.04),(-2,15.96),(1.4,15.96),(1.4,.04)])
        for k in range(21):
            low = -1.56+k*3.12/21
            step = 3.12/21
            # Piccoli giunti elastici verticali fra elementi in noce curvato.
            strip("MI_Noce",[(.7,1.34),(.7,12.9),(1.7,12.9),(2.09,12.53),
                            (2.09,1.65),(1.81,1.34)],low+.00032,low+step-.00032,7)
        strip("MI_Metallo",[(.84,.12),(.84,1.36),(2.24,1.36),(2.33,1.12),(2.33,.12)])
        strip("MI_Ottone",[(.19,12.96),(.19,15.91),(2.45,15.91),(2.93,15.68),
                           (3.17,15.27),(3.17,13.2),(2.9,12.96)])
        strip("MI_Alluminio",[(2.66,13.91),(2.66,14.4),(3.23,14.4),(3.23,13.91)])
        # È visibile il solo cordoncino antiscivolo in testa.
        for n in (0,1,2):
            d = 2.46-1.09*n
            strip("MI_Metallo",[(d-.72,15.7),(d-.72,16.08),(d-.57,16.2),
                                (d-.13,16.2),(d,16.09),(d,15.7)])
        for side in (-1,1):
            for k in (0,1,2):
                t = side*(.784+k*.159)
                strip("MI_Tela",[(2.31,4),(2.31,9.3),(2.91,9.3),(2.91,4)],t-.022,t+.022,4)
                strip("MI_Opale",[(2.7,5.62),(2.7,7.23),(2.98,7.23),(2.98,5.62)],t-.017,t+.017,4)
                strip("MI_Ottone",[(2.45,7.43),(2.45,9.42),(3.54,8.94),(4.1,7.43)],t-.022,t+.022,4)
    m.collision((0,-124,8),(1520,205,16))
    return m.finish(name, 39800)


if __name__ == "__main__":
    export_static(__file__,build)
