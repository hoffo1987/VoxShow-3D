"""Due posti. Cuscini a profilo bombato e cordoncino sul bordo."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def build(name):
    m = Model()
    cloth = "MI_Ocra"
    m.box("MI_Metallo", (0, 0, 5), (166, 72, 10), 8, 1.9)
    m.box(cloth, (0, 0, 17), (188, 88, 20), 11, 6, 4)
    m.box(cloth, (0, 32, 45), (186, 23, 62), 9, 7, 4)
    for side in (-1, 1):
        m.box(cloth, (83*side, -2, 40), (22, 85, 49), 10, 8, 5)
        x = 36*side
        m.box(cloth, (x, -11, 34), (71.8, 68, 20), 10, 8, 5)
        m.box(cloth, (x, -11, 33), (72.15, 68.5, .95), 10, .45, 4)
        start = len(m.vertices)
        m.box(cloth, (x, 19, 58), (71.5, 55, 22), 11, 9, 6, (78, 0, 0))
        for v in m.vertices[start:]:
            v.y += .002*(v.x-x)**2
        m.collision((83*side, 0, 53), (22, 84, 21))
    m.collision((0, -1, 21), (185, 85, 42))
    m.collision((0, 25, 63), (144, 32, 42))
    return m.finish(name, 5000)


if __name__ == "__main__":
    export_static(__file__, build)
