"""Pedana a tre ordini. I profili seguono l'ellisse delle collisioni della ribalta."""
import sys
from pathlib import Path
from math import sin, cos, dist

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    mapping = {}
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
            first = len(m.faces)
            m.loft(mat,rings)
            if mat == "MI_Noce":
                # Vena orizzontale continua fino alle testate, lungo la tangente all'ellisse.
                along = start*a/100
                edges = [0.]
                for p, q in zip(profile, profile[1:]+profile[:1]):
                    edges.append(edges[-1]+dist(p, q)/100)
                for p, q in zip(rings, rings[1:]):
                    end_u = along+dist(p[0], q[0])/100
                    for lo, hi in zip(edges, edges[1:]):
                        mapping[first] = ((along, lo), (along, hi), (end_u, hi), (end_u, lo))
                        first += 1
                    along = end_u

        # Sezione in senso orario nel piano sporgenza / altezza.
        strip("MI_Tela",[(-2,.04),(-2,15.96),(1.4,15.96),(1.4,.04)])
        for k in range(21):
            low = -1.56+k*3.12/21
            step = 3.12/21
            # Piccoli giunti elastici verticali fra elementi in noce curvato.
            strip("MI_Noce",[(.7,1.34),(.7,12.9),(1.7,12.9),(2.09,12.53),
                            (2.09,1.65),(1.81,1.34)],low+.00032,low+step-.00032,7)
        strip("MI_Metallo",[(.84,.12),(.84,1.36),(2.24,1.36),(2.33,1.12),(2.33,.12)])
        strip("MI_Ottone",[(.19,12.96),(.19,15.91),(2.45,15.91),(2.78,15.78),
                           (3.02,15.55),(3.17,15.27),(3.17,14.61),(3.05,14.41),
                           (3.05,13.91),(3.17,13.72),(3.17,13.2),(2.9,12.96)])
        strip("MI_Alluminio",[(2.66,13.91),(2.66,14.4),(3.23,14.4),(3.23,13.91)])
        # È visibile il solo cordoncino antiscivolo in testa.
        for n in (0,1,2):
            d = 2.46-1.09*n
            strip("MI_Metallo",[(d-.72,15.7),(d-.72,16.08),(d-.57,16.2),
                                (d-.13,16.2),(d,16.09),(d,15.7)])
        for side in (-1,1):
            for k in (0,1,2):
                t = side*(.784+k*.159)
                # Il fondello entra nella fresata del noce. Il risvolto superiore
                # protegge dalla luce diretta mentre si sale davanti allo schermo.
                strip("MI_Tela", [(1.81,4), (1.81,9.3), (2.51,9.3), (2.92,9.05),
                                  (2.92,4.52), (2.75,4.16), (2.49,4)], t-.022,t+.022,5)
                strip("MI_Opale", [(2.71,5.54), (2.71,7.23), (3.014,7.23),
                                   (3.18,7.03), (3.18,5.78), (3.07,5.54)],t-.017,t+.017,5)
                strip("MI_Ottone", [(2.45,7.43), (2.45,9.42), (3.04,9.42),
                                    (3.58,9.08), (4.013,8.24), (4.1,7.63),
                                    (4.03,7.43)],t-.022,t+.022,5)
                strip("MI_Alluminio", [(2.81,4.82), (2.81,5.58), (3.15,5.58),
                                       (3.39,5.41), (3.39,5.1), (3.18,4.82)],
                      t-.0185,t+.0185,5)
                for j in range(-2,3):
                    a0 = t+j*.00685
                    half = .17/((a*cos(a0))**2+(b*sin(a0))**2)**.5
                    strip("MI_Metallo", [(2.87,5.41), (2.87,7.46), (3.49,7.46),
                                         (3.31,5.58), (3.17,5.41)], a0-half,a0+half,1)
    m.collision((0,-124,8),(1520,205,16))
    obj = m.finish(name, 48600)
    uv = obj.data.uv_layers.active.data
    for index, coords in mapping.items():
        for loop, point in zip(obj.data.polygons[index].loop_indices, coords):
            uv[loop].uv = point
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
