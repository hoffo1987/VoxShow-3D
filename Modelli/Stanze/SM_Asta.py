"""Asta telescopica con piatto del microfono e controllo per la cuffia. Lato sinistro verso il lettore."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def patch_lead(m, black, brass, silver):
    """Jack coassiale sul retro e curva morbida fino al passacavo nel piatto."""
    for slot, start, end, radius, sides in (
        (silver, 3.04, 3.52, .94, 6), (black, 3.45, 3.87, .78, 20),
        (brass, 3.86, 4.12, .74, 20), (black, 4.1, 5.68, .68, 20),
        (brass, 5.65, 5.87, .67, 20), (black, 5.83, 7.16, .43, 16),
    ):
        m.rod(slot, (start, 2, 76.58), (end, 2, 76.58), radius, sides)
    for i in range(4):
        x = 5.92 + i*.3
        m.rod(black, (x, 2, 76.58), (x+.18, 2, 76.58), .57-.034*i, 12)

    path = []
    def bend(a, b, c, d):
        for i in range(10):
            t = i/10
            u = 1-t
            point = [u**3*w + 3*u*u*t*x + 3*u*t*t*y + t**3*z
                     for w, x, y, z in zip(a, b, c, d)]
            path.append((*point, .32))

    bend((7, 2, 76.58), (9.5, 2, 76.58), (12, 4.5, 75.33), (12, 8, 75.33))
    bend((12, 8, 75.33), (12, 12, 75.33), (11.4, 14, 76.46), (8.5, 14, 76.46))
    bend((8.5, 14, 76.46), (7.5, 14, 76.46), (7, 14, 76.1), (7, 14, 75.15))
    m.tube(black, path, 10)
    m.collar(brass, (7, 14, 75.02), (0, 0, 1), 1.21, .92, .16, 24)
    m.collar(black, (7, 14, 75.16), (0, 0, 1), .99, .28, .41, 24)


def monitor_keys(m, black, brass, silver):
    # Il lettore è sul lato -X. Cuffia e onda si leggono da quel verso.
    live, listen = -8.13, -5.34
    for y, slot in ((live, "MI_InOnda"), (listen, "MI_Avorio")):
        m.box(silver, (-4, y, 78.26), (6.88, 2.45, .17), .84, .06, 3)
        m.box(black, (-4, y, 78.38), (6.59, 2.18, .24), .71, .08, 3)
        m.box(slot, (-4, y, 78.61), (6.1, 1.78, .91), .49, .18, 4)
    for i, size in enumerate((.39, .87, 1.43, .76, 1.73, 1.07, .42)):
        m.box("MI_Avorio", (-4, live+(i-3)*.196, 79.07), (size, .12, .05), .05)
    m.tube(black, [(-4+.57*math.sin(i*math.pi/12), listen+.57*math.cos(i*math.pi/12),
                    79.07, .078) for i in range(13)], 6)
    for side in (-1, 1):
        m.box(black, (-4.25, listen+.51*side, 79.07), (.67, .27, .09), .12)
        for y in (-10.23, 6.24):
            x = -4+5.23*side
            m.rod(brass, (x, y, 78.15), (x, y, 78.3), .32, 12)
            m.rod(black, (x, y, 78.29), (x, y, 78.34), .18, 6)


def build(name):
    m = Model()
    black, brass, silver = "MI_Metallo","MI_Ottone","MI_Alluminio"

    def turn(slot, sections, x=0, y=0, n=48):
        m.tube(slot,[(x,y,h,r) for h,r in sections],n)

    # La base in gomma poggia sul tappeto. Il piede in ghisa rientra sotto la fascia in ottone.
    turn("MI_Tela",[(0,20.2),(.18,20.96),(.79,21.04),(1.09,20.8)],n=80)
    turn(black,[(.94,20.45),(1.12,20.79),(1.72,20.83),(2.14,20.37),(2.77,16),(3.25,8),(3.63,6.6),(4.5,5.6)],n=80)
    m.collar(brass,(0,0,1.53),(0,0,1),20.87,20.6,.19,80)
    turn(black,[(4.29,5.54),(4.83,5.4),(5.14,4.62),(8.2,4.62),(8.46,3.54),(38,3.54)])
    turn(brass,[(7.76,4.64),(8.2,4.69),(8.44,4.2)])
    turn(black,[(37.4,3.8),(38.2,4.14),(43,4.14),(43.32,3.35)])
    turn(silver,[(43.18,2.77),(66.16,2.77)])
    for i in range(32):
        a = i*math.tau/32
        x,y = 4.12*math.cos(a),4.12*math.sin(a)
        m.rod("MI_Tela",(x,y,38.52),(x,y,42.71),.155,6)
    turn(brass,[(42.79,4.2),(43.23,4.2)])
    turn(black,[(64.8,3.47),(65.11,4.32),(68.23,4.32),(69.33,5.63),(70.1,9.43),(71,9.43)])
    m.collar(brass,(0,0,66.1),(0,0,1),4.39,4.25,.25,48)
    for i in range(3):
        a = (i+.5)*math.tau/3
        x,y = 13*math.cos(a),13*math.sin(a)
        turn("MI_Tela",[(2.82,1.09),(3.14,1.09)],x,y,18)
        turn(silver,[(3.12,.68),(3.26,.68)],x,y,6)
    # Piatto da 4 cm. Il morsetto sul bordo a +Y deve poter chiudere sotto la battuta.
    turn("MI_Noce",[(70.9,22.26),(71.19,22.86),(71.65,23),(74.45,23),(74.78,22.84),(74.9,22.46)],n=96)
    m.collar(brass,(0,0,73.75),(0,0,1),23.05,22.9,.26,96)
    turn("MI_Legno",[(74.88,21.77),(74.98,21.59)],n=96)
    m.collar(brass,(0,0,74.98),(0,0,1),20.43,20.24,.058,96)
    # Controllo da tavolo, rotella zigrinata e pulsante di ascolto. Il led segue la spia di sala.
    m.box("MI_Tela",(-4,-2,75.16),(14.6,19.5,.4),1.84,.12,4)
    m.box(black,(-4,-2,76.66),(14.34,19.24,2.9),1.74,.44,5)
    m.box("MI_Schermo",(-4,-2,78.12),(13.5,18.43,.2),1.53,.08,4)
    turn("MI_Tela",[(78.19,3.66),(78.48,3.66)],-4,.73,48)
    # L'ottone è una ghiera attorno a un inserto opaco. Il fondo arretrato
    # evita che il metallo riappaia sulla faccia scura quando ci si allontana.
    turn(brass,[(78.38,3.12),(80.65,3.12),(80.74,2.93)],-4,.73,64)
    m.collar(brass, (-4,.73,80.86), (0,0,1), 2.98, 2.51, .41, 64)
    turn(black,[(80.61,2.59),(81.02,2.59),(81.11,2.42)],-4,.73,48)
    for i in range(40):
        a = math.tau*i/40
        x,y = -4+3.1*math.cos(a),.73+3.1*math.sin(a)
        m.rod("MI_Noce",(x,y,78.64),(x,y,80.58),.089,6)
    for i in range(23):
        a = math.radians(30+300*i/22)
        p = [(-4-r*math.cos(a),.73+r*math.sin(a),78.25) for r in (3.93,4.67 if i%2==0 else 4.32)]
        m.rod("MI_Avorio",*p,.077,6)
    m.rod("MI_Avorio",(-3.49,1.5,81.09),(-2.68,2.71,81.09),.123,8)
    # Il controllo è in un incasso di noce con una battuta morbida sui lati.
    for sign in (-1, 1):
        x = -4+sign*7.72
        # Le due guance lasciano liberi la presa cuffie e il jack del cavo.
        spans = ((-11.08,1.25),(4.27,7.08)) if sign < 0 else ((-11.08,.7),(3.3,7.08))
        for start, end in spans:
            y = (start+end)*.5
            m.box("MI_Noce", (x,y,76.21), (1.42,end-start,2.58), .65, .49, 5)
            m.box(brass, (x,y,75.44), (1.51,end-start-.24,.32), .69, .14, 4)
    monitor_keys(m, black, brass, silver)
    patch_lead(m, black, brass, silver)
    # Uscita cuffie da 6,35 mm sul fianco rivolto al lettore. Il foro
    # resta arretrato rispetto al bordo e al dado esagonale di fissaggio.
    m.rod("MI_Schermo", (-11, 2.76, 76.72), (-11.32, 2.76, 76.72), 1.18, 32)
    m.collar(silver, (-11.48, 2.76, 76.72), (1,0,0), .99, .44, .42, 6)
    m.collar(brass, (-11.72, 2.76, 76.72), (1,0,0), .56, .318, .34, 24)
    m.collar(black, (-11.49, 2.76, 76.72), (1,0,0), .43, .314, .46, 24)
    # I due estremi della scala sono leggibili dal lato del leggio.
    for sign in (-1, 1):
        y = .73+sign*2.35
        m.box("MI_Avorio", (-8.72, y, 78.24), (.14, .91, .062), .058)
        if sign > 0:
            m.box("MI_Avorio", (-8.72, y, 78.25), (.91, .14, .063), .058)
    m.collision((0,0,2.1),(36,36,4.2))
    m.collision((0,0,37),(7,7,70))
    m.collision((0,0,72.9),(39,39,4))
    return m.finish(name, 19500)


if __name__ == "__main__":
    export_static(__file__, build)
