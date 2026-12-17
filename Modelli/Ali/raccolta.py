"""Modello di lavoro delle due ali. Avviare in Blender con -b --factory-startup.

Le due collezioni in scala includono le nove famiglie di finiture del 036 con le trame
incorporate e i colori di lavoro. Serramenti mobili, testi, luci e spie sono gestiti dalla prova Unreal.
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
        if obj.name.startswith('SM_Parquet'):
            layer = mesh.loops.layers.uv.active
            boards = [f for f in mesh.faces if f.normal.z>.999 and f.material_index==1]
            if not 480<len(boards)<630 or abs(obj.dimensions.x-37)>.001:
                raise ValueError("Controllare la posa del parquet sui 37 metri")
            print(obj.name,len(boards),"tavole")
            for face in boards:
                coords = [loop[layer].uv for loop in face.loops]
                if not all(.001<co.x<.999 and 0<co.y<1 for co in coords):
                    raise ValueError("Taglio del rovere esterno alla tavola")
                if len({int(co.y*16) for co in coords})!=1:
                    raise ValueError("Una tavola contiene due venature")
            wool=obj.data.materials.find('MI_Tela')
            half=set()
            for f in mesh.faces:
                if f.material_index==wool:
                    coords=[loop[layer].uv for loop in f.loops]
                    rows={int(co.y*2) for co in coords}
                    if len(rows)!=1 or not all(0.<co.x<1. and 0.<co.y<1. for co in coords):
                        raise ValueError("Taglio della lana fuori dal suo disegno")
                    half.update(rows)
            if half!={0,1}:
                raise ValueError("Manca un tappeto")
    finally:
        mesh.free()


def assemble():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Usare un processo separato con -b --factory-startup")
    here = Path(__file__).resolve().parent
    target = here.parents[1] / "Saved" / "Corridoi-VoxShow-08.blend"
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "VoxShow · Corridoi"
    sources = {}
    furniture = ("Convocazioni","AngoloLettura","Guardaroba","Caffetteria",
                 "Interfono",None,None,"Programma")

    def place(label, x, y, z=0, mirror=1, yaw=0):
        name = "SM_"+label
        if name in sources:
            raise ValueError("Il modello compare due volte, "+name)
        obj = runpy.run_path(str(here/(name+".py")))["build"](name)
        verify(obj)
        for original in list(obj.users_collection):
            original.objects.unlink(obj)
        sources[name]=obj
        group.objects.link(obj)
        obj.location = x/100,-y/100,z/100
        obj.scale.y = mirror
        obj.rotation_euler.z = math.radians(-yaw)
        return obj

    finishes = {}
    maps = {}
    def surface(obj,slot,code,tint,repeat=1):
        index=obj.data.materials.find("MI_"+slot)
        if index==-1:
            return
        key=(code,tint,repeat)
        if key not in finishes:
            mat=bpy.data.materials.new("Finitura · "+code)
            mat.diffuse_color=(*tint,1)
            nodes,links=mat.node_tree.nodes,mat.node_tree.links
            shader=nodes.get("Principled BSDF")
            shade=nodes.new("ShaderNodeMixRGB")
            shade.blend_type="MULTIPLY"
            shade.inputs[0].default_value=1
            shade.inputs[2].default_value=(*tint,1)
            shade.location=(-310,210)
            links.new(shade.outputs[0],shader.inputs["Base Color"])
            uv=nodes.new("ShaderNodeTexCoord")
            uv.location=(-1170,0)
            scale=nodes.new("ShaderNodeVectorMath")
            scale.operation="SCALE"
            scale.location=(-980,0)
            links.new(uv.outputs['UV'],scale.inputs[0])
            scale.inputs['Scale'].default_value=repeat
            for j,suffix in enumerate(("Tinta","Ruvido","Rilievo")):
                sample=nodes.new("ShaderNodeTexImage")
                if (code,suffix) not in maps:
                    path=target.parent / "Modelli" / f"T_Ali{code}_{suffix}.png"
                    image=bpy.data.images.load(str(path))
                    if j:
                        image.colorspace_settings.name="Non-Color"
                    image.pack()
                    maps[code,suffix]=image
                sample.image=maps[code,suffix]
                sample.location=(-710,320-j*335)
                links.new(scale.outputs[0],sample.inputs["Vector"])
                if j==0:
                    links.new(sample.outputs[0],shade.inputs[1])
                elif j==1:
                    links.new(sample.outputs[0],shader.inputs["Roughness"])
                else:
                    # Invertire solo il verde della normale tangente DirectX.
                    rgb=nodes.new('ShaderNodeMixRGB')
                    rgb.blend_type="DIFFERENCE"
                    rgb.location=(-385,-368)
                    rgb.inputs[0].default_value=1
                    rgb.inputs[1].default_value=(0,1,0,1)
                    links.new(sample.outputs[0],rgb.inputs[2])
                    bump=nodes.new("ShaderNodeNormalMap")
                    bump.location=(-164,-312)
                    links.new(rgb.outputs[0],bump.inputs["Color"])
                    links.new(bump.outputs[0],shader.inputs["Normal"])
            if code=="Anodizzato":
                shader.inputs["Metallic"].default_value=.68
            finishes[key]=mat
        obj.material_slots[index].material=finishes[key]

    for i,wing in enumerate(("Ristoro","Cabina")):
        sign=i*2-1
        y=460*sign
        group=bpy.data.collections.new(wing)
        scene.collection.children.link(group)
        cycle="Notte" if i else "Giorno"
        place("Fregio"+cycle,500,y,0,sign)
        place("Soglia"+wing,0,y,0,sign)
        floor=place("Parquet"+cycle,0,y,0,sign)
        for j in range(4):
            x=500+900*j
            number=i*4+j+1
            place(f"StudioAla{number:02}",x,y,0,sign)
            place("Volta"+wing if not j else f"Cielo{number:02}",x,y,320,sign)
            if furniture[number-1]:
                place(furniture[number-1],x-185,y-sign*177.63,.51,1,0 if i else 180)
        for obj in group.objects:
            surface(obj,"Noce","Frassino",(.244,.116,.059),1.4)
            surface(obj,"Metallo","Anodizzato",(.061,.073,.081),2.3)
            surface(obj,"Alluminio","Anodizzato",(.59,.61,.59),3.)
            central=obj.name=="SM_Interfono"
            surface(obj,"Ottone","Anodizzato",(.68,.396,.159) if central else (.52,.38,.21),3.)
            surface(obj,"Risvolto","Maglia",(.044,.058,.069),1.6)
            if obj==floor:
                surface(obj,"Legno","Rovere",(.755,.72,.68))
                surface(obj,"Tela",wing,(.86,.86,.85))
            else:
                surface(obj,"Legno","Frassino",(.39,.197,.09))
                if obj.name!="SM_Programma":
                    wall=obj.name.startswith(("SM_StudioAla","SM_Soglia"))
                    surface(obj,"Parete","Feltro" if wall else "Lino",(.082,.184,.18) if wall else (.357,.088,.061),.31 if wall else 1.7)
                    surface(obj,"Petrolio","Lacca",(.014,.099,.102) if central else (.021,.112,.106),2)
                    surface(obj,"Smalto","Lacca",(.052,.229,.237),2)
                    surface(obj,"Argilla","Lacca",(.535,.14,.069),2)
                    surface(obj,"Tela","Lino",(.039,.091,.111),2)
            if central or obj.name.startswith('SM_Fregio'):
                surface(obj,"Schermo","Lacca",(.008,.013,.017),1.6)
                surface(obj,"Ceramica","Lacca",(.89,.706,.479))
                surface(obj,"Avorio","Lino",(.9,.781,.556),2)
                surface(obj,"InOnda","Lacca",(.64,.026,.014),2)
        data = bpy.data.cameras.new(wing)
        camera = bpy.data.objects.new(wing,data)
        group.objects.link(camera)
        camera.location = (-.78,-y/100,1.64)
        camera.rotation_euler = Vector((1,0,-.045)).to_track_quat("-Z","Y").to_euler()
        data.lens = 21
        if not i:
            scene.camera = camera
        else:
            data = bpy.data.cameras.new("Interfono")
            detail = bpy.data.objects.new("Interfono",data)
            group.objects.link(detail)
            anchor = sources["SM_Interfono"].location
            detail.location = anchor+Vector((-.38,-2.39,1.66))
            detail.rotation_euler = (anchor+Vector((0,-.17,1.39))-detail.location).to_track_quat("-Z","Y").to_euler()
            data.lens = 26
        for j,label in enumerate(("Cinepresa","Faro di scena") if i else ("Microfono a nastro","Sassofono")):
            data=bpy.data.cameras.new(label)
            detail=bpy.data.objects.new(label,data)
            group.objects.link(detail)
            target_point=Vector(((688+1800*j+14*sign)/100,-3.04*sign,1.51))
            detail.location=target_point+Vector((-.38,-2.16*sign,.14))
            detail.rotation_euler=(target_point-detail.location).to_track_quat("-Z","Y").to_euler()
            data.lens=25

    if len(sources)!=28 or len(maps)!=27 or len({o.data for o in sources.values()})!=28:
        raise ValueError("Mancano dei modelli")
    if len([obj for obj in scene.objects if obj.type=="CAMERA"])!=7:
        raise ValueError("Manca una delle sette inquadrature dei corridoi")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_perspective = "CAMERA"
                view.shading.color_type = "MATERIAL"
                view.shading.show_cavity = True
                view.overlay.show_overlays = False
    bpy.context.view_layer.update()
    print("Corridoi:",len(sources),"modelli distinti,",len(maps),"trame, topologia e posa UV verificate",target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)


if __name__=="__main__":
    assemble()
