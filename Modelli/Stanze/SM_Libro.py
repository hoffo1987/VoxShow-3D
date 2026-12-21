"""VOX. Tela impressa, canaletto, capitelli bicolori e nastro di seta."""

import sys
from math import cos, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import export_model
from legatoria import BRASS, IVORY, RUST, TEAL, Binding


def headbands(m):
    # Il cordoncino segue lo stondamento del dorso. I fili si alternano in coppie.
    for sign in (-1,1):
        def core(z):
            return -8.763-.347*sqrt(max(0,1-((z-1.5)/1.21)**2)),sign*11.59,z
        m.tube(TEAL,[(*core(.336+i*.097),.094) for i in range(25)],12)
        for k in range(30):
            z = .406+k*.075
            strand = []
            for j in range(12):
                a = -.19*tau+j*tau/12
                x,y,h = core(z+.073*j/12)
                strand.append((x+.094*cos(a),y+sign*.094*sin(a),h,.039))
            m.tube(IVORY if k%4 >= 2 else RUST, strand,6)


def ribbon(m):
    # Nastro in sbieco con doppia cimosa e taglio a coda di rondine.
    profile = [(-.48,.0),(-.427,.0),(-.34,.0),(0,.0),(.34,.0),(.427,.0),(.48,.0)]
    profile += [(x,.036) for x,_ in reversed(profile)]
    start = len(m.faces)
    rows = []
    for i in range(12):
        t = i/11
        row = []
        for x,h in profile:
            extent = (1-abs(x)/.48)*.177*t**4
            row.append((4.83+x+.33*t,-11.15-.834*t+extent,
                        1.48-.21*t**2+h+.055*t*x+.021*cos(x*8)))
        rows.append(row)
    m.loft(RUST,rows,False)
    for i in range(11):
        for j in (0,5,7,12):
            m.surface[start+i*len(profile)+j] = ("MI_Ocra",False)


def corners(m):
    # Due pieghe esterne della lamiera fanno presa sul piatto, anche sotto.
    outline = [(8.17,11.947),(9.404,10.713),(9.489,10.82),
               (9.489,11.722),(9.448,11.857),(9.35,11.931),
               (9.213,11.978),(8.277,11.978)]
    for sign in (-1,1):
        for bottom in (False,True):
            def height(z):
                return 3-z if bottom else z
            loops = []
            for z,shrink in ((2.659,.09),(2.681,0),(2.957,0),(2.978,.033)):
                ring = [(9.12+(x-9.12)*(1-shrink),sign*(11.623+(y-11.623)*(1-shrink)),height(z))
                        for x,y in outline]
                loops.append(ring[::sign])
            m.loft(BRASS,loops[::-1] if bottom else loops,False)
            for x,y in ((8.796,11.714),(9.214,11.296)):
                m.tube(BRASS,[(x,sign*y,height(z),r) for z,r in
                              ((2.967,.062),(2.987,.075),(3,.044))],12)


def build(name, fabric_folder=None):
    if fabric_folder:
        from edizioni import generate
        generate(fabric_folder,name)
    m = Binding(True)
    m.cover()
    m.pages()
    headbands(m)
    ribbon(m)
    corners(m)
    m.collision((0,0,1.5), (19,24,3))
    return m.finish(name, 39000)


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
