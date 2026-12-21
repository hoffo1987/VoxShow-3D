"""Rivestimenti interni dello studio. In Blender il vano si apre verso −Y."""

import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from tappezzeria_studio import Walls, lining
from zoccolatura_studio import baseboard, corners, surround


def build(name):
    m = Walls()
    for side in range(4):
        lining(m,side)
        corners(m,side)
        baseboard(m,side)
        if side==0:
            surround(m)
        m.finish_side(side)
    # I vani di AVoxDoor e AVoxStudioWindow restano aperti. Il gioco
    # mantiene la collisione a carico dei muri della pianta.
    for side in (-1,1):
        m.collision((439*side,60,160),(2,900,320))
    m.collision((0,509,160),(876,2,320))
    for a,b,lo,hi in ((-438,-55,0,320),(-55,55,220,320),(55,82,0,320),
                      (82,344,0,117),(82,344,239,320),(344,438,0,320)):
        m.collision(((a+b)*.5,-389,(lo+hi)*.5),(b-a,2,hi-lo))
    return m.complete(name)


def assemble(name,fabric_folder):
    from finiture_pareti_studio import generate
    generate(fabric_folder)
    return build(name)


if __name__=="__main__":
    export_model(__file__,assemble,with_textures=True)
