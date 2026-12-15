"""Spia indipendente dalla luce d'ambiente. Lettere costruite senza font esterni."""

import sys
from pathlib import Path
from math import atan2, degrees, hypot

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    front = (90, 0, 0)
    m.box("MI_Metallo", (0, .65, 8), (49, 16, 6.7), 2.7, 1.3, 3, front)
    m.box("MI_InOnda", (0, -2.95, 8), (46, 13, 2.1), 1.8, .6, 3, front)
    # Tratti pieni ricavati da segmenti nel piano XZ. Tutto il testo occupa un unico slot.
    letters = [
        (-17, [[(-2.6, -2.6), (-2.6, 2.6), (-1.6, 3.6), (1.6, 3.6), (2.6, 2.6),
                (2.6, -2.6), (1.6, -3.6), (-1.6, -3.6), (-2.6, -2.6)]]),
        (-9, [[(-2.4, -3.6), (-2.4, 3.6), (2.4, -3.6), (2.4, 3.6)]]),
        (2, [[(-2.9, -3.6), (0, 3.6), (2.9, -3.6)], [(-1.9, -1.5), (1.9, -1.5)]]),
        (8.5, [[(0, -3.6), (0, 3.6)]]),
        (15.5, [[(-2.2, -3.6), (-2.2, 3.6), (1.35, 3.6), (2.4, 2.6),
                 (2.4, 1.1), (1.35, .1), (-2.2, .1)], [(.15, .1), (2.6, -3.6)]])
    ]
    for x, strokes in letters:
        for stroke in strokes:
            for (u, v), (s, t) in zip(stroke, stroke[1:]):
                a = degrees(atan2(t-v, s-u))
                m.box("MI_Avorio", (x+(u+s)/2, -4.06, 8+(t+v)/2),
                      (hypot(t-v, s-u)+1.08, .18, 1.28), rotation=(0, -a, 0))
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
