"""102 · Prima inventario numerato e totali. Una voce per sessione, fotografie e brief
prima di modellare. Sempre Blender via MCP, anche per le varianti. Ogni parte da
primo piano. UE e partita solo a foyer finito e su richiesta esplicita.
Studio Cycles della nuvola. Le foto definitive provengono dall'FBX reimportato.
"""
import bpy
import sys
import runpy
import json
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/102'
OUT.mkdir(exist_ok=True,parents=True)
BASE=runpy.run_path(str(HERE/'quinte_blender.py'))
STUDIO=BASE['STUDIO']
NAME='SM_NuvolaIngresso'

VIEWS={
    '01-nuvola': ((.47,-2.43,-4.741),(0,-.209,-.118),43,1696,1272),
    '02-dorso': ((-.842,-2.814,4.),(0,-.117,-.067),41,1568,1216),
    '03-onda': ((0,-.63,-3.499),(0,-.094,-.14),33,1568,1216),
    '04-stella': ((1.674,-1.321,-.523),(1.389,-.903,-.104),60,1256,1152),
    '05-doghe': ((-.597,-.999,-.586),(-.266,-.298,-.172),44,1352,1128),
    '06-asola': ((-1.279,-.08,-.269),(-1.098,-.264,-.157),52,1376,1064),
    '07-presa': ((.049,-.224,-.1511),(0,-.26,-.1517),42,1264,1104),
    '08-vite': ((.076,-.355,-.292),(0,-.268,-.18),63,1224,1184),
    '09-costa': ((-1.785,-1.195,-.202),(-1.38,-1.058,-.064),48,1360,1088),
    '10-opale': ((-.548,-1.251,-.022),(-.271,-1.204,-.026),63,1368,1040),
    '11-rosone': ((1.28,-.601,.087),(1.15,-.78,.004),45,1208,1088),
    '12-attacco': ((.286,-.269,.259),(0,0,.001),45,1216,1120),
    '13-feritoie': ((-1.434,-.545,.31),(-.939,-.068,.004),45,1328,1104),
    '14-ritmo': ((.735,.682,-.251),(.96,.59,-.163),45,1176,1360),
    '15-profilo': ((2.859,-4.866,-1.252),(0,0,-.084),44,1744,880),
}
CAPTIONS=[
    'La nuvola dal basso. Le quattro stelle riprendono la chiave luminosa del portale.',
    'Sul retro, le otto battute, il raccordo centrale e i due coperchi ventilati.',
    'L’onda a diciannove doghe di rovere e noce contro l’opale.',
    'Stella a quattro punte in rilievo. Due filetti d’ottone incorniciano il feltro petrolio.',
    'La lunghezza cambia da una doga all’altra. Due bottoni segnano le estremità di ciascuna.',
    'La traversa scura attraversa la sede ricavata nella lastra. Il vetro non sostiene il peso del legno.',
    'Fra doga e vetro si vedono la traversa e la boccola. Restano 5,9 mm fra vetro e legno.',
    'La testa a taglio e la rondella sono allineate alla boccola sull’altro lato della doga.',
    'I due gradini della fascia in noce seguono i quattro angoli del telaio.',
    'Sul lato del soffitto le coste di vetro raccolgono la luce fra due profili.',
    'Rosone posteriore ribassato. La battuta scura arriva a 316,1 cm dal pavimento.',
    'La presa centrale siede su una piastra a quattro viti.',
    'Le tredici feritoie del coperchio sono passanti. Si vede il fondo del carter.',
    'La venatura prosegue sulla punta arrotondata della doga, oltre il bottone d’ottone.',
    'Vista radente dal fianco. I sostegni rimangono arretrati sul dorso.',
]


def finish(mat):
    BASE['finish'](mat)
    adjust(mat)


def adjust(mat):
    key=mat.name.split(' · ')[-1].split('.')[0]
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    if key=='MI_Opale':
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(.88,.665,.433,1)
        bs.inputs['Emission Color'].default_value=(1,.673,.367,1)
        bs.inputs['Emission Strength'].default_value=.97
        bs.inputs['Metallic'].default_value=.16
        gradient(mat,bs.inputs['Emission Strength'],[(0,.97),(.72,.97),(.75,.26),(1,.26)])
        bs.inputs['Coat Weight'].default_value=.43
        bs.inputs['Roughness'].default_value=.173
    elif key=='MI_Metallo':
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(.032,.041,.045,1)
        bs.inputs['Roughness'].default_value=.423
        bs.inputs['Metallic'].default_value=.35
        # Finitura satinata delle placche sul fondo verniciato. Solo per lo studio.
        gradient(mat,bs.inputs['Base Color'],[
            (0,(.025,.034,.041)),(.79,(.026,.035,.041)),(.941,(.049,.067,.077)),
            (.958,(.177,.198,.216)),(.964,(.19,.221,.24)),(.973,(.067,.096,.107)),
            (.994,(.114,.152,.168)),(1,(.056,.087,.096))])


def gradient(mat,socket,palette):
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    def add(kind):
        label='102 · '+kind
        block=nodes.get(label) or nodes.new('ShaderNode'+kind)
        block.name=label
        return block
    axis=add('SeparateXYZ')
    link(add('TexCoord').outputs['Generated'],axis.inputs[0])
    ramp=add('ValToRGB')
    link(axis.outputs['Z'],ramp.inputs['Fac'])
    points=ramp.color_ramp.elements
    while len(points)>1:
        points.remove(points[-1])
    for i,(p,c) in enumerate(palette):
        entry=points.new(p) if i else points[0]
        entry.position=p
        entry.color=(*(c if isinstance(c,tuple) else (c,c,c)),1)
    link(ramp.outputs['Color'],socket)


