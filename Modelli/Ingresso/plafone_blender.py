"""103 · Inventario e totali prima della costruzione. Una voce per sessione, fotografie e
brief prima di modellare. Sempre Blender MCP, anche per varianti, appoggi ed esportazione.
Qualità da primo piano per tutte le parti. UE e gioco a foyer finito e su richiesta esplicita.
Viste Cycles di studio del ritorno FBX. Quote delle camere in metri.
"""
import bpy
import sys
import runpy
import json
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/103'
OUT.mkdir(exist_ok=True,parents=True)
CLOUD=runpy.run_path(str(HERE/'nuvola_blender.py'))
STUDIO=CLOUD['STUDIO']
BASE=STUDIO['STUDIO']
NAME='SM_Plafone'
VIEWS={
    '01-plafoniera': ((.621,-1.277,-1.024),(0,0,-.076),48,1504,1296),
    '02-dorso': ((-.576,-.946,1.43),(0,0,-.044),48,1408,1280),
    '03-diffusore': ((0,-.001,-1.406),(0,0,-.117),51,1392,1392),
    '04-stella': ((.078,-.196,-.425),(0,0,-.126),46,1264,1152),
    '05-angolo': ((.579,-.437,-.333),(.339,-.349,-.116),51,1144,1200),
    '06-ghiera': ((.424,-.421,-.207),(.3665,-.3665,-.122),72,1136,1080),
    '07-oblo': ((-.107,-.671,-.146),(0,-.39,-.062),45,1376,1008),
    '08-costa': ((.173,-.477,-.035),(.064,-.395,-.062),62,1232,1080),
    '09-filo': ((.548,-.522,-.052),(.287,-.386,-.061),59,1376,1024),
    '10-battuta': ((-.142,-.364,.247),(-.26,-.26,-.004),51,1224,1088),
    '11-presa': ((-.119,-.161,.264),(0,0,-.003),53,1160,1112),
    '12-dissipatore': ((.289,-.461,.22),(.077,-.294,-.006),43,1312,1016),
    '13-profilo': ((.451,-1.537,-.261),(0,0,-.068),48,1656,868),
    '14-ventaglio': ((-.208,-.408,-.299),(-.245,-.243,-.123),51,1216,1120),
}


def finish(mat):
    CLOUD['BASE']['finish'](mat)
    key=mat.name.split(' · ')[-1].split('.')[0]
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    if key=='MI_Opale':
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(.891,.759,.583,1)
        bs.inputs['Emission Color'].default_value=(1,.738,.427,1)
        bs.inputs['Emission Strength'].default_value=1.48
        bs.inputs['Metallic'].default_value=.092
        bs.inputs['Roughness'].default_value=.206
        bs.inputs['Coat Weight'].default_value=.51
        CLOUD['gradient'](mat,bs.inputs['Emission Strength'],[
            (0,1.56),(.11,1.56),(.23,.41),(.83,.41),(1,.58)])
    if key=='MI_Metallo':
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(.032,.053,.056,1)
        bs.inputs['Metallic'].default_value=.71
        bs.inputs['Roughness'].default_value=.325
        bs.inputs['Coat Weight'].default_value=.197


def display(sc,obj,source=None):
    bpy.context.window.scene=sc
    if source:
        for i,mat in enumerate(source.data.materials):
            obj.data.materials[i]=mat
    else:
        BASE['ensure_maps']()
        for mat in obj.data.materials:
            finish(mat)
    sc.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        sc.cycles.device='GPU'
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=5
    sc.cycles.adaptive_threshold=.015
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - High Contrast'
    sc.world=bpy.data.worlds.new('103 · Ambiente')
    sc.world.color=(.126,.196,.223)
    def link(key,data,pos,target):
        ob=bpy.data.objects.new('103 · '+key,data)
        sc.collection.objects.link(ob)
        ob.location=pos
        BASE['aim'](ob,Vector(target))
        return ob
    for key,pos,power,w,h,color,mirror in (
        ('Vetro',(-.327,-.633,-.893),23,.909,.54,(1,.868,.721),False),
        ('Riflesso',(.81,-.29,-.536),14,.28,1.03,(1,.724,.434),True),
        ('Taglio',(-.74,-.51,.123),24,.193,.589,(.678,.816,1),True),
        ('Fascia',(-.141,.694,-.369),11,.973,.13,(1,.892,.723),True),
        ('Piastra',(-.34,.4,.866),31,1.072,.912,(.86,.932,1),False),
        ('Rimando',(.461,-.118,.807),12,.283,1.229,(1,.852,.677),True)):
        data=bpy.data.lights.new('103 · '+key,'AREA')
        data.shape='RECTANGLE'
        data.energy=power
        data.color=color
        data.size=w
        data.size_y=h
        lamp=link(key,data,pos,(0,0,-.071))
        lamp.visible_glossy=mirror
    for key,(pos,target,mm,_,_) in VIEWS.items():
        data=bpy.data.cameras.new('103 · '+key)
        data.lens=mm
        data.sensor_fit='HORIZONTAL'
        data.clip_start=.0008
        link(key,data,pos,target)['view']=key
    pictures(sc,[])


def tune(sc,i):
    sc.view_settings.exposure={2:.29,7:-.78,8:-.79,9:-.81,10:-.28,11:-.37,12:.05,
                               13:-.82,14:-1.43}.get(i,-1.08)
    node=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
    node.inputs[0].default_value=(.105,.171,.187,1)
    if not any(o.get('bounce') for o in sc.objects):
        data=bpy.data.lights.new('103 · Riflettore del bordo','AREA')
        data.shape='RECTANGLE'
        data.size=1.192
        data.size_y=.636
        data.color=(1,.904,.769)
        lamp=bpy.data.objects.new(data.name,data)
        sc.collection.objects.link(lamp)
        lamp['bounce']=True
    for o in sc.objects:
        if o.get('bounce'):
            o.location=(.688,-.878,-.243)
            o.data.energy=4 if i in (7,8,9,13) else 2
            BASE['aim'](o,Vector((0,-.3,-.08)))
        if o.type=='LIGHT' and o.name.startswith('103 · Fascia'):
            o.visible_glossy=i not in (1,3,None)
        if o.type=='LIGHT' and o.name.startswith('103 · Taglio'):
            o.data.energy=7 if i in (7,8,9,13) else 18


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
    STUDIO['save'](OUT,'Plafone',[sc,fb])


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
        sc,obj=STUDIO['assemble'](NAME,OUT,'103')
        qa=runpy.run_path(str(HERE/'controllo_plafone.py'))
        report=qa['roundtrip'](sc)
        fb=complete(sc,obj,report)
        pictures(fb,shots)
        return report
    finally:
        bpy.context.window.scene=old
        sys.path[:]=paths
