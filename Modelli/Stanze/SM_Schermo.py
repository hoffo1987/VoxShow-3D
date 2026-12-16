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
    m.rod(dark, (-121.2, -3.44, 138.67), (121.2, -3.44, 138.67), 1.12, 32)
    # Frontale ad arco rialzato sui terminali. La scanalatura scura
    # separa la carenatura dal sottile bordo di passaggio della tela.
    m.box(brass, (0, -4.33, 139.17), (238, .82, .68), .38, .22, 4, front)
    for sign in (-1, 1):
        m.box(dark, (116.6*sign,-4.18,138.79), (8.48,2.11,1.19), .96, .44, 5, front)
        m.rod(brass, (116.6*sign,-4.71,138.79), (116.6*sign,-4.88,138.79), .57, 16)
    # Listello antiriflesso inclinato sopra la tela.
    m.box(dark, (0, -4.28, 137.93), (240, .45, .72), .16, .11, 3, (109, 0, 0))
    for side in (-1, 1):
        m.box(dark, (side*121.55, -.16, 138.76), (1.9, 8.04, 2.48), .72, .45, 6)
        m.rod(brass, (side*120.3, -3.44, 138.5), (side*121.04, -3.44, 138.5), 1.05, 32)
        m.collar(brass, (side*122.48, -.51, 138.73), (1, 0, 0), .87, .57, .41, 32)
        m.rod(dark, (side*122.4, -.51, 138.73), (side*122.76, -.51, 138.73), .54, 6)
        m.box(dark, (side*77, 3.64, 130.3), (10, 15, 1.12), 1.64, .41, 3, front)
        m.box(dark, (side*77, .98, 136.86), (6.4, 5.86, 1.68), .78, .35, 3)
        for z in (125.1, 133.6):
            m.rod(brass, (side*77, 3.26, z), (side*77, 2.92, z), .81, 10)
        # Morsetti di fine corsa e fune di tensione. Il tirante passa davanti
        # al bordo nero, lasciando libero l'intero fotogramma.
        for z in (2.12, 138.12):
            m.box(dark, (side*121.34, -3.71, z), (2.46, 3.32, 1.68), .68, .47, 5, front)
            m.collar(brass, (side*121.34, -4.55, z), (0, 1, 0), .76, .46, .22, 24)
            m.rod(dark, (side*121.34, -4.48, z), (side*121.34, -4.73, z), .44, 6)
        m.rod(dark, (side*121.6, -3.89, 1.89), (side*121.6, -3.89, 138), .31, 16)
        # Tenditore con due controdadi, fra il primo e il secondo occhiello.
        m.tube(dark, [(side*121.6, -3.89, z, r) for z, r in (
            (14, .43), (14.61, .65), (20.39, .65), (21, .43))], 12)
        for z in (14.18, 20.82):
            m.tube(brass, [(side*121.6, -3.89, z+dz, .68)
                           for dz in (-.41,.41)], 6, smooth=False)
        m.rod(brass, (side*120.27, -3.46, 2.71), (side*120.27, -3.46, 137.29), .12, 10)
        for i in range(7):
            z = 7+21*i
            m.box(dark, (side*121.21, -3.85, z), (1.58, 3.38, .98), .53, .26, 3, front)
            m.collar(brass, (side*121.34, -4.34, z), (0, 1, 0), .46, .26, .14, 14)
            m.rod(dark, (side*121.34, -4.29, z), (side*121.34, -4.49, z), .25, 6)
            for gap in (-1.34, 1.34):
                m.rod(brass, (side*120.97, -4.29, z+gap), (side*121.78, -4.29, z+gap), .084, 6)
        m.rod(brass, (side*120.4, -3.23, 1.74), (side*121.2, -3.23, 1.74), .76, 16)
        m.tube(dark, [(side*121, -3.23, 1.74, .82), (side*122.1, -3.23, 1.74, .82),
                      (side*122.5, -3.23, 1.74, .53)], 16)
    m.rod(dark, (-121.1, -3.23, 1.55), (121.1, -3.23, 1.55), .94, 32)
    m.rod(brass, (-119, -4.15, 1.72), (119, -4.15, 1.72), .25, 16)
    for sign in (-1, 1):
        for x in (4.38, 114, 117):
            m.collar(brass, (sign*x, -3.23, 1.45), (1, 0, 0), 1.04, .83, 1.19, 20)
    # Linguetta sagomata a trapezio. Il bordo basso della presa fissa lo zero locale.
    start = len(m.vertices)
    m.tube(brass, [(-4.2, -3.73, 1.82, .22), (-4, -4.18, .92, .22), (-3.46, -4.51, .42, .22),
                   (-2.96, -4.55, .34, .22), (2.96, -4.55, .34, .22), (3.46, -4.51, .42, .22),
                   (4, -4.18, .92, .22), (4.2, -3.73, 1.82, .22)], 16)
    m.tube(dark, [(x, -4.55, .34, r) for x, r in (
        (-2.65, .3), (-2.48, .41), (-2.23, .42), (2.23, .42), (2.48, .41), (2.65, .3))], 18)
    bottom = min(v.z for v in m.vertices[start:])
    for v in m.vertices[start:]:
        v.z -= bottom
    return m.finish(name, 14500)


if __name__ == "__main__":
    export_static(__file__, build)
