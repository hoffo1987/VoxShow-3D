"""Vetrata dello studio. Parete opaca più sede per la lastra indipendente."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from divisorio import PANE, Partition, glazing, header, plinth, posts


def build(name,sections=None):
    m=Partition(sections)
    posts(m)
    plinth(m)
    glazing(m)
    header(m)
    for x in (-218.5,218.5):
        m.collision((x,0,160),(12,22,320))
    m.collision((0,0,48.5),(425,17,97))
    m.collision((0,0,99),(452,26,4))
    m.collision((0,0,287),(425,17,66))
    for x in (-208,208):
        m.collision((x,0,177.5),(9,13,153))
    return m.done(name)


def glass(name='SM_LastraRegia'):
    m=Partition()
    m.board(PANE,(0,0,177),(424,153,1.4),.396,.091,steps=8)
    m.collision((0,0,177),(424,1.4,153))
    return m.done(name)


def bake(name,fabric_folder):
    from impiallacciatura import textures
    build(name)
    textures(fabric_folder)


if __name__=='__main__':
    if '--lastra' in sys.argv:
        sys.argv.remove('--lastra')
        export_model('SM_LastraRegia.py',glass)
    else:
        export_model(__file__,bake,with_textures=True)
