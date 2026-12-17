"""Doppia uscita acustica con battute, guarnizioni, visori e maniglioni."""
from math import cos, sin, tau, pi
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

gold, wood, gun, light = "MI_Ottone", "MI_Noce", "MI_Metallo", "MI_Opale"
baize, ink, enamel = "MI_Parete", "MI_Tela", "MI_Smalto"


def build(name):
    m = Model()

    def panel(mat,x,y,z,w,h,d,r=0):
        m.box(mat,(x,y,z),(w,h,d),r,min(d*.26,r*.42),3,(90,0,0))

    panel(wood,0,0,127,226,254,12,8)
    panel(gun,0,-6,121,207,242,5,4)
    for s in (-1,1):
        cx=s*50
        panel(baize,cx,-9,119,98,238,6,3)
        panel(wood,cx,-13,118,92,226,3,3)
        panel(gun,cx,-14,165,32,89,5,4)
        panel(gold,cx,-17,165,28,85,3,3)
        panel(ink,cx,-19,165,24,81,3,2)
        for s1 in (-1,1):
            for s2 in (-1,1):
                m.rod(gun,(cx+s1*13,-18,165+s2*39),(cx+s1*13,-20,165+s2*39),.72,8)
        for dx in (-34,34):
            panel(gun,cx+dx,-21,103,10,19,8,2)
            m.rod(gold,(cx+dx,-31,103),(cx+dx,-20,103),3.7)
        m.rod(gold,(cx-38,-31,103),(cx+38,-31,103),3.3,18)
        m.rod(wood,(cx-29,-31,103),(cx+29,-31,103),3.75,18)
        panel(gold,cx,-18,13,91,23,2,2)
        panel(gun,cx,-19.2,13,87,19,1,1.8)
        for z in range(7,22,4):
            panel(gold,cx,-20,z,78,1.2,1.3,.5)
        panel(gold,s*108,-8,122,4,244,6,1.4)
        # Paio di cerniere, paracolpi, riscontro e chiudiporta con braccio snodato.
        for z in (29,120,212):
            m.rod(gold,(s*99,-16,z-7),(s*99,-16,z+7),1.85,12)
            m.collar(gun,(s*99,-16,z),(0,0,1),2,1.6,4,12)
            for dx in (-3.5,3.5):
                panel(gold,s*99+dx,-15,z,5,13,1.3,.8)
                for dz in (-4,4):
                    m.rod(gun,(s*99+dx,-16.3,z+dz),(s*99+dx,-15,z+dz),.44,6)
        panel(gun,cx,-18,224,43,10,7,2)
        panel(gold,cx,-22,224,40,8.5,2,1.6)
        m.rod(gun,(cx+s*13,-19,226),(cx+s*13,-19,234),2.15,12)
        m.rod(gold,(cx+s*13,-19,233),(cx-s*11,-29,236),1.6,12)
        m.rod(gold,(cx-s*11,-29,236),(cx-s*32,-15,244),1.5,12)
        m.rod(gun,(cx-s*11,-29,233),(cx-s*11,-29,239),2.1,12)
        for i in range(3):
            panel(gun,cx,-15.5,44+2*i,53,.81,1,.35)
    panel(gun,0,-15,256,123,29,6,3)
    m.collision((0,-4,126),(219,16,252))
    return m.finish(name,24500)


if __name__ == "__main__":
    export_static(__file__,build)
