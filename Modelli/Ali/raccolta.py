"""Modello di lavoro delle due ali. Avviare in Blender con -b --factory-startup.

La scena contiene i modelli delle ali e le trame del rovere, le stampe e i tappeti. Porte, finestre,
testi, luci e finiture di gioco vengono invece montati dal livello di prova.
"""
import math
from pathlib import Path
import runpy

import bmesh
import bpy
from mathutils import Vector


def verify(obj):
    mesh = bmesh.new()
    try:
        mesh.from_mesh(obj.data)
        if any(not e.is_manifold or not e.is_contiguous for e in mesh.edges):
            raise ValueError(f"{obj.name} ha spigoli aperti o invertiti")
        if obj.name=="SM_DogaCorsia":
            layer = mesh.loops.layers.uv.active
            boards = [f for f in mesh.faces if f.normal.z>.999 and f.material_index==1]
            if len(boards)!=144:
                raise ValueError("Occorrono 48 corsi da tre tavole")
            for face in boards:
                coords = [loop[layer].uv for loop in face.loops]
                if not all(.001<co.x<.999 and 0<co.y<1 for co in coords):
                    raise ValueError("Taglio del rovere esterno alla tavola")
                if len({int(co.y*16) for co in coords})!=1:
                    raise ValueError("Una tavola contiene due venature")
        if obj.name=="SM_IsolaLana":
            if abs(obj.dimensions.x-3.02)>.001 or abs(obj.dimensions.y-1.57)>.001:
                raise ValueError("Controllare l'area della sosta")
    finally:
        mesh.free()


def assemble():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Usare un processo separato con -b --factory-startup")
    here = Path(__file__).resolve().parent
    target = here.parents[1] / "Saved" / "Corridoi-VoxShow-04.blend"
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "VoxShow · Corridoi"
    sources = {}
    furniture = ("Convocazioni","AngoloLettura","Guardaroba","Caffetteria",
                 "Interfono","Rumoristi","Montaggio","Programma")

    def place(label, x, y, z=0, mirror=1, yaw=0):
        name = "SM_"+label
        if name not in sources:
            obj = runpy.run_path(str(here/(name+".py")))["build"](name)
            verify(obj)
            for original in list(obj.users_collection):
                original.objects.unlink(obj)
            sources[name] = obj
        else:
            obj = sources[name].copy()
        group.objects.link(obj)
        obj.location = x/100,-y/100,z/100
        obj.scale.y = mirror
        obj.rotation_euler.z = math.radians(-yaw)
        return obj

    finishes = {}
    def apply_image(obj, name, key):
        if key not in finishes:
            path = target.parent / "Modelli" / ("T_Ali"+key+"_Tinta.png")
            mat = bpy.data.materials.new("Finitura · "+key)
            nodes = mat.node_tree.nodes
            sample = nodes.new("ShaderNodeTexImage")
            sample.image = bpy.data.images.load(str(path))
            sample.image.pack()
            sample.location = (-460,0)
            mat.node_tree.links.new(sample.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
            finishes[key] = mat
        slot = obj.material_slots[obj.data.materials.find(name)]
        slot.link = "OBJECT"
        slot.material = finishes[key]

    for i,wing in enumerate(("Ristoro","Cabina")):
        sign = i*2-1
        y = 460*sign
        group = bpy.data.collections.new(wing)
        scene.collection.children.link(group)
        pictures = place("FregioNotte" if i else "FregioGiorno",500,y,0,sign)
        apply_image(pictures,"MI_Indaco","Stampe")
        place("TestataAli",3695,y,259 if i else 292,sign)
        place("Soglia"+wing,0,y,0,sign)
        for j in range(4):
            x = 500+900*j
            number = i*4+j+1
            place("Parete"+wing,x,y,0,sign)
            place("QuintaMostre",x,y,0,sign)
            place("Volta"+wing,x,y,320,sign)
            floor = place("DogaCorsia",x,y,0,sign)
            floor.scale.x = -1 if j%2 else 1
            apply_image(floor,"MI_Legno","Rovere")
            if j%2!=i:
                rug = place("IsolaLana",x-163,y-sign*52,.52,sign)
                apply_image(rug,"MI_Tela",wing)
            if number not in (3,6):
                fan = number in (1,4,7)
                pot = place("VerdeCabina" if fan else "VerdeRistoro",x+(394 if j%2 else -298),
                            y+sign*(129 if fan else 131),.52,1,180 if j%2 else 0)
                pot.scale *= .72 if number==1 else .78 if number==8 else .89 if number==5 else 1
            place("Segnastudio",x,y,0,sign)
            place(furniture[i*4+j],x-185,y-sign*177.63,.51,1,0 if i else 180)
        data = bpy.data.cameras.new(wing)
        camera = bpy.data.objects.new(wing,data)
        group.objects.link(camera)
        camera.location = (-.78,-y/100,1.64)
        camera.rotation_euler = Vector((1,0,-.045)).to_track_quat("-Z","Y").to_euler()
        data.lens = 21
        if not i:
            scene.camera = camera

    if len(sources)!=23:
        raise ValueError("Mancano dei modelli")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_perspective = "CAMERA"
                view.shading.color_type = "MATERIAL"
                view.shading.show_cavity = True
                view.overlay.show_overlays = False
    bpy.context.view_layer.update()
    print("Corridoi:",len(sources),"modelli, topologia e posa UV verificate",target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)


if __name__=="__main__":
    assemble()
