"""Monstera 078 in Blender via MCP. Avviare con runpy.run_path in modalità oggetto."""
import importlib
import json
from math import pi, sin
from pathlib import Path
import sys
import traceback

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'Saved'/'078'
MAPS = OUT/'mappe'
MAPS.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'Modelli'))
import chiome
import monstera as s
import vaso_monstera
import controlli_botanici as checks
import foto_botanica as photo

for module in (chiome,s,vaso_monstera,photo,checks):
    importlib.reload(module)

quick = globals().get('prova',False)
views = globals().get('viste')
if bpy.context.mode!='OBJECT':
    raise RuntimeError('Passare alla modalità oggetto')
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = '078 · Monstera Deliciosa'+(' · Studio' if quick else '')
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
scene.world = bpy.data.worlds.new('Monstera · Cielo')
scene.world.color=(.103,.133,.154)
lights=photo.stage(scene)
back=next(o for o in scene.objects if o.type=='MESH')
nodes=back.data.materials[0].node_tree.nodes
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.043,.064,.071,1.)
for light,power,size in zip(lights,(189,112,111,59),(3.1,2.3,2.35,1.9)):
    light.data.energy=power
    light.data.size=size
lights[0].location=(-2.1,-1.62,2.94)
photo.point(lights[0],(0,0,.96))


class Leaf(chiome.Crown):
    def __init__(self):
        super().__init__(s)
        self.parts=[]
    def face(self,indices,kind,uvs,smooth=True):
        super().face(indices,kind,uvs,smooth)
        self.parts.append(kind)


def tree(a):
    return BVHTree.FromPolygons(a.model.vertices,a.model.faces)


def body(n):
    c=Leaf()
    center=s._stem(c,*s.STEMS[n])
    return center,c,tree(c)


def check_leaves():
    """Un anello saldato sul dorso e una sola inserzione sul fusto per foglia."""
    def check_bend(crown, petiole, branch, identity):
        # Come FSample::Position e Step in VoxFoliage.cpp, in centimetri.
        faces = [f for f,kind in zip(crown.model.faces,crown.parts) if kind=="stalk"]
        points = list(crown.model.vertices)
        fixed = [f for f in faces if all(crown.flex[v][1]==0 for v in f)]
        if not branch.overlap(BVHTree.FromPolygons(points,fixed)):
            raise ValueError(f"Attacco mobile del picciolo {identity}")
        for axis in range(3):
            for amplitude in (-23.,23.):
                offset = Vector()
                offset[axis] = amplitude
                for j in petiole:
                    _,weight,t,side = crown.flex[j]
                    motion = offset*float(weight)
                    motion.z += side*sin(pi*t)*(.15*motion.x-.13*motion.y)
                    points[j] = crown.model.vertices[j]+motion
                if not branch.overlap(BVHTree.FromPolygons(points,faces)):
                    raise ValueError(f"Picciolo separato in flessione {identity}, asse {axis}, {amplitude}")

    stems=[body(i) for i in range(len(s.STEMS))]
    branches=[BVHTree.FromPolygons(c.model.vertices,
              [f for f,k in zip(c.model.faces,c.parts) if k!='root']) for _,c,_ in stems]
    pieces=[]
    holes=0
    for i,spec in enumerate(s.LEAVES,1):
        parent,z=spec[:2]
        c=Leaf()
        holes+=s.leaf(c,stems[parent][0](z),i,spec)
        faces=c.model.faces
        stalk={v for f,k in zip(faces,c.parts) if k=='stalk' for v in f}
        back={v for f,k in zip(faces,c.parts) if k=='back' for v in f}
        if len(stalk & back)!=16:
            raise ValueError(f"Giuntura aperta sul dorso {i}")
        t=tree(c)
        if any(a<b and set(faces[a]).isdisjoint(faces[b]) for a,b in t.overlap(t)):
            raise ValueError(f"Piega interna {i}")
        for h,other in enumerate(pieces,1):
            if t.overlap(other):
                raise ValueError(f"Lamine sovrapposte {h} e {i}")
        for j,(_,wood,w) in enumerate(stems):
            hits=t.overlap(w)
            if (j==parent)!=bool(hits) or any(c.parts[a]!='stalk' or wood.parts[b]=='root' for a,b in hits):
                raise ValueError(f"Innesto errato tralcio {j}, foglia {i}")
        check_bend(c,stalk,branches[parent],i)
        pieces.append(t)
    return dict(foglie=len(pieces),fori=holes,flessioni=6*len(pieces))


