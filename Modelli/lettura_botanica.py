"""Ritratto in Blender via MCP, dopo angolo_verde_blender.py e la tavola della singola pianta."""
from math import radians
from pathlib import Path
import traceback

import bpy
from mathutils import Matrix, Vector

# Pose di VoxStudioPlants nelle due ali. Coordinate locali in cm.
portraits = {
    '076 · Ficus Burgundy': ('Ficus','05',359,210,-67,.91),
    '077 · Sansevieria Laurentii': ('Sansevieria','06',368,214,-41,1.02),
    '078 · Monstera Deliciosa': ('Monstera','02',358,207,-71,.91),
    '079 · Palma Elegans': ('Palma','03',353,204,-48,.90),
}
hero = bpy.context.scene
title = globals().get('ritratto',hero.name.split('.')[0])
if title not in portraits:
    raise RuntimeError('Aprire la tavola di una delle piante in elenco')
if not hero.name.startswith(title):
    hero = bpy.data.scenes[title]
species,room,x,y,yaw,scale = portraits[title]
side = 1 if int(room)>4 else -1
OUT = Path(__file__).resolve().parents[1]/'Saved'/title[:3]
corner = bpy.data.scenes['VoxShow · Angolo lettura 02']
plant = next(o for o in hero.objects if o.name.startswith('SM_Pianta'+species))
if bpy.context.mode != 'OBJECT':
    raise RuntimeError('Passare alla modalità oggetto')
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = title[:3]+' · '+species+' in sala'
scene.render.engine = 'CYCLES'
scene.cycles.device = hero.cycles.device
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.resolution_x, scene.render.resolution_y = 1664, 1560
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.world = corner.world
copies = {}
for obj in corner.objects:
    if obj.hide_render or obj.type == 'CAMERA' or obj.name.startswith(('SM_Pianta','UCX_')):
        continue
    copy = obj.copy()
    scene.collection.objects.link(copy)
    copies[obj] = copy

# Come Place e Facing nel secondo corridoio. Accessori locali ai rispettivi mobili.
for obj, copy in copies.items():
    if obj.parent in copies:
        copy.parent = copies[obj.parent]
    elif side<0:
        continue
    elif obj.name.startswith(('SM_Divano','SM_Tavolino','SM_Lettura')):
        copy.location.y *= -1
        copy.rotation_euler.z = -radians(180)-obj.rotation_euler.z
    elif obj.type == 'LIGHT' or obj.name.startswith('Fondale'):
        copy.location.y *= -1
        copy.rotation_euler.z = radians(180)-obj.rotation_euler.z

# La pianta del ritratto è già nel sistema di Blender. Ripristinare la
# conversione dell'esportatore lungo Y prima di applicare la posa di gioco.
subject = plant.copy()
scene.collection.objects.link(subject)
subject.scale = (scale,-scale,scale)
subject.rotation_euler.z = -radians(180-yaw if side>0 else yaw)
subject.location = (x*.01,side*y*.01,.003)
subject.hide_render = subject.hide_viewport = False

camera = bpy.data.objects.new(species+' alla lampada',bpy.data.cameras.new('Studio '+room))
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = (1.03,-side*.22,1.27)
camera.rotation_euler = (Vector((3.22,side*2.36,.812))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens = 48

# Pannello di fondale sul lato aperto del set. Riprende la finitura
# dell'altro fondale e consente di leggere anche il profilo in ombra.
backdrop = next(obj for obj in scene.objects if obj.name.startswith('Fondale'))
wall = bpy.data.meshes.new('Quinta')
wall.from_pydata([(4.28,-2.,0.),(4.28,-2.,4.),(4.28,5.,4.),(4.28,5.,0.)],[],[(0,1,2,3)])
wall.materials.append(backdrop.data.materials[0])
scene.collection.objects.link(bpy.data.objects.new('Quinta laterale',wall))
endwall = bpy.data.meshes.new('Quinta dietro il divano')
endwall.from_pydata([(-2.,4.18,0.),(4.28,4.18,0.),(4.28,4.18,4.),(-2.,4.18,4.)],[],[(0,1,2,3)])
endwall.materials.append(backdrop.data.materials[0])
scene.collection.objects.link(bpy.data.objects.new('Quinta di fondo',endwall))
if side<0:
    for panel in (wall,endwall):
        panel.transform(Matrix.Diagonal((1,-1,1,1)))
        panel.flip_normals()
backdrop.hide_render = True
strip = bpy.data.lights.new('Profilo della pianta','AREA')
strip.energy = 58
strip.shape = 'RECTANGLE'
strip.size = .48
strip.size_y = 1.65
strip.color = (.76,.87,1.)
edge = bpy.data.objects.new('Riflesso di taglio',strip)
scene.collection.objects.link(edge)
edge.location = (4.11,side*1.30,2.38)
edge.rotation_euler = (Vector((3.63,side*2.24,1.07))-edge.location).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update()
scene.render.filepath = str(OUT/f'Studio-{room}.png')


def render():
    log = OUT/'lettura.log'
    try:
        bpy.ops.render.render(write_still=True,scene=scene.name)
        log.write_text('Fine',encoding='utf-8')
    except Exception:
        log.write_text(traceback.format_exc(),encoding='utf-8')
    return None


bpy.app.timers.register(render,first_interval=.6)
