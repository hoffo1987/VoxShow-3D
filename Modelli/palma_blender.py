"""Palma 079 in Blender via MCP. Avviare con runpy.run_path in modalità oggetto."""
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
OUT = ROOT/'Saved'/'079'
MAPS = OUT/'mappe'
MAPS.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'Modelli'))
import chiome
import palma as s
import vaso_palma
import controlli_botanici as checks
import foto_botanica as photo

for module in (chiome,s,vaso_palma,photo,checks):
    importlib.reload(module)

quick = globals().get('prova',False)
views = globals().get('viste')
if bpy.context.mode!='OBJECT':
    raise RuntimeError('Passare alla modalità oggetto')
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = '079 · Palma Elegans'+(' · Studio' if quick else '')
scene.render.engine='CYCLES'
scene.cycles.samples=5 if quick else 22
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
scene.world = bpy.data.worlds.new('Palma · Cielo')
scene.world.color=(.103,.133,.154)
lights=photo.stage(scene)
back=next(o for o in scene.objects if o.type=='MESH')
nodes=back.data.materials[0].node_tree.nodes
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.027,.051,.056,1.)
for light,power,size in zip(lights,(189,112,111,59),(3.1,2.3,2.35,1.9)):
    light.data.energy=power
    light.data.size=size
lights[0].location=(-2.1,-1.62,2.94)
photo.point(lights[0],(0,0,.96))


class Palm(chiome.Crown):
    """Registra i confini fra le due pagine delle pinne e la rachide."""
    def __init__(self):
        super().__init__(s)
        self.parts=[]

    def face(self,indices,kind,uvs,smooth=True):
        super().face(indices,kind,uvs,smooth)
        self.parts.append(kind)


def check_leaves():
    """Ripete la flessione di FVoxFoliage::FSample::Position su ogni getto."""
    trunks=[]
    parents=[]
    for j in range(len(s.STEMS)):
        c=Palm()
        s._stalk(c,j)
        trunks.append(BVHTree.FromPolygons(c.model.vertices,c.model.faces))
        parents.append(None)
    blades=0
    for g,j,p,spec in s.layout():
        c=Palm()
        s._frond(c,g,p,*spec)
        m=c.model
        spine=[f for f,k in zip(m.faces,c.parts) if k=="spine"]
        axis={v for f in spine for v in f}
        edges={v for f,k in zip(m.faces,c.parts) if k!="spine" for v in f}
        if len(axis & edges)!=20*spec[4]:
            raise ValueError(f"Pinne separate sulla fronda {g}")
        blades+=2*spec[4]
        parents.append(j)
        fixed=[f for f in spine if all(c.flex[v][1]==0 for v in f)]
        if not trunks[j].overlap(BVHTree.FromPolygons(m.vertices,fixed)):
            raise ValueError(f"Picciolo senza base fissa {g}")
        for k in range(3):
            for amplitude in (-23.,23.):
                offset=Vector()
                offset[k]=amplitude
                points=[]
                for v,(_,weight,t,side) in zip(m.vertices,c.flex):
                    move=offset*float(weight)
                    move.z+=side*sin(pi*t)*(.15*move.x-.13*move.y)
                    points.append(v+move)
                if not trunks[j].overlap(BVHTree.FromPolygons(points,spine)):
                    raise ValueError(f"Distacco {g}, asse {k}, ampiezza {amplitude}")
    c=Palm()
    counts=s._flowers(c,s._stalk(None,0)(72.8))
    base=len(parents)
    parents.append(0)
    for count in counts:
        branch=len(parents)
        parents.append(base)
        parents.extend([branch]*count)
    return dict(fusti=len(trunks),fronde=g,pinne=blades,boccioli=sum(counts),flessioni=6*g),parents


