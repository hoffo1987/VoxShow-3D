"""Portale a fasce arretrate. L'arco ribassato si raccorda ai piedritti con gole di luce."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    for i, (mat, width) in enumerate([(wood,17),(gold,5),(lamp,7),(wood,13),(gold,6),
                                       (black,12),(lamp,4),(gold,9),(wood,24),(gold,4)]):
        inset = [0,14,20,30,39,48,56,62,78,91][i]
        outline = []
        for s in (-1,1):
            half = [(s*(810+inset),1),(s*(810+inset),515)]
            for j in range(1,33):
                a = pi*.5*j/32
                half.append((s*(615+(195+inset)*cos(a)),515+(145+.91*inset)*sin(a)))
            half.append((s*.1,660+.91*inset))
            outline.extend(half if s < 0 else reversed(half))
        y = -14-2*i
        m.tube(mat,[(x,y,z,width*.61) for x,z in outline],12)
    for s in (-1,1):
        m.box(wood,(s*916,0,264),(201,56,528),12,3)
        for i in range(6):
            x = s*(928+i*14)
            m.tube(gold,[(x,-34,29,5),(x,-34,535+15*i,5),(x,-34,558+15*i,1)])
        for z,r,h in [(11,106,22),(31,101,15),(46,99,5),(488,97,5),(522,102,19)]:
            m.box(wood if h>10 else gold,(s*913,-25,z),(r*2,74,h),11,2,4)
        for i in range(7):
            x = s*(920+i*13)
            m.rod(lamp,(x,-36,567+15*i),(x,-36,611+15*i),3.7)
    for i in range(-10,11):
        a = i*pi/22
        m.tube(gold, [(sin(a)*14,-58,662+cos(a)*12,2),
                      (sin(a)*57,-59,662+cos(a)*52,3.8),
                      (sin(a)*73,-59,662+cos(a)*70,1.3)],8)
    for r in (16,30,45):
        m.tube(gold, [(sin(i*pi/40)*r,-64,662+cos(i*pi/40)*r,2) for i in range(-20,21)],10)
    m.rod(lamp,(0,-62,662),(0,-68,662),15,32)
    m.collision((0,-15,703),(1740,60,70))
    return m.finish(name, 35000)


if __name__ == "__main__":
    export_static(__file__, build)
