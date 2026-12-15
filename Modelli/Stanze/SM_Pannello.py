"""Modulo fonoassorbente rivestito. La gola illumina il tessuto verso il basso."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, 1.59, 50), (60, 100, 1.82), .92, .23, 1, front)
    # L'imbottitura è tesa sui bordi. Ai lati si appiattisce e rientra
    # lungo due cuciture sottili. Al centro resta libera per il colore.
    half = [(0, -2.44), (12, -2.39), (23, -2.33), (26.26, -2.26),
            (26.94, -2.18), (27.27, -2.01), (27.54, -2.01), (27.89, -2.15),
            (28.61, -2.09), (29.27, -1.78), (29.63, -1.22), (29.77, -.41)]
    edge = [(-x, y) for x, y in half[:0:-1]] + half
    edge += [(29.59, .93), (-29.59, .93)]
    levels = [(.24, .922, .35), (.48, .956, .66), (1.01, .986, .87),
              (2, .998, .96), (4.4, 1, 1), (88.32, 1, 1), (90.56, .998, .97),
              (91.74, .987, .85), (92.52, .962, .60), (92.84, .928, .31)]
    m.loft("MI_Parete", [[(x*s, y*t if y < 0 else y, h) for x, y in edge]
                         for h, s, t in levels])
    # Il diffusore è visibile dal basso ma schermato dalla visiera quando
    # si guarda frontalmente. La fascia arretrata evita una riga di fuoco.
    m.box("MI_LED", (0, -.54, 95.05), (56.8, 1.91, .94), .79, .18, 2)
    m.box("MI_Metallo", (0, -.83, 97.31), (59.82, 3.44, 5.22), .74, .24, 2)
    m.box("MI_Metallo", (0, -2.16, 94.11), (59.5, .76, 1.97), .31)
    for side in (-1, 1):
        m.box("MI_Metallo", (side*29.12, -.63, 93.54), (1.36, 3, 3.45), .36, steps=1)
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
