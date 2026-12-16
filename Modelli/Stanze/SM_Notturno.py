"""Intarsio per la platea. Paesaggio del corto e faro, a rilievo su un fondo di panno."""

import sys
from math import cos, sin, tau, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


gold, wood, black, lamp = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
velvet, piping = "MI_Petrolio", "MI_Ocra"



def build(name):
    m = Model()
    front = (90,0,0)
    for mat,w,h,y,r in [(wood,297,246,0,24), (gold,289,238,-5,21),
                         ("MI_Parete",286,235,-8,20), (gold,266,214,-10,17), ("MI_Tela",260,208,-11,15)]:
        m.box(mat,(0,y,125),(w,h,7),r,1.3,6,front)

    def cutout(slot, outline, y):
        # Sagome viste lungo Y. Tutti gli inserti hanno spessore proprio.
        area = sum(x*z1-z*x1 for (x,z),(x1,z1) in zip(outline,outline[1:]+outline[:1]))
        if area<0:
            outline.reverse()
        m.loft(slot,[[(x,d,z) for x,z in outline] for d in (y+2,y)],False)
    for j in range(13):
        a = (j-6)*.18
        r = 65+10*(j%2)
        m.rod(gold,(41+41*sin(a),-16,143+41*cos(a)),(41+r*sin(a),-16,143+r*cos(a)),1.1,7)
    for mat,r,d in [(gold,38,-18),(piping,34,-19)]:
        m.rod(mat,(41,d+2,143),(41,d,143),r,56)
    hills=[(-123,110),(-81,146),(-46,119),(-14,162),(22,121),(44,133),(67,114),(89,153),(123,117)]
    cutout(velvet,hills+[(123,76),(-123,76)],-22)
    for i in range(1,len(hills),2):
        x,z=hills[i]
        cutout(gold,[(x,z),(x+9,z-22),hills[i+1]],-23)
    cutout(wood,[(-123,92),(-62,109),(-16,83),(26,108),(61,85),(91,121),(123,93),(123,77),(-123,77)],-24)
    for i in range(8):
        z=33+5*i
        span=57-abs(4-i)*4
        m.rod(gold if i%2 else "MI_Smalto",(-103+i*7,-18,z),(22-span*.3,-18,z),.75,6)
        m.rod(piping if i%2 else gold,(42-span*.5,-18,z),(42+span*.5,-18,z),1.2,6)
        m.rod(gold,(80,-18,z),(113-i*3,-18,z),.6,6)
    cutout(gold,[(-82,78),(-69,155),(-55,155),(-44,78)],-27)
    cutout(wood,[(-81,78),(-69,155),(-64,155),(-64,78)],-28)
    for z in (91,110,129):
        m.box(black,(-58,-29,z),(3,7,1),rotation=front)
    m.box(lamp,(-62,-27,164),(14,16,6),2,.5,2,front)
    for z in (156,172):
        m.box(gold,(-62,-30,z),(25,3,2),rotation=front)
    cutout(gold,[(-78,174),(-62,189),(-46,174)],-30)
    for x,z in [(-107,184),(-31,211),(-6,172),(112,188),(-86,203)]:
        cutout(lamp,[(x,z+5),(x+1,z+1),(x+4,z),(x+1,z-1),(x,z-5),(x-1,z-1),(x-4,z),(x-1,z+1)],-17)
    m.collision((0,-6,125),(297,18,246))
    return m.finish(name, 6600)


if __name__ == "__main__":
    export_static(__file__, build)
