"""Pannello acustico modulare. La luce radente ha un suo diffusore dietro la gola."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    m.box("MI_Metallo", (0, 1.2, 50), (60, 2.6, 100), .7)
    m.box("MI_Parete", (0, -.8, 48), (59.6, 95.5, 3.4), 2.2, .9, 3, (90, 0, 0))
    m.box("MI_LED", (0, -.55, 96.1), (58, 1.7, 1.2), .7)
    m.box("MI_Metallo", (0, -2.1, 95), (59.8, .9, 3.4), .3)
    return m.finish(name, 1000)


if __name__ == "__main__":
    export_static(__file__, build)
