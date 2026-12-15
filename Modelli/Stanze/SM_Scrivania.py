"""Piano da 150 cm, due gambe a U, canalina e bordo libero per il morsetto."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Legno", (0, 0, 73), (150, 74, 4), 4.5, 1.4, 5)
    m.box("MI_Metallo", (0, 30, 66.5), (125, 6, 9), 1.5, .6)
    m.box("MI_LED", (0, 33.2, 66.5), (114, .6, 2.4), .25)
    for x in (-64, 64):
        m.box("MI_Metallo", (x, 0, 2.3), (6, 64, 4.6), 2, 1)
        for y in (-29, 29):
            m.box("MI_Metallo", (x, y, 37), (6, 6, 68), 1.8)
            m.box("MI_Ottone", (x, y, 6.2), (6.2, 6.2, 1.6), 1.8)
        m.collision((x, 0, 35.5), (6, 64, 71))
        m.collar("MI_Metallo", (.68*x, 28, 75.15), (0, 0, 1), 4.2, 3.45, .55)
        m.rod("MI_Metallo", (.68*x, 28, 75), (.68*x, 28, 75.16), 3.5, 24)
    m.collision((0, 0, 73), (150, 74, 4))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
