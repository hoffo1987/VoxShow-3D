"""File di lavoro del foyer. Eseguire in Blender in background, dopo --factory-startup.

La disposizione è in scala, con la stessa soglia del gioco. Le luci, gli arredi
condivisi della sala e le finiture dinamiche si controllano direttamente in Unreal.
"""
from pathlib import Path
import math
import runpy
import sys

import bpy
import bmesh
from mathutils import Vector


def check_inlay(obj):
    """Confronta l'area in pianta con il contorno, escludendo le diramazioni."""
    mesh = bmesh.new()
    try:
        mesh.from_mesh(obj.data)
        mesh.normal_update()
        if any(not e.is_manifold or not e.is_contiguous for e in mesh.edges):
            raise ValueError("Il seminato ha un bordo aperto o invertito")
        # Raccordi di 24 segmenti per quadrante. La lama esterna ha raggio
        # 54,08 cm. L'area proiettata conta una sola volta ogni punto a vista.
        radius = .5408
        target = 5.54*1.9+2*radius*(5.54+1.9)+48*radius**2*math.sin(math.tau/96)
        area = 0.
        for face in mesh.faces:
            if face.normal.z <= 0 or face.verts[0].co.x > 3.5:
                continue
            area += face.normal.z*face.calc_area()
            metal = obj.data.materials[face.material_index].name == "MI_Ottone"
            for v in face.verts:
                if abs(v.co.z-.0009) > .000001 and not (metal and abs(v.co.z-.00114) < .000001):
                    raise ValueError("Quota del seminato fuori tolleranza")
        if abs(area-target) > .00005:
            raise ValueError(f"Area del seminato {area:.7f} anziché {target:.7f} m²")
        return round(area,5)
    finally:
        mesh.free()


