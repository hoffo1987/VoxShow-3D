"""100 · Prima inventario numerato e totali. Una voce per sessione. Fotografie e brief
prima di modellare. Sempre Blender tramite MCP, anche per le varianti. Ogni parte
da primo piano. Unreal e partita soltanto a foyer finito e su richiesta esplicita.
Studio Cycles, materiali privati e viste della mesh rientrata dall’FBX.
"""
import bpy
import sys
import json
import runpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/100'
OUT.mkdir(exist_ok=True,parents=True)
BASE=runpy.run_path(str(HERE/'portone_blender.py'))
STUDIO=BASE['STUDIO']
NAME='SM_Quinte'

VIEWS={
    '01-quinte': ((-6.49,-13.75,-13.05),(.72,-.03,1.82),41,1680,1440),
    '02-dorso': ((10,-12,16),(1.41,-.04,1.32),40,1680,1456),
    '03-applique': ((.11,1.34,1.78),(-.29,3.015,1.77),63,1024,1856),
    '04-manica': ((-.06,2.77,2.156),(-.29,3.012,2.313),64,1152,1216),
    '05-piede': ((-.58,2.705,1.06),(-.29,3.005,1.185),62,1160,1208),
    '06-boiserie': ((-1.583,.724,1.65),(-3.02,3.03,1.57),39,1088,1664),
    '07-pettine': ((-2.737,2.655,2.74),(-3.086,3.044,2.906),51,1248,1056),
    '08-isola': ((1.27,-.312,.79),(1.61,2.09,3.02),31,1488,1096),
    '09-fascia': ((-.12,1.93,2.485),(-.49,2.56,2.99),48,1240,1104),
    '10-distanziale': ((-.225,1.225,3.328),(-.53,1.7,3.117),78,1192,1112),
    '11-plafoniera': ((5.812,-.896,1.037),(5.74,0,3.09),53,1248,1104),
    '12-opale': ((5.739,.132,2.563),(5.418,-.137,3.066),60,1224,1104),
    '13-montanti': ((7.46,4.55,1.54),(3.75,4.55,1.57),32,1184,1120),
    '14-vestibolo': ((-3.407,-.9,1.49),(-4.92,2.042,1.61),42,1184,1568),
    '15-ritorno': ((-2.324,2.024,.391),(-3.486,3.027,.272),55,1248,1128),
    '16-fermo': ((-4.38,2.312,3.126),(-4.182,2.098,3.034),56,1176,1032),
}

CAPTIONS=[
    'Il foyer visto da sotto. Le due file di isole accompagnano chi entra verso il bivio.',
    'Il retro dei sedici pannelli. Sul dorso delle quattro isole si vedono le prese a soffitto.',
    'L’applique sul pannello di noce e feltro che fiancheggia il trittico.',
    'Il manicotto superiore con la presa sul piano fresato e il vetro scanalato.',
    'L’attacco inferiore visto di fianco. La piastra ha una vite a taglio per lato.',
    'Il risvolto in noce, con le creste di ottone a passo variabile.',
    'L’ultima fila di viti e il listello di chiusura.',
    'L’isola acustica sopra il tavolo. Le doghe disegnano l’onda sul feltro.',
    'Il raccordo del profilo luminoso, i bottoni e i profili di ottone.',
    'Sul retro, un distanziale con spallamento tra il pannello e il controsoffitto.',
    'Luce del marchio. Due corone di vetro a coste e una rosa a quattro punte.',
    'Gli indici, i fissaggi e la sezione del vetro sotto la ghiera.',
    'Coppia di montanti ai lati dell’insegna, prima di posare il disegno al centro.',
    'Il rivestimento del vestibolo visto dalla soglia.',
    'Il raccordo fra la parete del portone e la fiancata.',
    'Una delle trentadue barre posteriori di appoggio sulla muratura.',
]


def finish(mat):
    key=mat.name.split(' · ')[-1].split('.')[0]
    BASE['finish'](mat)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    if key=='MI_Opale':
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(.934,.711,.466,1)
        bs.inputs['Roughness'].default_value=.23
        bs.inputs['Coat Weight'].default_value=.46
        bs.inputs['Emission Color'].default_value=(1,.592,.31,1)
        bs.inputs['Emission Strength'].default_value=1.38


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
            o.location.z+=1.51
            o.location.x*=1.71
            o.location.y*=1.43
            o.data.energy*=2.83
            o.data.size*=1.56
            o.data.size_y*=1.65
            STUDIO['STUDIO']['aim'](o,Vector((0,0,1.51)))
    balance(sc)
    pictures(sc,[])


