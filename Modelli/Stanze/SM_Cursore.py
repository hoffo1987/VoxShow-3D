"""Cursore della coppia stereo. L'origine è sulla guida del banco."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import export_model
from canali import Console, fader_cap
from regia import GOLD


def build(name,fabric_folder=None):
    if fabric_folder:
        from banco_ottico import generate
        generate(fabric_folder,False)
    m = Console()
    fader_cap(m,0,0,GOLD)
    return m.complete(name,3000)


if __name__ == "__main__":
    export_model(__file__,build,with_textures=True)
