"""Assembla la sala per lavorare in Blender in un processo separato con -b --factory-startup.

La posa e i materiali servono al confronto con il gioco. Fanno fede le luci e le scritte in Unreal.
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
        if obj.name=="SM_PosaRistoro":
            layer=mesh.loops.layers.uv.active
            wood=obj.data.materials.find('MI_Legno')
            boards=[f for f in mesh.faces if f.material_index==wood and f.normal.z>.999]
            if len(boards)<200:
                raise ValueError("Mancano doghe nel pavimento")
            for f in boards:
                coords=[loop[layer].uv for loop in f.loops]
                if not all(.001<co.x<.999 and 0<co.y<1 for co in coords) or len({int(co.y*16) for co in coords})!=1:
                    raise ValueError("Taglio del rovere fuori dalla tavola")
    finally:
        mesh.free()


def assemble():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Usare un processo separato con -b --factory-startup")
    here = Path(__file__).resolve().parent
    target = here.parents[1] / "Saved" / "Ristoro-VoxShow-037-02.blend"
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "VoxShow · Sala ristoro"
    sources = {}
    def place(label, x, y, z=0, yaw=0):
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
            if bpy.app.version < (5,0,0):
                mat.use_nodes=True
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
                    path=target.parent / "Modelli" / f"T_{code}_{suffix}.png"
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
            if code=="AliAnodizzato":
                shader.inputs["Metallic"].default_value=.68
            finishes[key]=mat
        obj.material_slots[index].material=finishes[key]


    group=bpy.data.collections.new("Architettura")
    scene.collection.children.link(group)
    place("PosaRistoro",0,0,0)
    place("ParetiRistoro",0,0,0)
    place("SerraRistoro",0,0,0)
    place("SoffittoRistoro",0,0,0)
    place("LampadarioRistoro",0,0,0)

    group=bpy.data.collections.new("Caffè di scena")
    scene.collection.children.link(group)
    place("BarParete",0,0,0.51)
    place("BarBanco",0,0,0.51)
    place("BarScorte",0,0,0.51)
    place("BarEspresso",0,0,0.51)
    place("BarDolci",0,0,0.51)
    place("BarServizio",0,0,0.51)

    group=bpy.data.collections.new("Conversazione")
    scene.collection.children.link(group)
    place("SalottoLuna",35,417,1.15)
    place("SalottoConca",-165,244,1.15)
    place("SalottoAla",222,224,1.15)
    place("SalottoPausa",40,280,1.15)

    group=bpy.data.collections.new("Giochi e musica")
    scene.collection.children.link(group)
    place("Spuma",-282,-487,0.51)
    place("Calcetto",-314,308,0.51)
    place("RadioVisione",446,0,0,90)
    place("Dischi",446,0,0.51,90)

    for name,obj in sources.items():
        surface(obj,"Ottone","AliAnodizzato",(.68,.382,.146),3)
        surface(obj,"Metallo","AliAnodizzato",(.053,.059,.064),2)
        surface(obj,"Alluminio","AliAnodizzato",(.69,.72,.734),3)
        surface(obj,"Schermo","AliLacca",(.008,.014,.02),1.6)
        surface(obj,"InOnda","AliLacca",(.758,.034,.015),1.56)
        surface(obj,"Noce","AliFrassino",(.242,.101,.045),1.4)
        surface(obj,"Avorio","AliLino",(.86,.716,.474),3)
        surface(obj,"Tela","AliLino",(.028,.144,.155),6.25)
        if name=="SM_PosaRistoro":
            surface(obj,"Miele","AliLino",(.874,.377,.065),5)
        else:
            surface(obj,"Miele","AliLacca",(.963,.391,.072),3)
        if name=="SM_PosaRistoro":
            surface(obj,"Legno","AliRovere",(.704,.637,.581))
            surface(obj,"Petrolio","FoyerVerde",(.851,.887,.851),.32)
            surface(obj,"Argilla","FoyerRosso",(.892,.8,.778),.51)
            surface(obj,"Ceramica","Graniglia",(.869,.813,.701),.84)
            surface(obj,"Risvolto","AliFeltro",(.017,.082,.094),2)
            surface(obj,"Smalto","AliLino",(.049,.238,.208),5)
        else:
            surface(obj,"Legno","AliFrassino",(.476,.241,.102),1.13)
            surface(obj,"Petrolio","AliLacca",(.017,.13,.124),.53)
            surface(obj,"Argilla","AliLacca",(.65,.129,.06),1.63)
            surface(obj,"Ceramica","FoyerOnice" if name in ("SM_BarBanco","SM_BarParete") else "AliLacca",(.89,.768,.56),.73)
            surface(obj,"Risvolto","AliMaglia",(.047,.065,.071),1.69)
            surface(obj,"Smalto","AliLacca",(.029,.195,.204),2)
        if name=="SM_PosaRistoro":
            surface(obj,"Ocra","AliLino",(.91,.68,.372),1.7)
        elif name=="SM_BarDolci":
            surface(obj,"Ocra","AliFeltro",(.87,.409,.086))
        else:
            surface(obj,"Ocra","FoyerSaia",(.657,.284,.046),1.2)
        if name=="SM_ParetiRistoro":
            surface(obj,"Parete","AliFeltro",(.097,.235,.225),.57)
        elif name=="SM_RadioVisione":
            surface(obj,"Parete","AliLino",(.049,.103,.116),1.37)
        else:
            surface(obj,"Parete","FoyerSaia",(.489,.092,.039),1.1)

    group=bpy.data.collections.new("Viste e luci")
    scene.collection.children.link(group)
    shots=(
        ("insieme",(-366.5,57,156),(62,-70,130)),
        ("caffe",(-114,-95,162),(45,379,138)),
        ("espresso",(59.5,287,158.5),(75,425,143)),
        ("merenda",(144.5,193,146.5),(159,272,119)),
        ("bibite",(-265,200,137.5),(-282,449,112)),
        ("calcio",(-191.5,-190.5,152.5),(-310,-309,69)),
        ("divano",(33.5,87.5,133),(35,-327,133)),
        ("tavolo",(-1.5,-170,114.5),(36,-279,50)),
        ("luci",(-29.5,3,116),(26,-250,283)),
        ("ascolto",(65,12.5,158),(413,0,143)),
        ("dischi",(243,96.5,117),(410,82,74)),
        ("ritorno",(303,-134.5,157.5),(-192,68,136)),
    )
    for label,eye,aim in shots:
        data=bpy.data.cameras.new(label)
        camera=bpy.data.objects.new(label,data)
        group.objects.link(camera)
        camera.location=Vector(eye)/100
        camera.rotation_euler=(Vector(aim)/100-camera.location).to_track_quat("-Z","Y").to_euler()
        data.lens=20
        if label=="insieme":
            scene.camera=camera

    for x,y,z,p in ((40,-280,215,95),(10,267,271,120),(-255,0,276,88),(273,28,277,80)):
        data=bpy.data.lights.new("Diffusore","AREA")
        data.energy=p
        data.size=1.5
        data.color=(1,.83,.68)
        lamp=bpy.data.objects.new("Diffusore",data)
        group.objects.link(lamp)
        lamp.location=Vector((x,y,z))/100
    if len(sources)!=19 or len(maps)!=36 or len({o.data for o in sources.values()})!=19:
        raise ValueError("Controllare i modelli e le finiture")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_perspective = "CAMERA"
                view.shading.color_type = "MATERIAL"
                view.shading.show_cavity = True
                view.overlay.show_overlays = False
    bpy.context.view_layer.update()
    print("Ristoro:",len(sources),"modelli distinti,",len(maps),"trame, topologia e posa UV verificate",target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)


if __name__=="__main__":
    assemble()
