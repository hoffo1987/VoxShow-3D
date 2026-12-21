"""Sansevieria 077 in Blender via MCP. Avviare con runpy.run_path in modalità oggetto."""
import importlib
import json
from pathlib import Path
import sys
import traceback

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'Saved'/'077'
MAPS = OUT/'mappe'
MAPS.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'Modelli'))
import chiome
import sansevieria as s
import vaso_sansevieria
import controlli_botanici as checks
import foto_botanica as photo

for module in (chiome,s,vaso_sansevieria,photo,checks):
    importlib.reload(module)

quick = globals().get('prova',False)
if bpy.context.mode!='OBJECT':
    raise RuntimeError('Passare alla modalità oggetto')
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = '077 · Sansevieria Laurentii'+(' · Studio' if quick else '')
scene.render.engine='CYCLES'
scene.cycles.samples=6 if quick else 32
scene.cycles.adaptive_threshold=.019
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
    scene.cycles.device='GPU'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.resolution_percentage=50 if quick else 100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Sansevieria · Cielo')
scene.world.color=(.103,.133,.154)
lights=photo.stage(scene)
back=next(o for o in scene.objects if o.type=='MESH')
nodes=back.data.materials[0].node_tree.nodes
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.043,.064,.071,1.)
for light,power,size in zip(lights,(186,123,136,68),(2.8,2.1,1.9,1.62)):
    light.data.energy=power
    light.data.size=size
lights[0].location=(-2.1,-1.62,2.94)
photo.point(lights[0],(0,0,.96))


def check_leaves():
    """Una mesh per foglia. Verifica collo, punta, pieghe e spazio fra lamine."""
    trees=[]
    blades=[]
    for k,row in enumerate(s.ROSETTES):
        for i,spec in enumerate(row):
            crown=chiome.Crown(s)
            s.blade(crown,k,i,spec)
            v=crown.model.vertices
            f=crown.model.faces
            tree=BVHTree.FromPolygons(v,f,epsilon=.0001)
            bad=[(a,b) for a,b in tree.overlap(tree) if a<b and set(f[a]).isdisjoint(f[b])]
            if bad:
                raise ValueError(f"Piega interna {(k,i)} {bad[:3]}")
            for label,other in trees:
                if tree.overlap(other):
                    raise ValueError(f"Lamine sovrapposte {label} e {(k,i)}")
            trees.append(((k,i),tree))
            blades.append(crown)
    return blades


def make():
    # I materiali vengono creati qui per non cambiare quelli dei modelli già aperti.
    mats=[bpy.data.materials.new('MI_'+k) for k in ('Sansevieria','GresSansevieria')]
    obj=chiome.build('SM_PiantaSansevieria',MAPS,materials=mats)
    for o in list(scene.objects):
        if o.name.startswith('UCX_SM_PiantaSansevieria'):
            o.hide_viewport=True
            o.hide_render=True
    for m,key in zip(mats,('Sansevieria','GresSansevieria')):
        photo.finish(m,key,MAPS)
    mesh=obj.data
    mesh.transform(Matrix.Diagonal((1,-1,1,1)))
    mesh.flip_normals()
    mesh.update()
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    blades=check_leaves()
    stats=dict(foglie=len(blades),triangoli=len(mesh.loop_triangles),bordi_aperti=sum(not e.is_manifold for e in bm.edges),
               orientamento=sum(not e.is_contiguous for e in bm.edges),
               altezza_cm=round(max(p.co.z for p in mesh.vertices)*100,2),
               raggio_cm=round(max(p.co.xy.length for p in mesh.vertices)*100,2),
               uv=[u.name for u in mesh.uv_layers])
    bm.free()
    stats.update(checks.check_support(mesh,blades))
    (OUT/'misure.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    if stats['bordi_aperti'] or stats['orientamento']:
        raise RuntimeError(stats)
    return obj


def camera(name,pos,target,lens,size,aperture=0):
    cam=bpy.data.objects.new('077 · '+name,bpy.data.cameras.new(name))
    scene.collection.objects.link(cam)
    cam.location=pos
    cam.data.lens=lens
    photo.point(cam,target)
    if aperture:
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=(cam.location-Vector(target)).length
        cam.data.dof.aperture_fstop=aperture
    return cam,size


def shoot(name,shot):
    scene.camera,size=shot
    scene.render.resolution_x,scene.render.resolution_y=size
    scene.render.filepath=str(OUT/(('prova-' if quick else '')+name+'.png'))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=scene.name)


def album():
    obj=make()
    yield 'Modello pronto'
    front=camera('Intero',(.11,-3.65,1.12),(0,0,.75),76,(1440,1800))
    detail=camera('Fasce',(-.327,-.762,.986),(-.009,.008,.852),74,(1560,1360),14)
    foot=camera('Pollone',(-.156,-.452,.564),(-.067,-.095,.395),65,(1600,1300),16)
    soil=camera('Substrato',(.272,-.255,.537),(.079,-.108,.345),72,(1600,1300),19)
    quarter=camera('Profilo',(2.82,-2.16,1.49),(0.,0.,.728),73,(1440,1800))
    pot=camera('Gres',(.18,-.965,.552),(0.,0.,.202),60,(1480,1480))
    above=camera('Rosette',(-.15,-.88,2.48),(.0,0.,.88),48,(1520,1520))
    tips=camera('Apici',(.327,-.774,1.41),(.024,.07,1.312),68,(1600,1420),16)
    for label,shot in [('Substrato',soil),('Laurentii',front),('Pollone',foot),('Gres',pot),('Fasce',detail),
                       ('Apici',tips),('Rosette',above),('Profilo',quarter)]:
        shoot(label,shot)
        yield label
    scene.render.use_persistent_data=False
    scene.camera=front[0]
    scene.render.resolution_x,scene.render.resolution_y=front[1]
    scene.render.filepath=str(OUT/'Laurentii.png')
    if not quick:
        for m in obj.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and not n.image.packed_file:
                    n.image.pack()
        bpy.data.libraries.write(str(OUT/'Sansevieria-Laurentii.blend'),{scene},fake_user=True,compress=True)
        # Una copia del modello precedente usa esattamente luce, obiettivo e punto di vista del nuovo.
        old = bpy.data.scenes.get('VoxShow · Verde degli studi')
        src = old.objects.get('SM_PiantaSansevieria') if old else None
        if src and src!=obj:
            copy=src.copy()
            scene.collection.objects.link(copy)
            copy.matrix_world=Matrix.Identity(4)
            copy.hide_render=False
            obj.hide_render=True
            try:
                shoot('Precedente',front)
                yield 'Precedente'
                obj.hide_render=False
                obj.location.x=.437
                copy.location.x=-.437
                view=camera('Confronto',(0,-4.63,1.18),(0,0,.744),79,(2120,1700))
                shoot('Confronto',view)
            finally:
                obj.hide_render=False
                obj.location.x=0.
                scene.camera=front[0]
                scene.render.resolution_x,scene.render.resolution_y=front[1]
                scene.collection.objects.unlink(copy)
                scene.render.filepath=str(OUT/'Laurentii.png')
    yield 'Fine'


progress=OUT/('prove.log' if quick else 'cicli.log')
progress.write_text(scene.name+' · '+scene.cycles.device+'\n',encoding='utf-8')
steps=album()


def step():
    if bpy.context.scene!=scene:
        return 1.
    with progress.open('a',encoding='utf-8') as log:
        try:
            log.write(next(steps)+'\n')
            return .55
        except StopIteration:
            return None
        except Exception:
            log.write(traceback.format_exc())
            return None


bpy.app.timers.register(step,first_interval=.6)
