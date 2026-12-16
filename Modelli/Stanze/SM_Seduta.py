"""Cuscino del divano. Origine sulla base, sotto il centro della seduta."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SM_Divano import Model, cushion, export_static


def build(name):
    m = Model()
    cushion(m, (0, 0, 8.8), (71.8, 68, 19.2), seat=True)
    m.collision((0, 0, 9), (72, 67, 18))
    return m.finish(name, 17000)


if __name__ == "__main__":
    export_static(__file__, build)