def make():
    # I materiali vengono creati qui per non cambiare quelli dei modelli già aperti.
    mats=[bpy.data.materials.new('MI_'+k) for k in ('Monstera','GresMonstera')]
    obj=chiome.build('SM_PiantaMonstera',MAPS,materials=mats)
    for o in list(scene.objects):
        if o.name.startswith('UCX_SM_PiantaMonstera'):
            o.hide_viewport=True
            o.hide_render=True
    for m,key in zip(mats,('Monstera','GresMonstera')):
        photo.finish(m,key,MAPS)
    mesh=obj.data
    mesh.transform(Matrix.Diagonal((1,-1,1,1)))
    mesh.flip_normals()
    mesh.update()
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    stats=check_leaves()
    stats.update(triangoli=len(mesh.loop_triangles),bordi_aperti=sum(not e.is_manifold for e in bm.edges),
               orientamento=sum(not e.is_contiguous for e in bm.edges),
               altezza_cm=round(max(p.co.z for p in mesh.vertices)*100,2),
               raggio_cm=round(max(p.co.xy.length for p in mesh.vertices)*100,2),
               uv=[u.name for u in mesh.uv_layers])
    bm.free()
    stats.update(checks.check_support(mesh,vine=True))
    (OUT/'misure.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    if stats['bordi_aperti'] or stats['orientamento']:
        raise RuntimeError(stats)
    return obj


def camera(name,pos,target,lens,size,aperture=0):
    cam=bpy.data.objects.new('078 · '+name,bpy.data.cameras.new(name))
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
    if views is not None and name not in views:
        return
    scene.camera,size=shot
    scene.render.resolution_x,scene.render.resolution_y=size
    scene.render.filepath=str(OUT/(('prova-' if quick else '')+name+'.png'))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=scene.name)


def album():
    obj=make()
    yield 'Modello pronto'
    front=camera('Intero',(-.606,-3.914,1.24),(0,0,.77),77,(1440,1800))
    detail=camera('Lobi',(-.306,-1.11,1.39),(-.014,-.221,1.16),59,(1600,1340),14)
    foot=camera('Radici',(.29,-.704,.606),(0,0,.494),58,(1536,1416),17)
    soil=camera('Substrato',(.142,-.414,.535),(0,-.074,.34),61,(1600,1300),19)
    quarter=camera('Profilo',(2.94,-2.65,1.607),(0.,0.,.77),69,(1440,1800))
    pot=camera('Gres',(.18,-.965,.552),(0.,0.,.202),60,(1480,1480))
    above=camera('Corona',(-.15,-.88,2.77),(.0,0.,.98),48,(1520,1520))
    elbow=camera('Picciolo',(-.024,.053,1.045),(-.223,-.078,1.122),62,(1600,1420),19)
    bud=camera('Getto',(.422,-.661,1.433),(.082,.023,1.425),78,(1540,1410),16)
    bounce=photo.softbox(scene,"Rimbalzo per il dorso",(-.113,.086,1.07),
                         (-.222,-.078,1.123),1.34,.14,(1.,.92,.76))
    bounce.hide_render=True
    for label,shot in [('Deliciosa',front),('Lobi',detail),('Radici',foot),('Substrato',soil),
                       ('Gres',pot),('Picciolo',elbow),('Getto',bud),('Corona',above),('Profilo',quarter)]:
        if quick and label not in ("Deliciosa","Picciolo"):
            continue
        bounce.hide_render=shot!=elbow
        shoot(label,shot)
        bounce.hide_render=True
        if views is None or label in views:
            yield label
    scene.render.use_persistent_data=False
    scene.camera=front[0]
    scene.render.resolution_x,scene.render.resolution_y=front[1]
    scene.render.filepath=str(OUT/'Deliciosa.png')
    if not quick:
        for m in obj.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and not n.image.packed_file:
                    n.image.pack()
        bpy.data.libraries.write(str(OUT/'Monstera-Deliciosa.blend'),{scene},fake_user=True,compress=True)
        # Una copia del modello precedente usa esattamente luce, obiettivo e punto di vista del nuovo.
        old = bpy.data.scenes.get('VoxShow · Verde degli studi')
        src = old.objects.get('SM_PiantaMonstera') if old else None
        if src and src!=obj:
            copy=src.copy()
            scene.collection.objects.link(copy)
            copy.matrix_world=Matrix.Identity(4)
            copy.hide_render=False
            obj.hide_render=True
            try:
                shoot('Precedente',front)
                if views is None or 'Precedente' in views:
                    yield 'Precedente'
                obj.hide_render=False
                obj.location.x=.58
                copy.location.x=-.58
                view=camera('Confronto',(0,-5.38,1.2),(0,0,.78),77,(2220,1560))
                shoot('Confronto',view)
                if views is None or 'Confronto' in views:
                    yield 'Confronto'
            finally:
                obj.hide_render=False
                obj.location.x=0.
                scene.camera=front[0]
                scene.render.resolution_x,scene.render.resolution_y=front[1]
                scene.collection.objects.unlink(copy)
                scene.render.filepath=str(OUT/'Deliciosa.png')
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
