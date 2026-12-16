"""Isola sospesa su tiranti, guarnizione in feltro e listelli tagliati a onda."""

import sys
from pathlib import Path
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static



def build(name):
    m = Model()
    m.box("MI_Metallo", (0, 0, -14), (218, 117, 5), 14, 1, 5)
    m.box("MI_LED", (0, 0, -12), (216, 115, 2.8), 13, .6, 5)
    m.box("MI_Legno", (0, 0, -18), (222, 121, 8), 15, 1.3, 7)
    m.box("MI_Noce", (0,0,-18.4), (222.4,121.4,1.14),15.2,.35,7)
    m.box("MI_Tela", (0, 0, -21), (216, 115, 4), 12, 1.5, 7)
    m.box("MI_Petrolio", (0, 0, -23), (213, 112, 7), 11, 2.7, 7)
    for s in (-1,1):
        for t in (-1,1):
            m.rod("MI_Metallo", (87*s, 42*t, -12), (87*s, 42*t, 0), .4)
            m.rod("MI_Metallo", (87*s, 42*t, -3), (87*s, 42*t, 0), 2)
    # Una sola onda larga. Alle estremità la curva si spegne prima
    # del cordoncino. La costa in noce raccoglie la luce radente.
    for i in range(-7,8):
        x = i*13.4
        amplitude = math.cos(i*math.pi/14)**2
        length = 38+57*amplitude
        y = 13*math.sin(i*math.pi/7)*(1-amplitude*.64)
        face = 3.84+2.36*amplitude
        wood = "MI_Noce" if abs(i) >= 5 else "MI_Legno"
        for z, width, slot in ((-26.46,face+1.48,"MI_Tela"),(-27.06,face,wood)):
            m.box(slot, (x, y, z), (width,length,1.52),width*.476,.61,4)
        for s in (-1,1):
            end = y+s*(length-face)*.5
            m.rod("MI_Ottone",(x,end,-27.76),(x,end,-27.95),.91,12)
    # Bussola e dado di registro a vista alla radice di ogni tirante.
    for x in (-87, 87):
        for y in (-42, 42):
            m.tube("MI_Metallo", [(x, y, z, r) for z, r in (
                (-11, 2.92), (-10.24, 2.92), (-9.89, 2.55), (-9.21, 1.12))], 16)
            m.tube("MI_Ottone", [(x, y, z, .93) for z in (-9.32, -8.45)], 6, smooth=False)
    # Cordoncino continuo cucito nella stoffa sotto l'isola.
    rings = []
    for side, (sx, sy) in enumerate(((1,1), (-1,1), (-1,-1), (1,-1))):
        for step in range(7):
            a = (side+step/6)*math.pi/2
            rings.append([(95.5*sx+(7.56+.23*math.cos(b))*math.cos(a),
                           45*sy+(7.56+.23*math.cos(b))*math.sin(a), -26.44-.23*math.sin(b))
                          for b in (k*math.tau/6 for k in range(6))])
    m.loft("MI_Tela", rings, closed=True)
    return m.finish(name, 11800)


if __name__ == "__main__":
    export_static(__file__, build)
