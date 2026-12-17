"""Modello di lavoro delle due ali. Avviare in Blender con -b --factory-startup.

La scena contiene i modelli delle ali e le due trame del pavimento. Porte, finestre,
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
            bridge = [f for f in mesh.faces if f.normal.z>.99 and f.calc_area()>16]
            if len(bridge)!=1 or abs(bridge[0].calc_area()-17.28)>.0001:
                raise ValueError("Superficie della passatoia da controllare")
            uv = {tuple(round(v,5) for v in loop[layer].uv) for loop in bridge[0].loops}
            if uv!={(0,0),(1,0),(0,1),(1,1)}:
                raise ValueError("La campata deve corrispondere a un rapporto del tessuto")
    finally:
        mesh.free()


def assemble():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Usare un processo separato con -b --factory-startup")
    here = Path(__file__).resolve().parent
    target = here.parents[1] / "Saved" / "Corridoi-VoxShow-02.blend"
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

    for i,wing in enumerate(("Ristoro","Cabina")):
        sign = i*2-1
        y = 460*sign
        group = bpy.data.collections.new(wing)
        scene.collection.children.link(group)
        path = target.parent / "Modelli" / ("T_Ali"+wing+"_Tinta.png")
        mat = bpy.data.materials.new("Passatoia · "+wing)
        nodes = mat.node_tree.nodes
        textile = nodes.new("ShaderNodeTexImage")
        textile.image = bpy.data.images.load(str(path))
        textile.image.pack()
        textile.location = (-460,0)
        mat.node_tree.links.new(textile.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
        place("FregioNotte" if i else "FregioGiorno",500,y,0,sign)
        place("TestataAli",3574,y,267,sign)
        place("Soglia"+wing,0,y,0,sign)
        for j in range(5):
            place("Arco"+wing,50+900*j,y,0,sign)
        for j in range(4):
            x = 500+900*j
            place("Parete"+wing,x,y,0,sign)
            place("QuintaMostre",x,y,0,sign)
            place("Volta"+wing,x,y,320,sign)
            floor = place("DogaCorsia",x,y,0,sign)
            slot = floor.material_slots[0]
            slot.link = "OBJECT"
            slot.material = mat
            place("Segnastudio",x-115,y+134*sign,251,sign)
            place(furniture[i*4+j],x-185,y-sign*177.68,.51,1,0 if i else 180)
        data = bpy.data.cameras.new(wing)
        camera = bpy.data.objects.new(wing,data)
        group.objects.link(camera)
        camera.location = (-.78,-y/100,1.64)
        camera.rotation_euler = Vector((1,0,-.045)).to_track_quat("-Z","Y").to_euler()
        data.lens = 21
        if not i:
            scene.camera = camera

    if len(sources)!=22:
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
