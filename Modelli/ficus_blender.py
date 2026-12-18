"""Ficus 076 in Blender via MCP. Avviare con runpy.run_path in modalità oggetto."""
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
OUT = ROOT/'Saved'/'076'
MAPS = OUT/'mappe'
MAPS.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'Modelli'))
import chiome
import ficus
import vaso_ficus
import foto_botanica as photo

for module in (chiome,ficus,vaso_ficus,photo):
    importlib.reload(module)

quick = globals().get('prova',False)
if bpy.context.mode!='OBJECT':
    raise RuntimeError('Passare alla modalità oggetto')
bpy.ops.scene.new(type='EMPTY')
scene = bpy.context.scene
scene.name = '076 · Ficus Burgundy'+(' · Studio' if quick else '')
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
scene.render.resolution_percentage=43 if quick else 100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Ficus · Cielo')
scene.world.color=(.103,.133,.154)
lights=photo.stage(scene)
back=next(o for o in scene.objects if o.type=='MESH')
nodes=back.data.materials[0].node_tree.nodes
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(.047,.063,.056,1.)
for light,power,size in zip(lights,(240,149,150,95),(2.8,2.1,1.9,1.62)):
    light.data.energy=power
    light.data.size=size
lights[0].location=(-2.1,-1.62,2.94)
photo.point(lights[0],(0,0,.96))


def check_branches():
    """Confronta le lamine effettive a riposo, comprese le superfici inferiori."""
    from math import pi, sin

    def check_bend(crown, petiole, branch, identity):
        # Come FSample::Position e Step in VoxFoliage.cpp, in centimetri.
        faces = [f for f,kind in zip(crown.model.faces,crown.parts) if kind=="petiole"]
        points = list(crown.model.vertices)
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

    class TrackedCrown(chiome.Crown):
        # Il materiale è condiviso da tutte le parti della chioma. Conservare
        # la regione dell'atlante per distinguere il picciolo dalla lamina.
        def __init__(self):
            super().__init__(ficus)
            self.parts=[]

        def face(self, indices, kind, uvs, smooth=True):
            super().face(indices,kind,uvs,smooth)
            self.parts.append(kind)

    def tree(crown):
        return BVHTree.FromPolygons(crown.model.vertices,crown.model.faces,epsilon=.001)

    stems=[]
    frame=chiome.Crown(ficus)
    for k,(bare,nodes) in enumerate(ficus.LEADERS):
        stem=chiome.Crown(ficus)
        ficus._wood(stem,k,bare+nodes)
        stems.append(tree(stem))
        ficus._wood(frame,k,bare+nodes)
        ficus._spire(frame,k,nodes[-1]-.12,ficus.radians((205,299,58,224)[k]),(17.7,13.3,9.2,11.8)[k])
    wood=tree(frame)
    leaves=[]
    for k,row in enumerate(ficus.BLADES):
        for i,spec in enumerate(row):
            crown=TrackedCrown()
            ficus._leaf(crown,k,i,1,spec)
            leaf=tree(crown)
            # Ogni lamina è cucita per l'intero perimetro del collo.
            faces=crown.model.faces
            petiole=set()
            blade=set()
            for face,kind in zip(faces,crown.parts):
                if kind=="petiole":
                    petiole.update(face)
                elif kind!="stipule":
                    blade.update(face)
            if len(blade & petiole)!=2*len(ficus.SIDES):
                raise ValueError(f"Lamina separata dal picciolo {(k,i)}")
            hits={crown.parts[a] for a,_ in leaf.overlap(stems[k])}
            if "petiole" not in hits or ("stipule" in crown.parts and "stipule" not in hits):
                raise ValueError(f"Innesto incompleto sul ramo {(k,i)}")
            check_bend(crown,petiole,stems[k],(k,i))
            for a,b in leaf.overlap(leaf):
                if a<b and "stipule" not in (crown.parts[a],crown.parts[b]):
                    if set(faces[a]).isdisjoint(faces[b]):
                        raise ValueError(f"Ripiegamento nella foglia {(k,i)}")
            for pair,other in leaves:
                if leaf.overlap(other):
                    raise ValueError(f"Contatto fra foglie {pair}, {(k,i)}")
            leaves.append(((k,i),leaf))
            # Il picciolo e la gemma ascellare sono innestati nel ramo.
            if any(crown.parts[a] not in ("petiole","stipule") for a,_ in leaf.overlap(wood)):
                raise ValueError(f"Lamina contro il fusto {(k,i)}")
    return len(leaves)


