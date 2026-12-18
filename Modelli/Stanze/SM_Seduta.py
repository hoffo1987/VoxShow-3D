"""Seduta del divano. Origine alla base e volume cinematico alto 18 cm."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SM_Divano import Upholstery, cushion, export_model, generate


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder)
    m = Upholstery()
    cushion(m, (0,0,9), (71.89,68,18.62), seat=True)
    m.collision((0,0,9), (72,67,18))
    return m.finish(name, 46000)


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