def tune(sc,i):
    rear=i in (2,11,12,13)
    sc.view_settings.exposure=-.79 if rear else (-1.36 if i in (5,8,14) else -1.03)
    for o in sc.objects:
        if o.type=='LIGHT':
            o.visible_glossy=not (rear and o.location.z>.3 or
                i in (1,3,5,8,14,15,None) and o.location.z<-1.87)
            if o.name.startswith('102 · Riflettore') and abs(o.location.z)<.2:
                p,t,power,w,h={
                    7:((.074,-.25,-.15175),(0,-.26,-.1518),.067,.0033,.028),
                    10:((-.063,-1.417,-.025),(-.271,-1.204,-.029),1.52,.025,.137),
                }.get(i,((-1.04,-2.137,.005),(-.4,-1.2,-.038),37,.072,1.55))
                o.location=p
                o.data.energy=power
                o.data.size=w
                o.data.size_y=h
                STUDIO['STUDIO']['aim'](o,Vector(t))
            if o.name.startswith('Setto · Finestra'):
                o.data.energy=175


def display(sc,obj,source=None):
    bpy.context.window.scene=sc
    if source:
        for i,mat in enumerate(source.data.materials):
            obj.data.materials[i]=mat
    else:
        STUDIO['STUDIO']['ensure_maps']()
        for mat in obj.data.materials:
            finish(mat)
    STUDIO['stage'](sc,0,VIEWS)
    for o in sc.objects:
        if o.get('wall'):
            o.hide_render=True
            o.hide_set(True)
        if o.type=='LIGHT':
            # Il set verticale originale diventa un banco per la vista dal basso.
            x,y,z=o.location
            o.location=(x*1.17,-z*1.26,y*1.28-.11)
            STUDIO['STUDIO']['aim'](o,Vector((0,0,-.077)))
    balance(sc)
    pictures(sc,[])


def balance(sc):
    sc.view_settings.exposure=-.71
    node=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
    node.inputs[0].default_value=(.092,.142,.159,1)
    for o in sc.objects:
        if o.type!='LIGHT':
            continue
        if o.name.startswith('Setto · Pannello'):
            o.data.energy=31
        if o.name.startswith('Setto · Riempimento'):
            o.data.energy=107
        if o.name.startswith('Setto · Controluce'):
            o.data.energy=223
        if o.name.startswith('Setto · Schiarita'):
            o.data.energy=106
    for target,pos,power,w,h,color in (
        ((1.17,-.78,.01),(1.97,-.78,1.235),128,.41,1.76,(1,.891,.784)),
        ((1.15,.84,-.121),(1.52,2.1,-.966),74,.369,1.57,(1,.789,.578)),
        ((-.4,-1.2,-.038),(-1.04,-2.137,.005),37,.072,1.55,(1,.832,.629)),
        ((.43,-.62,-.09),(-.68,.74,-2.03),97,1.54,1.37,(.832,.91,1))):
        light=bpy.data.lights.new('102 · Riflettore','AREA')
        light.energy=power
        light.shape='RECTANGLE'
        light.size=w
        light.size_y=h
        light.color=color
        lamp=bpy.data.objects.new(light.name,light)
        sc.collection.objects.link(lamp)
        lamp.location=pos
        STUDIO['STUDIO']['aim'](lamp,Vector(target))


def pictures(sc,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=sc
        for i in [*shots,None]:
            name=next(k for k in VIEWS if i is None or k.startswith(f'{i:02}-'))
            cam=next(o for o in sc.objects if o.get('view')==name)
            sc.camera=cam
            pos,target,mm,w,h=VIEWS[name]
            cam.location=pos
            cam.data.lens=mm
            STUDIO['STUDIO']['aim'](cam,Vector(target))
            sc.render.resolution_x=w
            sc.render.resolution_y=h
            sc.render.resolution_percentage=31 if quick and i else 100
            sc.cycles.samples=4 if quick and i else 9
            tune(sc,i)
            sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+name+'.png'))
            if i:
                bpy.ops.render.render(write_still=True,scene=sc.name)
    finally:
        bpy.context.window.scene=old


def save(sc,fb):
    for scene in (sc,fb):
        pictures(scene,[])
    STUDIO['save'](OUT,'Nuvola',[sc,fb])
    captions=[['102/'+label,caption] for label,caption in zip(VIEWS,CAPTIONS,strict=True)]
    (OUT/'didascalie.json').write_text(json.dumps(captions,indent=2,ensure_ascii=False),encoding='utf-8')


def complete(sc,obj,report):
    fb=bpy.data.scenes[report['scena']]
    mesh,=fb.objects
    display(sc,obj)
    display(fb,mesh,obj)
    save(sc,fb)
    return fb


def run(shots=()):
    old=bpy.context.window.scene
    paths=sys.path[:]
    try:
        sc,obj=STUDIO['assemble'](NAME,OUT,'102')
        qa=runpy.run_path(str(HERE/'controllo_nuvola.py'))
        report=qa['roundtrip'](sc)
        fb=complete(sc,obj,report)
        pictures(fb,shots)
        return report
    finally:
        bpy.context.window.scene=old
        sys.path[:]=paths
