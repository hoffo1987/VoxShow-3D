"""Modulo fonoassorbente rivestito. La gola illumina il tessuto verso il basso."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, 1.59, 50), (60, 100, 1.82), 1.66, .52, 6, front)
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
    m.box("MI_LED", (0, -.54, 94.42), (56.8, 1.91, .94), .79, .18, 6)
    m.box("MI_Metallo", (0, -.83, 97.31), (59.82, 3.44, 5.22), .74, .24, 6)
    m.box("MI_Metallo", (0, -2.16, 94.79), (59.5, .76, 1.21), .31, .19, 5)
    # Fascia in noce e sottile feritoia luminosa continua, con due terminali.
    m.box("MI_Legno", (0, -2.81, 97.56), (58.54, 3.8, 1.03), .87, .31, 5, front)
    m.box("MI_Ottone", (0, -2.78, 95.33), (56.71, .21, .74), .09, .055, 4, front)
    m.box("MI_LED", (0, -2.37, 94.06), (55.8, .36, .51), .16, .08, 4, front)
    for side in (-1, 1):
        m.box("MI_Metallo", (side*29.12, -.63, 93.54), (1.36, 3, 3.45), .36, .19, 5)
        m.rod("MI_Ottone", (side*27.5, -3.27, 97.5), (side*27.5, -3.42, 97.5), .43, 20)
        m.rod("MI_Metallo", (side*27.5, -3.38, 97.5), (side*27.5, -3.47, 97.5), .2, 6)
        # Cucitura in rilievo su entrambi i lati della tela.
        for i in range(63):
            z = 4.4+i*1.34
            x = side*27.4
            m.tube("MI_Parete", [(x,-1.89,z,.092), (x,-2.14,z+.18,.092),
                                 (x,-2.14,z+.77,.092), (x,-1.89,z+.93,.092)], 6)
    # Diffusore a stecche sulle fasce laterali. Il centro resta assorbente.
    # Profondità differenziate e giunto arretrato alla base dei listelli.
    for side in (-1, 1):
        for i, depth in enumerate((.95, 1.43, 1.13)):
            x = side*(24.5-i*3.86)
            m.box("MI_Metallo", (x, -2.37, 46.5), (2.91, 85.1, .53), .91, .19, 5, front)
            m.box("MI_Legno", (x, -2.51-depth/2, 46.5),
                  (2.54, 84.61, depth), .82, .36, 6, front)
    return m.finish(name, 18000)


if __name__ == "__main__":
    export_static(__file__, build)
