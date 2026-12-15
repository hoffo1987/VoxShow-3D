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
    m.box(dark, (0, -3.2, 70), (244, 136.6, .48), .8, .14, 3, front)
    m.box("MI_Schermo", (0, -3.47, 70), (240, 135, .2), rotation=front)
    # Tamburo sopra il bordo, chiuso da flange e viti. Due staffe a L sulla parete.
    m.box(dark, (0, -.16, 138.76), (242, 7.72, 2.48), 2.1, 1.04, 4)
    m.rod(dark, (-121.2, -3.44, 138.5), (121.2, -3.44, 138.5), .93, 16)
    for side in (-1, 1):
        m.box(dark, (side*121.55, -.16, 138.76), (1.9, 8.04, 2.48), .72, .45, 3)
        m.rod(brass, (side*120.3, -3.44, 138.5), (side*121.04, -3.44, 138.5), 1.05, 16)
        m.box(dark, (side*77, 3.64, 130.3), (10, 15, 1.12), 1.64, .41, 3, front)
        m.box(dark, (side*77, .98, 136.86), (6.4, 5.86, 1.68), .78, .35, 3)
        for z in (125.1, 133.6):
            m.rod(brass, (side*77, 3.26, z), (side*77, 2.92, z), .81, 10)
        # Cordino del bordo e contrappeso con due ghiere a vista.
        m.rod(dark, (side*121.6, -3.37, 1.78), (side*121.6, -3.37, 138.25), .31, 8)
        m.rod(brass, (side*120.4, -3.23, 1.74), (side*121.2, -3.23, 1.74), .76, 16)
        m.tube(dark, [(side*121, -3.23, 1.74, .82), (side*122.1, -3.23, 1.74, .82),
                      (side*122.5, -3.23, 1.74, .53)], 16)
    m.rod(dark, (-121.1, -3.23, 1.74), (121.1, -3.23, 1.74), .69, 20)
    # Linguetta sagomata a trapezio. Il bordo basso della presa fissa lo zero locale.
    start = len(m.vertices)
    m.tube(brass, [(-4.2, -3.3, 1.82, .22), (-4, -3.3, .92, .22), (-3.46, -3.3, .31, .22),
                   (-2.96, -3.3, .22, .22), (2.96, -3.3, .22, .22), (3.46, -3.3, .31, .22),
                   (4, -3.3, .92, .22), (4.2, -3.3, 1.82, .22)], 8)
    bottom = min(v.z for v in m.vertices[start:])
    for v in m.vertices[start:]:
        v.z -= bottom
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
