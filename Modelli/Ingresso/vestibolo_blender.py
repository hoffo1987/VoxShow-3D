"""098 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Posa dei tre FBX dopo i controlli individuali. Assi locali del portone, quote in cm.
"""
import bpy
import json
import runpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
SAVED=HERE.parents[1]/'Saved'
OUT=SAVED/'098'
STAGE=runpy.run_path(str(HERE/'anta_blender.py'))
STUDIO=STAGE['STUDIO']['STUDIO']
VIEWS={
    '19-vestibolo': ((-.324,-6.37,1.56),(0,.03,1.514),55,1680,1520),
    '20-invito': ((.078,-3.43,1.472),(0,.16,1.341),50,1424,1544),
    '21-attraverso': ((-.254,-1.06,1.574),(.022,1.845,1.421),34,1600,1440),
}


def reference(number,name):
    names=json.loads((SAVED/number/'set.json').read_text(encoding='utf-8'))
    return next(ob for ob in bpy.data.scenes[names[1]].objects if ob.name.startswith(name))


def surround():
    """Riferimenti di posa di VoxFoyer, esclusi dagli FBX."""
    m=STUDIO['private_model']()()
    m.box('MI_Schermo',(0,128.55,.12),(242,157,.23))
    for j in range(-12,13):
        m.box('MI_Petrolio',(0,128.55+6*j,.29),(238,2.5,.18),.085,.04,2)
    for side in (-1,1):
        m.box('MI_Noce',(157*side,25.55,111),(106,3,222))
        m.box('MI_Ottone',(109*side,27.55,111),(2.4,1.4,222))
        m.box('MI_Noce',(206*side,133.55,8),(7,232,16))
        m.box('MI_Petrolio',(side*216,139.55,155),(10,230,310))
        m.box('MI_Petrolio',(side*157.5,14.55,111),(107,20,222))
    m.box('MI_Petrolio',(0,14.55,266),(422,20,88))
    m.box('MI_Noce',(0,25.55,265),(421,3,86))
    m.box('MI_Ottone',(0,27.55,226),(421,1.4,2.4))
    m.box('MI_Miele',(0,27.55,233),(421,1.4,1.3))
    m.box('MI_Schermo',(0,129.55,315),(422,250,10))
    m.box('MI_Miele',(0,130.55,309),(278,156,3))
    m.box('MI_Petrolio',(0,259.55,155),(422,10,310))
    ob=m.finish('098 · Riscontri del vestibolo',50000)
    for mat in ob.data.materials:
        mat.name=mat.name.replace('083 · ','098 · Vano · ')
        STAGE['SET']['finish'](mat)
    light=bpy.data.lights.new('098 · Soffitto','AREA')
    light.shape='RECTANGLE'
    light.energy=112
    light.size=2.87
    light.size_y=1.63
    light.color=(1,.879,.709)
    lamp=bpy.data.objects.new('098 · Plafoniera',light)
    lamp.location=(0,1.3955,2.85)
    bpy.context.scene.collection.objects.link(lamp)


def balance(stage):
    # Quinte neutre all'esterno del vano. Attenuare le riflessioni dei pannelli
    # dello studio per lasciare visibile la fibra sul retro dei montanti.
    m=STUDIO['private_model']()()
    m.box('MI_Petrolio',(0,4.50,366),(560,.10,112))
    for sign in (-1,1):
        m.box('MI_Petrolio',(sign*245.5,14.55,155),(69,20,310))
    ob=m.finish('098 · Fondo di studio',128)
    mat=ob.data.materials[0]
    mat.name='098 · Quinte · MI_Petrolio'
    STAGE['SET']['finish'](mat)
    for o in stage.objects:
        if o.type=='LIGHT' and o.location.y>0:
            o.visible_glossy=False
        if o.name.startswith('098 · Riscontri del vestibolo'):
            for mat in o.data.materials:
                if 'MI_Miele' in mat.name:
                    bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                    bsdf.inputs['Emission Strength'].default_value=1.44
    stage.view_settings.exposure=-1.05


def make():
    old=bpy.context.window.scene
    try:
        fixed=reference('096','SM_Portone')
        leaf=reference('097','SM_AntaIngresso')
        glass=reference('098','SM_Bussola')
        stage=bpy.data.scenes.new('098 · Portone e vestibolo')
        bpy.context.window.scene=stage
        STAGE['SET']['stage'](stage,VIEWS)
        stage.collection.objects.link(fixed.copy())
        dawn=glass.copy()
        dawn.location=(0,2.5445,0)
        stage.collection.objects.link(dawn)
        for side in (-1,1):
            o=leaf.copy()
            o.location=(-side*1.0218,.061,0)
            o.scale=(side,1,1)
            o['side']=side
            stage.collection.objects.link(o)
        STAGE['SET']['swing_keys'](stage)
        surround()
        balance(stage)
        # Cercare il punto di massima sporgenza su tutta la traiettoria.
        import numpy as np
        verts=np.array([v.co[:] for v in leaf.data.vertices])*100
        x,y,_=verts.T
        peak=np.where((x>=0)&(y>=0),np.hypot(x,y),np.maximum(x,y))
        end=6.1+float(peak.max())
        front=254.45+min(v.co.y for v in glass.data.vertices)*100
        back=254.45+max(v.co.y for v in glass.data.vertices)*100
        assert front>207.05 and front>end and abs(back-254.55)<.001
        meta=dict(scena=stage.name,fondo_cm=round(back,4),fronte_cm=round(front,4),
                  corsa_massima_cm=round(end,4),gioco_minimo_cm=round(front-end,4),
                  distanza_pedana_cm=round(front-207.05,4))
        (OUT/'vestibolo.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
        render(stage,[])
        bpy.data.libraries.write(str(OUT/'Vestibolo.blend'),{stage},fake_user=True,compress=True)
        return meta
    finally:
        bpy.context.window.scene=old


def render(stage,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=stage
        for n in [*shots,None]:
            name=next(k for k in VIEWS if not n or k.startswith(str(n)+'-'))
            stage.camera=next(ob for ob in stage.objects if ob.get('view')==name)
            stage.render.resolution_x,stage.render.resolution_y=VIEWS[name][-2:]
            stage.render.resolution_percentage=33 if quick and n else 100
            stage.cycles.samples=4 if quick and n else 12
            stage.frame_set({20:64,21:91}.get(n,83))
            stage.render.filepath=str(OUT/(('prova-' if quick and n else '')+name+'.png'))
            if n:
                bpy.ops.render.render(write_still=True,scene=stage.name)
    finally:
        bpy.context.window.scene=old
