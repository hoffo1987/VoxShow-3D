"""Quinte raccolte e festoni di boccascena. Telo utile largo 11,20 metri."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    for side in (-1, 1):
        def drape(t, u):
            # Drappeggio raccolto al terzo inferiore. Le creste cambiano passo e caduta.
            pinch = max(0, 1-abs(t-.34)/(.34 if t < .34 else .66))**1.42
            w = 235-144*pinch
            phase = tau*(u*9+.09*sin(u*13+t*3)+.19*pinch)
            x = side*(815-(1-u)*w-7*cos(t*8+u*1.6))
            y = -44 + (1-.6*pinch)*(15*sin(phase)+3*cos(phase*2+.4)+5*sin(u*18+2*t))
            z = 4+748*t+3*cos(phase)*(1-t)**4-8*sin(pi*t)*u
            return x, y, z
        rings = []
        for j in range(25):
            p = [drape(j/24, k/126) for k in range(127)]
            if side < 0:
                p.reverse()
            rings.append(p+[(x,y+3,z) for x,y,z in reversed(p)])
        m.loft(velvet, rings)
        for t, r in [(.012,2.4), (.022,1)]:
            m.tube(gold, [(x,y-1.6,z,r) for i in range(127) for x,y,z in [drape(t,i/126)]], 7)
        m.tube(piping, [(x,y-1,z,3.8) for j in range(25) for x,y,z in [drape(j/24,0)]])
        for z in (238,245,252):
            m.tube(gold, [(side*x,y,z+dz,3.7) for x,y,dz in
                          [(739,-31,17),(715,-45,10),(720,-62,0),(741,-70,-7),
                           (777,-73,-6),(809,-69,0),(836,-46,17),(851,-18,39)]])
        for x, bottom in [(738,139),(761,114)]:
            m.tube(gold, [(side*744,-72,245,2), (side*x,-83,bottom+42,2), (side*x,-83,bottom+32,8),
                          (side*x,-83,bottom+25,5),(side*x,-83,bottom+22,8),(side*x,-83,bottom,12)], 20)
            for i in range(13):
                a = i*tau/13
                m.rod(piping,(side*x+8*cos(a),-83+8*sin(a),bottom+22),
                      (side*x+12*cos(a),-83+12*sin(a),bottom+1),.9,6)
    for i in range(-2,3):
        def swag(u,t):
            k = 1-u*u
            return (304*i+169*u, -84-13*k-7*cos(t*27+k*2)-4*(i%2),
                    755-25*t-k*(12+43*t)-11*(i%2))
        rings = []
        for j in range(33):
            p = [swag(k/24-1, 1-j/32) for k in range(49)]
            rings.append(p+[(x,y+3,z) for x,y,z in reversed(p)])
        m.loft(velvet, rings)
        for t,r in [(1,3.5),(.86,1.4)]:
            m.tube(gold, [(x,y-2,z,r) for k in range(49) for x,y,z in [swag(k/24-1,t)]], 8)
        for k in range(1,38):
            x,y,z = swag(k/19-1,1)
            m.tube(gold, [(x,y,z,1.2),(x,y,z-6,1),(x,y,z-10,2.5)],6)
    m.collision((0,-34,723),(1610,70,53))
    return m.finish(name, 83000)


if __name__ == "__main__":
    export_static(__file__, build)