def make():
    # I materiali vengono creati qui per non cambiare quelli dei modelli già aperti.
    mats=[bpy.data.materials.new('MI_'+k) for k in ('Palma','GresPalma')]
    obj=chiome.build('SM_PiantaPalma',MAPS,materials=mats)
    for o in list(scene.objects):
        if o.name.startswith('UCX_SM_PiantaPalma'):
            o.hide_viewport=True
            o.hide_render=True
    for m,key in zip(mats,('Palma','GresPalma')):
        photo.finish(m,key,MAPS)
    mesh=obj.data
    mesh.transform(Matrix.Diagonal((1,-1,1,1)))
    mesh.flip_normals()
    mesh.update()
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    stats,parents=check_leaves()
    stats.update(triangoli=len(mesh.loop_triangles),bordi_aperti=sum(not e.is_manifold for e in bm.edges),
               orientamento=sum(not e.is_contiguous for e in bm.edges),
               altezza_cm=round(max(p.co.z for p in mesh.vertices)*100,2),
               raggio_cm=round(max(p.co.xy.length for p in mesh.vertices)*100,2),
               uv=[u.name for u in mesh.uv_layers])
    bm.free()
    stats.update(checks.check_support(mesh,palm=parents))
    (OUT/'misure.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    if stats['bordi_aperti'] or stats['orientamento']:
        raise RuntimeError(stats)
    return obj


def camera(name,pos,target,lens,size,aperture=0):
    cam=bpy.data.objects.new('079 · '+name,bpy.data.cameras.new(name))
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
    front=camera('Intero',(-.655,-3.94,1.3),(0,0,.761),78,(1440,1800))
    detail=camera('Pinne',(-.515,-.683,1.06),(-.259,-.204,.808),69,(1600,1340),14)
    foot=camera('Canne',(-.131,-.665,.475),(0,0,.433),59,(1536,1416),17)
    soil=camera('Substrato',(-.196,-.425,.622),(-.045,-.065,.335),63,(1600,1300),19)
    quarter=camera('Profilo',(2.84,-2.7,1.555),(0.,0.,.75),72,(1440,1800))
    pot=camera('Terracotta',(.143,-.986,.526),(0.,0.,.196),61,(1480,1480))
    above=camera('Corona',(-.15,-.88,2.77),(.0,0.,.98),49,(1520,1520))
    flower=camera('Boccioli',(.383,-.372,1.002),(.083,-.123,.932),68,(1560,1420),15)
    bud=camera('Lancia',(.491,-.72,1.445),(-.036,.016,1.285),68,(1540,1410),16)
    close=camera('Innesto',(-.412,-.335,1.058),(-.253,-.184,.817),91,(1512,1380),20)
    gold=camera('Fiore',(.211,-.19,.887),(.036,-.105,.875),92,(1550,1320),21)
    for label,shot in [('Elegans',front),('Fiore',gold),('Innesto',close),('Canne',foot),
                       ('Boccioli',flower),('Pinne',detail),('Lancia',bud),
                       ('Terracotta',pot),('Substrato',soil),('Corona',above),('Profilo',quarter)]:
        shoot(label,shot)
        if views is None or label in views:
            yield label
    scene.render.use_persistent_data=False
    scene.camera=front[0]
    scene.render.resolution_x,scene.render.resolution_y=front[1]
    scene.render.filepath=str(OUT/'Elegans.png')
    if not quick:
        for m in obj.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and not n.image.packed_file:
                    n.image.pack()
        bpy.data.libraries.write(str(OUT/'Palma-Elegans.blend'),{scene},fake_user=True,compress=True)
        # Una copia del modello precedente usa esattamente luce, obiettivo e punto di vista del nuovo.
        old = bpy.data.scenes.get('VoxShow · Verde degli studi')
        src = old.objects.get('SM_PiantaPalma') if old else None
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
                obj.location.x=.62
                copy.location.x=-.62
                view=camera('Confronto',(0,-5.45,1.2),(0,0,.75),75,(2220,1560))
                shoot('Confronto',view)
                if views is None or 'Confronto' in views:
                    yield 'Confronto'
            finally:
                obj.hide_render=False
                obj.location.x=0.
                scene.camera=front[0]
                scene.render.resolution_x,scene.render.resolution_y=front[1]
                scene.collection.objects.unlink(copy)
                scene.render.filepath=str(OUT/'Elegans.png')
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
