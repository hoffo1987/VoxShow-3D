"""Televisore del ristoro. Cornice avorio e console stereo sotto il pannello 16:9."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    shell, dark, brass, silver = "MI_Avorio", "MI_Metallo", "MI_Ottone", "MI_Alluminio"
    m.box(shell, (0, -3, 44), (138, 88, 8), 5, 1.6, 6, front)
    m.box(dark, (0, -6.9, 47), (132, 76, 1.15), 3.2, .5, 5, front)
    m.box("MI_Schermo", (0, -7.5, 47), (128, 72, .35), rotation=front)
    # Filetto esterno. Il piano video resta sgombro fino ai quattro angoli.
    m.box(brass, (0, -6.9, 47), (132.6, 76.6, .48), 3.5, .2, 5, front)
    m.box(silver, (0, -7.22, 47), (130.2, 74.2, .6), 2.4, .27, 4, front)
    m.box(dark, (0, -7.4, 47), (129.5, 73.5, .32), 1.85, steps=4, rotation=front)

    # Due griglie rastremate a lamelle orizzontali e comandi di volume e sintonia.
    m.box(dark, (0, -6.9, 4.7), (131.5, 6.4, .74), 2.65, .34, 4, front)
    for side in (-1, 1):
        for row in range(-2, 3):
            m.box(silver, (side*39, -7.29, 4.7+.9*row),
                  (48-.64*row**2, .37, .25), .17, steps=2, rotation=front)
        x = 10*side
        m.rod(silver, (x, -7.2, 4.7), (x, -7.54, 4.7), 2.57, 20)
        m.tube(brass, [(x, -7.5, 4.7, 2.24), (x, -8.13, 4.7, 2.24),
                       (x, -8.32, 4.7, 2)], 20)
        m.box(dark, (x+.37*side, -8.33, 5.85), (.28, 1.54, .12),
              .13, steps=2, rotation=(90, 18*side, 0))
    for i, high in enumerate((.9, 1.85, 3, 1.85, .9)):
        m.box(brass, ((i-2)*1.12, -7.32, 4.7), (.63, high, .3), .29, steps=2, rotation=front)

    # Calotta di raffreddamento, piastra a muro e due perni orizzontali.
    m.box(dark, (0, .7, 44), (92, 48, 3), 5, 1.4, 4, front)
    for x in (-34, 34):
        for i in range(-4, 5):
            m.box(shell, (x + 1.65*i, 2.21, 44), (.6, 18, .46),
                  .29, steps=2, rotation=front)
    m.box(dark, (0, 6.8, 44), (42, 33, 2), 3, .7, 3, front)
    for x in (-13, 13):
        m.box(dark, (x, 4, 44), (4.5, 4.4, 26), 1.6, .65)
        m.rod(silver, (x-3, 4, 44), (x+3, 4, 44), 3.3, 20)
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
