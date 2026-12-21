"""Blender MCP, dopo verde_studi_blender.py. Set fotografico dell'angolo lettura 02 e 03."""
from importlib import import_module
from math import radians
from pathlib import Path
import sys
import traceback

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'Saved'/'075'
MAPS = ROOT/'Saved'/'Modelli'/'fbx'
sys.path.insert(0,str(ROOT/'Modelli'))
gallery = bpy.context.scene
source = gallery.objects['SM_PiantaMonstera']
if any(m.name.startswith('MI_') and m.name.split('.')[0] not in
       {'MI_Gres','MI_GresFicus','MI_GresSansevieria','MI_GresMonstera','MI_GresPalma','MI_Palma','MI_Sansevieria',
        'MI_Ficus','MI_Monstera'} for m in bpy.data.materials):
    raise RuntimeError("Partire dalla sola tavola delle specie")
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = 'VoxShow · Angolo lettura 02'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = gallery.cycles.device
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new("Tramonto")
scene.world.color = (.042,.059,.084)
scene.render.resolution_x,scene.render.resolution_y = 1920,1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.filepath = str(OUT/'Studio-02.png')


def point(obj,target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def softbox(name,pos,target,power,size,rgb):
    lamp = bpy.data.lights.new(name,'AREA')
    lamp.shape = 'DISK'
    lamp.size = size
    lamp.energy = power
    lamp.color = rgb
    obj = bpy.data.objects.new(name,lamp)
    scene.collection.objects.link(obj)
    obj.location = pos
    point(obj,target)


def surface(key,atlas):
    mat = bpy.data.materials.get("MI_"+key)
    if not mat:
        return
    ref = bpy.data.materials['MI_Gres'].copy()
    ref.name = '02 · '+key
    nodes = ref.node_tree.nodes
    bs = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    for n in nodes:
        if n.type=='TEX_IMAGE':
            path = MAPS/n.image.name.replace('T_Gres_',f'T_{atlas}_')
            n.image = bpy.data.images.load(str(path),check_existing=True)
            if 'Tinta' not in path.name:
                n.image.colorspace_settings.name='Non-Color'
    if key=='Paralume':
        bs.inputs['Emission Color'].default_value=(1.,.51,.19,1.)
        bs.inputs['Emission Strength'].default_value=.79
    if key=='OttoneLettura':
        bs.inputs['Metallic'].default_value=.86
    if key in ('Ciniglia','Bordino','Plaid'):
        bs.inputs['Sheen Weight'].default_value=.16
        bs.inputs['Sheen Tint'].default_value=(.51,.28,.14,1.)
    for obj in scene.objects:
        for slot in obj.material_slots:
            if slot.material==mat:
                slot.material=ref


def mount(key,x,y,z,yaw=0):
    # Le quote di VoxDemoRoom sono in centimetri, con Y invertita rispetto a Blender.
    name = 'SM_'+key
    view = bpy.context.preferences.view
    localize = view.use_translate_new_dataname
    try:
        view.use_translate_new_dataname = False
        obj = import_module("Stanze."+name).build(name)
    finally:
        view.use_translate_new_dataname = localize
    obj.location = x*.01,-y*.01,z*.01
    obj.rotation_euler.z = radians(-yaw)
    for part in list(scene.objects):
        if part.name.startswith('UCX_'):
            part.hide_render=True
            part.hide_viewport=True
    return obj


def assemble():
    plant = source.copy()
    scene.collection.objects.link(plant)
    plant.location = (3.58,-2.07,.003)
    plant.rotation_euler.z = radians(71)
    # Per le sole piante l'esportatore inverte Y prima di produrre l'FBX.
    plant.scale=(.91,-.91,.91)
    palm = gallery.objects['SM_PiantaPalma'].copy()
    scene.collection.objects.link(palm)
    palm.location = (3.53,-2.04,.003)
    palm.rotation_euler.z = radians(48)
    palm.scale = (.9,-.9,.9)
    palm.hide_render = palm.hide_viewport = True
    # Fondale di studio arretrato oltre il divano, pavimento alla quota di gioco.
    back = next(o for o in gallery.objects if o.name.startswith('Fondale')).copy()
    scene.collection.objects.link(back)
    back.location=(0,-2.60,-.01)
    back.rotation_euler.z=radians(180)
    mount('Lettura',347,298,.3)
    mount('ParquetStudio',0,0,0)
    yield 'Lampada e rovere'
    couch = mount('Divano',211,317,.3,180)
    for k,x,y,z,yaw in [('Seduta',-36,10.5,26,0),('Seduta',36,10.5,26,0),
                        ('Cuscino',-45,14,44.5,-9),('Guanciale',43,18,44.2,-20)]:
        mount(k,x,y,z,yaw).parent=couch
    yield 'Sedute e cuscini'
    table = mount('Tavolino',213,188,.3,-3)
    for k,x,y,z,yaw in [('Rivista',-16,-1,42.12,171),('Libro',12,3,42.12,189),
                        ('Tazza',33,-6,42.12,-26),('Piattino',-38,0,42.12,0),
                        ('Frollino',-41,-.5,43.93,-35),('Frollino',-35,.5,43.93,45)]:
        mount(k,x,y,z,yaw).parent=table
    yield 'Tavolino e accessori'
    for k in ('Piantana','Paralume','OttoneLettura'):
        surface(k,'Piantana')
    for k in ('Ciniglia','Plaid','Radica','Frolla','Rivista','Libro','RovereStudio'):
        surface(k,k)
    surface('Bordino','Ciniglia')
    for key,color in [('Ebano',(.043,.013,.008)),('Acero',(.68,.35,.114)),('Petrolio',(.019,.134,.15)),
                      ('Cacao',(.07,.012,.005)),('Legno',(.134,.047,.021)),('Ocra',(.66,.244,.04))]:
        mat = bpy.data.materials.get('MI_'+key)
        if mat:
            bs = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value=(*color,1)
    cam = bpy.data.objects.new('Lettura 02',bpy.data.cameras.new('Lettura 02'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.location=(.22,1.58,1.52)
    point(cam,(2.50,-2.53,.772))
    cam.data.lens=45
    softbox('Seta',(3.47,-2.98,1.19),(2.98,-2.7,.1),28,.38,(1.,.51,.21))
    softbox('Luce indiretta',(3.47,-3.,1.62),(3.3,-4.38,1.52),29,.39,(1.,.61,.32))
    softbox('Finestra',(.8,-.4,2.95),(2.3,-2.6,.68),136,2.8,(1.,.82,.65))
    softbox('Luce fredda',(4.20,-.35,2.15),(3.3,-2.27,.68),66,1.8,(.56,.80,1.))
    softbox('Contorno',(1.73,-3.96,2.4),(2.24,-2.12,.8),74,1.36,(1.,.63,.32))
    bpy.context.view_layer.update()
    yield 'Scena pronta'
    bpy.ops.render.render(write_still=True,scene=scene.name)
    yield 'Studio 02'
    plant.hide_render = plant.hide_viewport = True
    palm.hide_render = palm.hide_viewport = False
    scene.render.filepath = str(OUT/'Studio-03.png')
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=scene.name)
    palm.hide_render = palm.hide_viewport = True
    plant.hide_render = plant.hide_viewport = False
    scene.render.filepath = str(OUT/'Studio-02.png')
    yield 'Fine'


steps = assemble()
def advance():
    if bpy.context.scene!=scene:
        return 1.
    with (OUT/'lettura.log').open('a',encoding='utf-8') as log:
        try:
            log.write(next(steps)+'\n')
            return .55
        except StopIteration:
            return None
        except Exception:
            log.write(traceback.format_exc())
            return None


bpy.app.timers.register(advance,first_interval=.6)
