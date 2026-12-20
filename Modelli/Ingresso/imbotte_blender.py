"""099 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Imbotte, pose d’ispezione e immagini dell'FBX.
"""
import bpy
import json
import runpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/107'
OUT.mkdir(exist_ok=True,parents=True)
SET=runpy.run_path(str(HERE/'portone_blender.py'))
STUDIO=SET['STUDIO']
NAME='SM_Imbotte'

VIEWS={
    '01-portale': ((.28,-8.99,1.52),(0,0,1.59),46,1840,1104),
    '02-bivio': ((-2.22,8.35,1.62),(-.225,.023,1.58),40,1696,1072),
    '15-testata': ((0,-3.95,2.25),(0,-.13,2.846),48,1728,756),
    '16-sole': ((-.219,-.891,2.676),(0,-.147,2.8),52,1264,1056),
    '17-angolo': ((2.365,-1.23,2.45),(2.62,-.13,2.772),45,1440,1120),
    '18-ritorno': ((-2.121,1.21,2.34),(-2.436,.115,2.768),46,1312,1024),
    '03-curva': ((-1.756,-1.41,2.104),(-2.39,-.08,2.396),53,1336,1224),
    '04-fregio': ((2.624,-.542,2.435),(2.479,-.13,2.513),64,1224,1184),
    '05-chiave': ((-.393,-1.605,2.281),(0,-.078,2.631),56,1496,864),
    '06-stella': ((.221,-.46,2.568),(.024,-.141,2.631),68,1232,1096),
    '07-piede': ((-2.123,-.719,.357),(-2.584,-.083,.193),59,1072,1392),
    '08-ventaglio': ((-2.683,-.479,.145),(-2.586,-.132,.099),61,1256,1152),
    '09-interno': ((2.045,.244,.234),(2.494,.001,.114),67,1200,1152),
    '10-luce': ((2.291,-.483,1.093),(2.588,-.136,1.025),63,1064,1384),
    '11-intradosso': ((-2.11,.302,1.648),(-2.285,.033,2.42),45,1352,1120),
    '12-fianco': ((-2.952,.741,1.295),(-2.602,0,1.36),39,1024,1680),
    '13-sotto': ((2.343,-.48,-.344),(2.598,0,.052),54,1216,1048),
    '14-dorso': ((2.93,1.12,3.187),(2.365,.04,2.411),52,1352,1128),
}


def finish(mat):
    key=mat.name.split(' · ')[-1].split('.')[0]
    if key=='MI_Opale':
        STUDIO['finish'](mat,'MI_Ocra')
        bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        color=(.924,.525,.289,1)
        bs.inputs['Base Color'].default_value=mat.diffuse_color=color
        bs.inputs['Emission Color'].default_value=color
        bs.inputs['Emission Strength'].default_value=1.24
        bs.inputs['Roughness'].default_value=.28
    else:
        SET['finish'](mat)
        if key=='MI_Metallo':
            bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value=(.041,.033,.026,1)


def display(s,obj,source=None):
    bpy.context.window.scene=s
    if source:
        for i,mat in enumerate(source.data.materials):
            obj.data.materials[i]=mat
    else:
        STUDIO['STUDIO']['ensure_maps']()
        for mat in obj.data.materials:
            finish(mat)
    SET['stage'](s,VIEWS)
    for o in s.objects:
        if o.type=='LIGHT':
            o.location.x*=1.33
            o.data.energy*=1.27
            STUDIO['STUDIO']['aim'](o,Vector((0,0,1.49)))
        if o.name.startswith('096 · Piano di appoggio'):
            o['studio_floor']=True
    s.world.color=(.061,.132,.149)
    pictures(s,[])


def pictures(sc,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=sc
        for i in [*shots,None]:
            name=next(k for k in VIEWS if i is None or k.startswith(f'{i:02}-'))
            sc.camera=next(ob for ob in sc.objects if ob.get('view')==name)
            sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][-2:]
            sc.render.resolution_percentage=33 if quick and i else 100
            sc.cycles.samples=4 if quick and i else 9
            for ob in sc.objects:
                if ob.get('studio_floor'):
                    ob.hide_render=i==13
            sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+name+'.png'))
            if i:
                bpy.ops.render.render(write_still=True,scene=sc.name)
    finally:
        bpy.context.window.scene=old


def complete(sc,ob):
    qa=runpy.run_path(str(HERE/'controllo_imbotte.py'))
    report=qa['roundtrip'](sc)
    fb=bpy.data.scenes[report['scena']]
    mesh,=fb.objects
    qa['bridges'](sc,fb)
    display(sc,ob)
    display(fb,mesh,ob)
    STUDIO['save'](OUT,'Imbotte',[sc,fb])
    return report


def run(shots=()):
    old=bpy.context.window.scene
    try:
        sc,ob=STUDIO['assemble'](NAME,OUT,'107')
        report=complete(sc,ob)
        pictures(bpy.data.scenes[report['scena']],shots)
        return report
    finally:
        bpy.context.window.scene=old
