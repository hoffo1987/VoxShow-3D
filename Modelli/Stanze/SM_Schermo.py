"""Schermo da proiezione a parete, telo da 240 × 135 cm con barra di tensionamento."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    dark, brass = "MI_Metallo", "MI_Ottone"
    front = (90, 0, 0)
    # Il telo si svolge davanti alla cassa. Nessun elemento invade il 16:9.
    m.box(dark, (0, -3.2, 70), (244, 136.6, .48), .8, .14, 6, front)
    m.box("MI_Schermo", (0, -3.47, 70), (240, 135, .2), rotation=front)
    # Tamburo sopra il bordo, chiuso da flange e viti. Due staffe a L sulla parete.
    m.box(dark, (0, -.16, 138.76), (242, 7.72, 2.48), 2.1, 1.04, 8)
    m.rod(dark, (-121.2, -3.44, 138.5), (121.2, -3.44, 138.5), .93, 32)
    m.box(brass, (0, -4.31, 138.6), (238, .21, .19), .08, .05, 4, front)
    for side in (-1, 1):
        m.box(dark, (side*121.55, -.16, 138.76), (1.9, 8.04, 2.48), .72, .45, 6)
        m.rod(brass, (side*120.3, -3.44, 138.5), (side*121.04, -3.44, 138.5), 1.05, 32)
        m.collar(brass, (side*122.48, -.51, 138.73), (1, 0, 0), .87, .57, .41, 32)
        m.rod(dark, (side*122.4, -.51, 138.73), (side*122.76, -.51, 138.73), .54, 6)
        m.box(dark, (side*77, 3.64, 130.3), (10, 15, 1.12), 1.64, .41, 3, front)
        m.box(dark, (side*77, .98, 136.86), (6.4, 5.86, 1.68), .78, .35, 3)
        for z in (125.1, 133.6):
            m.rod(brass, (side*77, 3.26, z), (side*77, 2.92, z), .81, 10)
        # Cordino del bordo e contrappeso con due ghiere a vista.
        m.rod(dark, (side*121.6, -3.37, 1.78), (side*121.6, -3.37, 138.25), .31, 16)
        for i in range(7):
            z = 7+21*i
            m.box(dark, (side*121.21, -3.6, z), (1.58, 2.87, .32), .42, .14, 6, front)
            m.collar(brass, (side*121.6, -3.72, z), (0, 1, 0), .27, .14, .21, 20)
            m.rod(dark, (side*121.6, -3.67, z), (side*121.6, -3.88, z), .13, 6)
        m.rod(brass, (side*120.4, -3.23, 1.74), (side*121.2, -3.23, 1.74), .76, 16)
        m.tube(dark, [(side*121, -3.23, 1.74, .82), (side*122.1, -3.23, 1.74, .82),
                      (side*122.5, -3.23, 1.74, .53)], 16)
    m.rod(dark, (-121.1, -3.23, 1.74), (121.1, -3.23, 1.74), .69, 32)
    m.rod(brass, (-119, -3.89, 1.72), (119, -3.89, 1.72), .085, 12)
    # Linguetta sagomata a trapezio. Il bordo basso della presa fissa lo zero locale.
    start = len(m.vertices)
    m.tube(brass, [(-4.2, -3.3, 1.82, .22), (-4, -3.3, .92, .22), (-3.46, -3.3, .31, .22),
                   (-2.96, -3.3, .22, .22), (2.96, -3.3, .22, .22), (3.46, -3.3, .31, .22),
                   (4, -3.3, .92, .22), (4.2, -3.3, 1.82, .22)], 16)
    bottom = min(v.z for v in m.vertices[start:])
    for v in m.vertices[start:]:
        v.z -= bottom
    return m.finish(name, 14500)


if __name__ == "__main__":
    export_static(__file__, build)