def assemble():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Usare un processo separato con -b --factory-startup")
    here = Path(__file__).resolve().parent
    sys.path.insert(0,str(here))
    target = here.parents[1] / "Saved" / "Ingresso-VoxShow-03.blend"
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "VoxShow · Ingresso"
    shapes = {}

    def put(label,x,y,z,yaw=0,scale=1,mirror=False):
        name = "SM_"+label
        if name in shapes:
            obj = shapes[name].copy()
            scene.collection.objects.link(obj)
        else:
            obj = runpy.run_path(str(here/(name+".py")))["build"](name)
            shapes[name] = obj
        obj.location = x/100,-y/100,z/100
        obj.rotation_euler.z = math.radians(-yaw)
        obj.scale = (-scale if mirror else scale,scale,scale)
        for part in scene.objects:
            if part.name.startswith("UCX_"+name+"_") and not part.parent:
                part.parent = obj
                part.hide_render = True
                part.hide_set(True)
        return obj

    frame = put("Portone",-1135.45,0,0,-90)
    put("Bussola",-1389.9,0,0,-90)
    from SM_Portone import HALF, HINGE
    verify = runpy.run_path(str(here/"controllo_portone.py"))["validate_objects"]
    scene.render.fps = 24
    scene.frame_start,scene.frame_end = 1,96
    for sign in (1,-1):
        door = put("AntaIngresso",-1135.45-HINGE,sign*HALF,0,-90,mirror=sign<0)
        if sign>0:
            print("Gioco del portone", verify(frame,door))
        # Stesse due fasi di movimento e stessi perni della scena Unreal.
        for i in range(1,97):
            t = max(0.,min(1.,(i-18)*1.68/24,1.-(i-58)*1.06/24))
            door.rotation_euler.z = math.radians(90+sign*90*t*t*(3-2*t))
            door.keyframe_insert(data_path="rotation_euler",index=2,frame=i)
    scene.frame_set(1)
    put("VoxShow",-2.2,0,165,90,1.03)
    put("Caffe",-2.19,-169,166,90,.571)
    put("Pellicola",-2.19,169,166,90,.571)
    put("Imbotte",-418,0,0,90)
    put("Salotto",-677,-265,0)
    put("TavoloLettura",-642,-171,0,-12)
    put("BancoIngresso",-652,197,0,180)
    put("LampadaIngresso",-591,197,104,180)
    put("Accordo",-648,309,191,180)
    for label in ("Seminato","Quinte","Solchi"):
        put(label,-784,0,0)
    print("Pavimento a filo, superficie in m²",check_inlay(shapes["SM_Seminato"]))
    put("Tramonto",-683,-308,176)
    put("Partitura",-842,308,176,180)
    put("Felce",-499,-261,0,-35)
    put("Ficus",-962,244,0,148)
    put("NuvolaIngresso",-746,0,315)
    # Colori indicativi per la vista solida, indipendenti dai materiali
    # dinamici che il gioco applica per singolo elemento.
    bpy.data.materials["MI_Tela"].diffuse_color = (.042,.086,.11,1)
    for label, slot, rgb in (
        ("AntaIngresso","MI_Opale",(.137,.272,.288)),
        ("Portone","MI_Opale",(.137,.272,.288)),
        ("Salotto","MI_Ocra",(.46,.099,.041)),
        ("Salotto","MI_Tela",(.64,.30,.067)),
        ("Seminato","MI_InOnda",(.317,.074,.034)),
        ("Partitura","MI_Petrolio",(.042,.086,.11)),
    ):
        mesh = shapes["SM_"+label].data
        index = mesh.materials.find(slot)
        if index>=0:
            preview_mat = mesh.materials[index].copy()
            preview_mat.diffuse_color = (*rgb,1)
            mesh.materials[index] = preview_mat
    # Collezione spegnibile. I fondali indicano le superfici di appoggio
    # delle mesh e non fanno parte degli FBX del gioco.
    preview = bpy.data.collections.new("Fondali e viste di lavoro")
    scene.collection.children.link(preview)
    from comune import Model
    shell = Model()
    for sign in (-1,1):
        shell.box("MI_Tela",(-780,315*sign,160),(720,10,320))
        shell.box("MI_Tela",(-1150,210*sign,160),(20,212,320))
        shell.box("MI_Tela",(-418,451*sign,160),(20,382,320))
    shell.box("MI_Tela",(-418,0,293),(20,520,54))
    shell.box("MI_Tela",(10,0,160),(20,520,320))
    shell.box("MI_Tela",(-1150,0,271),(20,208,98))
    for sign in (-1,1):
        shell.box("MI_Tela",(-1275,216*sign,160),(230,10,320))
    shell.box("MI_Metallo",(-705,0,325),(1390,1280,10))
    shell.box("MI_Ceramica",(-784,0,-5),(712,620,10))
    shell.box("MI_Noce",(-214,0,-5),(428,1280,10))
    shell.box("MI_Noce",(-1265,0,-5),(250,422,10))
    decor = shell.finish("Fondali",500)
    for group in list(decor.users_collection):
        group.objects.unlink(decor)
    preview.objects.link(decor)

    def camera(name, at, aim):
        data = bpy.data.cameras.new(name)
        obj = bpy.data.objects.new(name, data)
        preview.objects.link(obj)
        data.lens = 21
        data.display_size = .19
        obj.location = at
        obj.rotation_euler = (Vector(aim)-Vector(at)).to_track_quat("-Z","Y").to_euler()
        return obj

    scene.camera = camera("Partenza",(-9.35,0,1.62),(0,0,1.62))
    camera("Portone",(-7.75,0,1.6),(-11.4,0,1.52))
    camera("Sopraluce",(-9.57,-.62,2.12),(-11.34,0,2.60))
    camera("Intarsio",(-8.48,.61,1.12),(-7.72,0,0))
    camera("Bussola",(-11.64,0,1.62),(-13.89,0,1.56))
    camera("Cerniera",(-11.79,.68,1.22),(-11.4,1.02,1.11))
    camera("Salotto",(-8.86,-.21,1.45),(-6.63,2.22,1))
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_location = (-6.5,0,1.35)
                view.region_3d.view_distance = 13
                view.region_3d.view_perspective = "CAMERA"
                view.shading.color_type = "MATERIAL"
                view.shading.show_cavity = True
                view.overlay.show_overlays = False
    bpy.context.view_layer.update()
    print("ingresso:",len(shapes),"modelli distinti",target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)


if __name__=="__main__":
    assemble()
