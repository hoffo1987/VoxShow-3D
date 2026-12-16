"""Asta telescopica con piatto del microfono e controllo per la cuffia. Lato sinistro verso il lettore."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    black, brass, silver = "MI_Metallo","MI_Ottone","MI_Alluminio"

    def turn(slot, sections, x=0, y=0, n=64):
        m.tube(slot,[(x,y,h,r) for h,r in sections],n)

    # La base in gomma poggia sul tappeto. Il piede in ghisa rientra sotto la fascia in ottone.
    turn("MI_Tela",[(0,20.2),(.18,20.96),(.79,21.04),(1.09,20.8)])
    turn(black,[(.94,20.45),(1.12,20.79),(1.72,20.83),(2.14,20.37),(2.77,16),(3.25,8),(3.63,6.6),(4.5,5.6)])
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
    turn(brass,[(78.38,3.12),(80.86,3.12),(81.11,2.88)],-4,.73,48)
    for i in range(40):
        a = math.tau*i/40
        x,y = -4+3.1*math.cos(a),.73+3.1*math.sin(a)
        m.rod("MI_Noce",(x,y,78.64),(x,y,80.58),.089,6)
    for i in range(23):
        a = math.radians(30+300*i/22)
        p = [(-4-r*math.cos(a),.73+r*math.sin(a),78.25) for r in (3.93,4.67 if i%2==0 else 4.32)]
        m.rod("MI_Avorio",*p,.077,6)
    m.rod(black,(-3.64,1.11,81.1),(-2.51,2.91,81.1),.115,8)
    for i in range(2):
        m.box("MI_Avorio" if i else "MI_InOnda",(-4,-7.75+i*3,78.61),(6.1,1.65,.91),.49,.18,4)
    m.tube(black,[(x,y,z,.32) for x,y,z in [(3.,2,76.58),(6.,2,76.58),(9.,3,75.53),(11.,6,75.37),
           (11.4,10,75.41),(10.,13,75.39),(7.7,14,75.33),(6.9,14,74.94)]],10)
    m.collar(black,(7.,14.,74.98),(0,0,1),1.17,.54,.27,20)
    m.collision((0,0,2.1),(36,36,4.2))
    m.collision((0,0,37),(7,7,70))
    m.collision((0,0,72.9),(39,39,4))
    return m.finish(name, 19500)


if __name__ == "__main__":
    export_static(__file__, build)