def balance(sc):
    for o in sc.objects:
        if o.type=='LIGHT' and o.name.startswith('Setto'):
            o.data.energy*=.53
    for target,pos,power,w,h in (
        ((5.74,0,3.11),(5.15,-1.37,1.65),166,.72,2.12),
        ((5.74,0,3.11),(6.76,.66,1.88),109,.37,1.94),
        ((2,4.52,1.5),(6.21,4.42,3.52),392,3.42,2.21),
        ((2,-4.52,1.5),(6.21,-4.42,3.52),392,3.42,2.21),
        ((5.75,0,2.73),(6.71,.15,5.25),320,3.95,2.69),
        ((-4.87,2.05,1.6),(-5.3,-1.04,2.65),265,2.18,3.46),
        ((-4.,2.,1.62),(-5.32,4.51,2.32),451,2.13,3.51),
        ((-4.,-2.,1.62),(-5.32,-4.51,2.32),451,2.13,3.51)):
        light=bpy.data.lights.new('100 · Softbox','AREA')
        light.energy=power
        light.shape='RECTANGLE'
        light.size=w
        light.size_y=h
        lamp=bpy.data.objects.new(light.name,light)
        sc.collection.objects.link(lamp)
        lamp.location=pos
        STUDIO['STUDIO']['aim'](lamp,Vector(target))
    background=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
    background.inputs[0].default_value=(.105,.157,.157,1)
    sc.view_settings.exposure=-.69


def island_key(sc,active):
    # La luce radente del salotto taglierebbe l'isola in diagonale.
    key=next((ob for ob in sc.objects if ob.get("island_key")),None)
    if not key:
        data=bpy.data.lights.new('100 · Isola','AREA')
        data.shape='RECTANGLE'
        data.size=1.36
        data.size_y=1.99
        data.color=(1,.945,.871)
        data.energy=62
        key=bpy.data.objects.new('100 · Isola',data)
        key["island_key"]=True
        sc.collection.objects.link(key)
        key.location=(.524,1.506,1.472)
        STUDIO['STUDIO']['aim'](key,Vector((1.61,2.09,3.0)))
    key.hide_render=not active
    for o in sc.objects:
        if o.name.startswith("Setto · Schiarita"):
            o.hide_render=active


def pictures(sc,shots,quick=False):
    bpy.context.window.scene=sc
    for i in [*shots,None]:
        name=next(k for k in VIEWS if i is None or k.startswith(f'{i:02}-'))
        island_key(sc,i==8)
        for o in sc.objects:
            if o.name.startswith("Setto · Riflesso"):
                o.hide_render=i==13
            if o.name.startswith("Setto · Controluce"):
                o.hide_render=i==14
            if o.get('wall'):
                o.hide_render=i!=13
                o.hide_set(i!=13)
                o.location.x=3.76
                o.rotation_euler.z=1.570796327
        sc.camera=next(ob for ob in sc.objects if ob.get('view')==name)
        source,target,sc.camera.data.lens,w,h=VIEWS[name]
        sc.camera.location=source
        STUDIO['STUDIO']['aim'](sc.camera,Vector(target))
        sc.render.resolution_x,sc.render.resolution_y=w,h
        sc.render.resolution_percentage=29 if quick and i else 100
        sc.cycles.samples=3 if quick and i else 9
        back=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
        back.inputs[0].default_value=(.105,.157,.157,1)
        sc.view_settings.exposure=-.69
        if i in (11,12):
            sc.view_settings.exposure=-.87
        for lamp in sc.objects:
            if lamp.type=='LIGHT' and lamp.name.startswith('100 · Softbox'):
                if abs(lamp.location.x-5.15)<.02:
                    lamp.data.energy=41
                    lamp.data.size=.37
                if abs(lamp.location.x-6.76)<.02:
                    lamp.data.energy=26
                    lamp.data.size=.126
                if abs(lamp.location.x-6.21)<.02:
                    lamp.data.energy=208
        sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+name+'.png'))
        if i:
            bpy.ops.render.render(write_still=True,scene=sc.name)


def save(sc,fb):
    for scene in (sc,fb):
        pictures(scene,[])
    STUDIO['save'](OUT,'Quinte',[sc,fb])
    captions=[['100/'+label,caption] for label,caption in zip(VIEWS,CAPTIONS,strict=True)]
    (OUT/'didascalie.json').write_text(json.dumps(captions,indent=2,ensure_ascii=False),encoding='utf-8')


def complete(sc,obj):
    display(sc,obj)
    validation=runpy.run_path(str(HERE/'controllo_quinte.py'))
    report=validation['roundtrip'](sc)
    fb=bpy.data.scenes[report['scena']]
    mesh,=fb.objects
    display(fb,mesh,obj)
    save(sc,fb)
    return fb,report


def run(shots=()):
    old=bpy.context.window.scene
    paths=sys.path[:]
    try:
        sc,obj=STUDIO['assemble'](NAME,OUT,'100')
        fb,report=complete(sc,obj)
        pictures(fb,shots)
        return report
    finally:
        bpy.context.window.scene=old
        sys.path[:]=paths
