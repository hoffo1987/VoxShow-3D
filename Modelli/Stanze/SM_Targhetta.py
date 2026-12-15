"""Targa portanome con due superfici libere per i widget numero e nome."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    # Piastra a due gradini e spalle arrotondate. Il telaio rimane
    # dietro ai due campi scrivibili, entrambi sul piano Y = −1,275 cm.
    m.box("MI_Metallo", (0, .35, 6), (44, 12, 2.5), 1.8, .45, 3, front)
    m.box("MI_Ottone", (-15.8, -1, 6), (9.5, 9.5, .55), 1, .2, 2, front)
    m.box("MI_Ottone", (5.1, -.92, 6), (31.22, 10.36, .44), 1.36, .14, 2, front)
    m.box("MI_Avorio", (5.1, -1.16, 6), (30.4, 9.5, .23), 1, .09, 2, front)
    # Il portacartoncino è a scorrimento. Due linguette, avvitate al
    # profilo, trattengono i lati corti senza coprire lo spazio del testo.
    for x in (-10.76, 21.08):
        m.box("MI_Metallo", (x, -1.01, 6), (.88, 6.87, .43), .31, .12, 1, front)
        for z in (3.4, 8.6):
            m.rod("MI_Ottone", (x, -1.18, z), (x, -1.265, z), .22, 8)
    for x in (-17, 17):
        m.box("MI_Metallo", (x, 1.76, 6), (3, 6, .68), .62, rotation=front)
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
