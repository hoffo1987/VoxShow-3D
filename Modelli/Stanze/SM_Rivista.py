"""RULLO n. 03 · Il traghetto. Copertina piegata con due punti metallici."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import export_model
from legatoria import Binding


def build(name, fabric_folder=None):
    if fabric_folder:
        from edizioni import generate
        generate(fabric_folder,name)
    m = Binding(False)
    m.cover()
    m.pages()
    # I due ponti serrano i fogli penetrando nella piega della copertina.
    for y in (-7.16,7.16):
        m.tube("MI_Alluminio", [(x,y+dy,.54+.013*dy,.033) for x,dy in (
            (-10.75,-.683),(-10.905,-.683),(-10.94,-.675),(-10.956,-.654),
            (-10.961,-.601),(-10.961,.601),(-10.956,.654),(-10.94,.675),
            (-10.905,.683),(-10.75,.683))],10)
    m.collision((0,0,.6), (22,29,1.2))
    return m.finish(name, 19200)


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