def check_support(mesh):
    """Isole geometriche della mesh triangolata, in cm, dal piatto alla cima."""
    from collections import defaultdict
    root = list(range(len(mesh.vertices)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for edge in mesh.edges:
        a,b = edge.vertices
        root[find(a)] = find(b)

    pieces = defaultdict(list)
    for tri in mesh.loop_triangles:
        a,b,c = tri.vertices
        pieces[find(a)].append((a,b,c))

    trees, low, high, vertices = [], [], [], []
    for faces in pieces.values():
        idx = dict.fromkeys(i for face in faces for i in face)
        lookup = {i:j for j,i in enumerate(idx)}
        points = [mesh.vertices[i].co*100 for i in idx]
        triangles = [tuple(lookup[i] for i in face) for face in faces]
        trees.append(BVHTree.FromPolygons(points,triangles,all_triangles=True,epsilon=1e-5))
        low.append(tuple(map(min,zip(*points))))
        high.append(tuple(map(max,zip(*points))))
        vertices.append(points)

    # La pianta deve scaricare il proprio peso sul piano del sottovaso.
    base = min(range(len(low)),key=lambda i: low[i][2])
    if abs(low[base][2]) > .0001:
        raise ValueError(f"Sottovaso a quota {low[base][2]}")
    links = [set() for _ in low]
    for i,tree in enumerate(trees):
        for j in range(i):
            if any(low[i][d]>high[j][d]+.0001 or high[i][d]<low[j][d]-.0001 for d in (2,0,1)):
                continue
            if tree.overlap(trees[j]):
                links[i].add(j)
                links[j].add(i)

    # Due superfici piane coincidenti possono sfuggire al test di intersezione.
    for i in range(len(trees)):
        if i!=base and low[i][2]<high[base][2] and i not in links[base]:
            if any(trees[base].find_nearest(p)[3] < .0001 for p in vertices[i]):
                links[base].add(i)
                links[i].add(base)
    reached = {base}
    pending = [base]
    while pending:
        i = pending.pop()
        pending.extend(links[i]-reached)
        reached.update(links[i])
    # Un granulo del tutto interrato può non tagliare il profilo della
    # terra. Per questi volumi verificare tutti i vertici contro la superficie.
    buried = 0
    for i in set(range(len(trees)))-reached:
        def inside(j):
            if any(low[i][d]<low[j][d] or high[i][d]>high[j][d] for d in range(3)):
                return False
            for p in vertices[i]:
                point,normal,_,_ = trees[j].find_nearest(p)
                if (p-point).dot(normal)>0:
                    return False
            return True

        if not any(inside(j) for j in reached):
            raise ValueError(f"Parte sospesa {i} fra {low[i]} e {high[i]}")
        buried += 1
    return dict(volumi=len(trees),collegati=len(reached),interni=buried)


def make():
    # I materiali vengono creati qui per non cambiare quelli dei modelli già aperti.
    mats=[bpy.data.materials.new('MI_'+k) for k in ('Ficus','GresFicus')]
    obj=chiome.build('SM_PiantaFicus',MAPS,materials=mats)
    for o in list(scene.objects):
        if o.name.startswith('UCX_SM_PiantaFicus'):
            o.hide_viewport=True
            o.hide_render=True
    for m,key in zip(mats,('Ficus','GresFicus')):
        photo.finish(m,key,MAPS)
    mesh=obj.data
    mesh.transform(Matrix.Diagonal((1,-1,1,1)))
    mesh.flip_normals()
    mesh.update()
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    stats=dict(foglie=check_branches(),triangoli=len(mesh.loop_triangles),bordi_aperti=sum(not e.is_manifold for e in bm.edges),
               orientamento=sum(not e.is_contiguous for e in bm.edges),
               altezza_cm=round(max(p.co.z for p in mesh.vertices)*100,2),
               raggio_cm=round(max(p.co.xy.length for p in mesh.vertices)*100,2),
               uv=[u.name for u in mesh.uv_layers])
    bm.free()
    stats.update(check_support(mesh))
    (OUT/'misure.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    if stats['bordi_aperti'] or stats['orientamento']:
        raise RuntimeError(stats)
    return obj


def camera(name,pos,target,lens,size,aperture=0):
    cam=bpy.data.objects.new('076 · '+name,bpy.data.cameras.new(name))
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
    # La vista radente dell'innesto oltrepassa il bordo destro del fondale.
    previous = back.rotation_euler.z
    try:
        if name=="Innesto":
            back.rotation_euler.z = -.63
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True,scene=scene.name)
    finally:
        back.rotation_euler.z = previous


def album():
    obj=make()
    yield 'Modello pronto'
    front=camera('Intero',(.19,-4.17,1.31),(0,0,.85),74,(1440,1800))
    detail=camera('Lamine',(.33,-1.06,1.46),(-.065,-.047,1.23),81,(1600,1200))
    top=camera('Getto',(-.40,-.435,1.69),(.013,.117,1.564),75,(1456,1456),11)
    collar=camera('Innesto',(-.256,.026,1.565),(.078,.125,1.523),85,(1536,1380))
    pot=camera('Gres',(.123,-.936,.595),(0,0,.23),62,(1440,1440))
    foot=camera('Radici',(-.308,.371,.657),(.004,-.005,.353),78,(1600,1200),16)
    quarter=camera('Profilo',(-2.87,-2.62,1.69),(0.,0.,.865),68,(1440,1800))
    for label,shot in [('Getto',top),('Innesto',collar),('Burgundy',front),('Lamine',detail),
                       ('Gres',pot),('Radici',foot),('Profilo',quarter)]:
        shoot(label,shot)
        yield label
    scene.render.use_persistent_data=False
    scene.camera=front[0]
    scene.render.resolution_x,scene.render.resolution_y=front[1]
    scene.render.filepath=str(OUT/'Burgundy.png')
    if not quick:
        for m in obj.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and not n.image.packed_file:
                    n.image.pack()
        bpy.data.libraries.write(str(OUT/'Ficus-Burgundy.blend'),{scene},fake_user=True,compress=True)
        # Una copia del modello precedente usa esattamente luce, obiettivo e punto di vista del nuovo.
        old = bpy.data.scenes.get('VoxShow · Verde degli studi')
        src = old.objects.get('SM_PiantaFicus') if old else None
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
                obj.location.x=.54
                copy.location.x=-.54
                view=camera('Confronto',(0,-5.43,1.29),(0,0,.852),80,(2120,1700))
                shoot('Confronto',view)
            finally:
                obj.hide_render=False
                obj.location.x=0.
                scene.camera=front[0]
                scene.render.resolution_x,scene.render.resolution_y=front[1]
                scene.collection.objects.unlink(copy)
                scene.render.filepath=str(OUT/'Burgundy.png')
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
