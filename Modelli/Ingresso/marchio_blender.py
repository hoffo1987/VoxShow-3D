"""093 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.

Usare da runpy nella sessione collegata. Nessuna scena esistente viene azzerata.
"""
from pathlib import Path
import runpy
import json
import sys
import bpy

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Saved/093'
OUT.mkdir(exist_ok=True,parents=True)
NAME = 'SM_VoxShow'
STUDIO = runpy.run_path(str(HERE/'studio_setto.py'))

# Posizioni in metri, focale e dimensioni finali in pixel.
VIEWS={
    '01-marchio': ((.44,-3.39,.368),(0,-.013,0),61,1740,1110),
    '02-retro': ((-.53,3.54,.34),(0,.0,0),62,1568,1048),
    '03-spia': ((.258,-.467,.213),(0,-.026,.108),77,1260,1140),
    '04-mirino': ((.052,-1.23,.134),(.002,-.02,.108),63,1288,1296),
    '05-scritta': ((-.302,-1.691,-.213),(-.028,-.022,-.306),45,1820,886),
    '06-ritorno': ((-.114,-.632,.465),(-.366,-.024,.28),64,1280,1056),
    '07-piedini': ((-.375,.224,.364),(-.69,.004,.293),60,1276,988),
    '08-angolo': ((.669,-.374,.641),(.809,-.01,.429),57,1132,1092),
    '09-taglio': ((-1.566,-2.085,-1.08),(-.112,-.016,-.025),39,1560,1080),
    '10-posteriore': ((-.354,.243,-.27),(-.535,.0,-.322),63,1152,968),
    '11-fronte': ((0,-3.62,0),(0,0,0),65,1632,1032),
    '12-fianco': ((1.02,-.195,.296),(.655,-.017,.193),54,1332,1024),
}
REAR={2,7,10}
WALL=.2/1.03


def studio(s,original=None):
    STUDIO['setup'](s,NAME,WALL,VIEWS,original)
    pictures(s,[])


def pictures(s,views,quick=False):
    STUDIO['pictures'](s,views,VIEWS,REAR,OUT,quick)


def run(views=()):
    previous=bpy.context.window.scene
    try:
        source,obj=STUDIO['assemble'](NAME,OUT,'093')
        studio(source)
        qa=runpy.run_path(str(HERE/'controllo_marchio.py'))
        info=qa['roundtrip'](source)
        fb=bpy.data.scenes[info['scena']]
        studio(fb,source)
        STUDIO['save'](OUT,'Marchio',[source,fb])
        pictures(fb,views)
        return info
    finally:
        bpy.context.window.scene=previous
