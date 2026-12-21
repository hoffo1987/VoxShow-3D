"""Scena e galleria della nuvola acustica. Solo Blender in background.

Prima esportare l'FBX in Saved/065/Modello. Dopo -- usare «hip tutte»,
uno o più nomi di vista, «scena» o «galleria». «provini» riduce i campioni.
"""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"Stanze"))
import SM_Nuvola as rig
from sospensione_nuvola import HANGERS

OUT = HERE.parent/"Saved"/"065"
MAPS = OUT/"Modello"
PARTS = {"hangers":"Tiranti", "feed":"Alimentazione", "diffuser":"Profilo opalino",
         "surround":"Telaio in noce", "infill":"Materassini", "cushion":"Fodera",
         "seam":"Cordoncino", "slats":"Onda"}
VIEWS = [
    ("nuvola", "La nuvola acustica", (132,-269,-327), (0,0,-18), 54, 1660,1230),
    ("gruppo", "Le dodici isole", (0,87.813,-699), (0,88,-22), 31, 1496,1536),
    ("pianta", "L’onda vista dal basso", (0,-.121,-426), (0,0,-22), 55, 1696,1080),
    ("radente", "La luce sul legno", (-179,-293,-119), (0,0,-20), 45, 1590,938),
    ("esploso", "Il montaggio", (184,-376,109), (0,0,-28), 49, 1532,1232),
    ("angolo", "La fascia curva", (139,-93,-51), (99,-49,-19), 54, 1410,968),
    ("doghe", "Il passo delle doghe", (-71,-112,-88), (-16,-23,-27), 48, 1472,955),
    ("vite", "La sede esagonale", (-13.2,-52.9,-41.3), (.1,-44.5,-27.1), 65, 1392,956),
    ("orlo", "Il cordoncino", (-67.8,-67.3,-49.7), (-85.8,-48.3,-26.4), 57, 1418,925),
    ("marchio", "La linguetta", (-13.51,-61.7,-47.6), (-6.67,-49.749,-26.501), 63, 1358,926),
    ("dorso", "Il dorso", (-141,-217,253), (0,0,-15), 44, 1536,1068),
    ("tirante", "La sospensione", (-106.01,-65.242,-.59), (-87.231,-41.806,-6.8), 51, 1320,1052),
    ("cavo", "La treccia di alimentazione", (96.71,-16.39,7.877), (72.944,-34.9,-6.122), 49, 1460,994),
    ("scatola", "Il modulo della luce", (54.288,-64.852,39.12), (67.602,-39.404,-8.93), 55, 1432,950),
]


def separate(scene):
    regions = {}
    root = rig.build("SM_Nuvola",regions)
    count = len(root.data.loop_triangles)
    parts = {"chassis":root}
    print("Sorgente",count,len(root.data.vertices),[m.name for m in root.data.materials])
    for key in (*PARTS,"chassis"):
        bm = bmesh.new()
        bm.from_mesh(root.data)
        bm.verts.index_update()
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in regions[key]],context='VERTS')
        if key=="chassis":
            mesh = root.data
        else:
            mesh = bpy.data.meshes.new(PARTS[key])
            for slot in root.data.materials:
                mesh.materials.append(slot)
            obj = bpy.data.objects.new(PARTS[key],mesh)
            obj.parent = root
            scene.collection.objects.link(obj)
            parts[key] = obj
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    assert len(root.children)==8 and sum(len(ob.data.loop_triangles) for ob in parts.values())==count
    return parts


def finishes():
    from finiture import _oak, _cloth, _satin
    for series,make in (("Vena",_oak),("Fibra",_cloth),("Studio_Satinato",_satin)):
        if not all((MAPS/f"T_{series}_{m}.png").exists() for m in ("Tinta","Rilievo","Ruvido")):
            make(MAPS)
    recipes = {rig.FABRIC:("Fibra",1.,1.),rig.FELT:("Fibra",4.,4.),
               rig.WOOD:("Vena",1.24,1.4),rig.WALNUT:("Vena",1.15,1.31),
               rig.BRASS:("Studio_Satinato",2.4,2.4),rig.INK:("Studio_Satinato",3.,3.),
               rig.LOOM:("TrecciaNuvola",1.,1.),rig.LABEL:("MarcaNuvola",1.,1.),
               rig.LINING:("FaldaNuvola",1.,1.),rig.PIPING:("FaldaNuvola",1.,1.)}
    for mat in list(bpy.data.materials):
        if mat.name not in rig.COATS:
            continue
        tree = mat.node_tree
        bs = tree.nodes.get("Principled BSDF")
        rgb,rough,metal = rig.COATS[mat.name]
        mat.diffuse_color = (*rgb,1.)
        bs.inputs["Base Color"].default_value = (*rgb,1.)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if mat.name==rig.LIGHT:
            bs.inputs["Emission Color"].default_value = (1.,.839,.621,1)
            bs.inputs["Emission Strength"].default_value = 1.65
            continue
        prefix,u,v = recipes.get(mat.name,("Officina",1.,1.))
        if prefix=="Vena":
            bs.inputs["Coat Weight"].default_value = .208
            bs.inputs["Coat Roughness"].default_value = .292
        if prefix in ("FaldaNuvola","Fibra"):
            bs.inputs["Sheen Weight"].default_value = .115
        def node(kind,x,y):
            item = tree.nodes.new("ShaderNode"+kind)
            item.location = (x,y)
            return item
        link = tree.links.new
        uv = node("VectorMath",-1470,0)
        uv.operation = "MULTIPLY"
        uv.inputs[1].default_value = (u,v,1.)
        link(node("TexCoord",-1700,0).outputs["UV"],uv.inputs[0])
        def tex(kind,y):
            img = node("TexImage",-1240,y)
            img.image = bpy.data.images.load(str(MAPS/f"T_{prefix}_{kind}.png"),check_existing=True)
            if kind!="Tinta":
                img.image.colorspace_settings.name = "Non-Color"
            if prefix=="MarcaNuvola":
                img.extension = "EXTEND"
            link(uv.outputs[0],img.inputs[0])
            return img.outputs[0]
        color = node("VectorMath",-831,354)
        color.operation = "MULTIPLY"
        color.inputs[1].default_value = rgb
        link(tex("Tinta",363),color.inputs[0])
        link(color.outputs[0],bs.inputs["Base Color"])
        gloss = node("MapRange",-831,-7)
        gloss.inputs["To Min"].default_value = rough-.255
        gloss.inputs["To Max"].default_value = rough+.255
        link(tex("Ruvido",-16),gloss.inputs[0])
        link(gloss.outputs[0],bs.inputs["Roughness"])
        flip = node("VectorMath",-833,-458)
        flip.operation = "MULTIPLY_ADD"
        flip.inputs[1].default_value = (1,-1,1)
        flip.inputs[2].default_value = (0,1,0)
        link(tex("Rilievo",-429),flip.inputs[0])
        relief = node("NormalMap",-545,-444)
        relief.inputs["Strength"].default_value = 1.15 if prefix=="Fibra" else .874
        link(flip.outputs[0],relief.inputs["Color"])
        link(relief.outputs[0],bs.inputs["Normal"])


def aim(obj,target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def area(name,location,power,w,h,rgb,look=(0,0,-.214)):
    bpy.ops.object.light_add(type="AREA",location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.shape = "RECTANGLE"
    obj.data.size = w
    obj.data.size_y = h
    obj.data.color = rgb
    obj.data.energy = power
    aim(obj,look)
    return obj


def stage(scene):
    scene.world = bpy.data.worlds.new("Ambiente")
    scene.world.color = (.079,.097,.127)
    mesh = bpy.data.meshes.new("Fondale")
    mesh.from_pydata([(-72,-72,0),(72,-72,0),(72,72,0),(-72,72,0)],[],[(3,2,1,0)])
    wall = bpy.data.objects.new("Fondale",mesh)
    scene.collection.objects.link(wall)
    coating = bpy.data.materials.new("Intonaco")
    coating.diffuse_color = (.081,.096,.114,1.)
    coating.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = coating.diffuse_color
    mesh.materials.append(coating)
    lights = [
        area("Finestra",(-2.281,-.651,-1.219),102,.619,1.841,(1,.818,.61)),
        area("Riflessione",(1.981,1.278,-1.284),41,.516,1.74,(.674,.807,1.)),
        area("Spalla",(.193,1.928,-1.661),26,1.617,.542,(1,.686,.419)),
        area("Pavimento",(.354,-.653,-3.583),43,1.544,.481,(.969,.929,.878)),
        area("Alto",(-1.368,-1.371,1.817),114,1.48,.634,(1,.883,.724)),
        area("Alto destra",(1.713,.716,1.463),83,.553,1.45,(.688,.846,1.))]
    return wall,lights


def mount():
    # La stanza lascia mezzo centimetro sopra l'origine. Nelle fotografie
    # i tamponi fra rosoni e soffitto costituiscono un supporto separato.
    pads = rig.Cloud()
    for x,y in HANGERS+[(74.,-31.)]:
        pads.rod("MI_Gomma",(x,y,0),(x,y,.5),2.44 if x!=74. else 2.82,32)
    return pads.coat("Supporto di posa",rig.COATS,1600)


def lighting():
    lights = []
    for side in (-1,1):
        for x,y,w,h in ((0,.565*side,1.937,.044),(1.064*side,0,.044,.951)):
            lights.append(area("Luce indiretta",(x,y,-.101),3.29*max(w,h),w,h,
                               (1.,.729,.466),(x,y,.005)))
    return lights


def setup(scene,mode):
    bpy.ops.object.camera_add(location=(1.87,-3.84,1.54))
    cam = bpy.context.object
    scene.camera = cam
    cam.data.clip_start = .001
    scene.render.engine = "CYCLES"
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 5
    scene.render.filter_size = 1.14
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.use_persistent_data = True
    scene.cycles.adaptive_threshold = .048
    scene.cycles.adaptive_min_samples = 3
    if "hip" in mode:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = "HIP"
            prefs.refresh_devices()
            if any(d.type=="HIP" for d in prefs.devices):
                for device in prefs.devices:
                    device.use = device.type=="HIP"
                scene.cycles.device = "GPU"
                print("Calcolo",[(d.type,d.name) for d in prefs.devices if d.use],flush=True)
        except (ValueError,TypeError,RuntimeError) as err:
            print("Calcolo su CPU",err)
    return cam


def arrangement(scene,group,objects):
    # L'asse Y del FBX cambia verso nella mappa. Le tre colonne sono distanti 232 cm.
    clones = []
    if group:
        for x in (-2.32,0.,2.32):
            for y in (3.74,.86,-.56,-1.98):
                for source in objects:
                    obj = source.copy()
                    obj.parent = None
                    obj.location += Vector((x,y,0))
                    scene.collection.objects.link(obj)
                    clones.append(obj)
        for obj in objects:
            obj.hide_render = True
    return clones


def save(scene,body):
    for ob in scene.objects:
        ob.select_set(False)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_perspective = "CAMERA"
                space.overlay.show_overlays = False
                space.shading.type = "MATERIAL"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"nuvola.blend"))


def pictures(mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    parts = separate(scene)
    finishes()
    wall,lights = stage(scene)
    normal = [obj.data.energy for obj in lights]
    pads = mount()
    halo = lighting()
    cam = setup(scene,mode)
    fill = area("Sala",(-2.5,-1.1,-3.87),683,6.17,6.25,(1.,.836,.708),(0,.88,-.25))
    bounce = area("Rimbalzo",(4.1,3.98,-3.19),414,4.59,4.83,(.697,.806,1.),(0,.88,-.22))
    cross = area("Interni",(.106,-2.613,-.672),143,1.313,1.16,(.936,.837,.79),(0,0,-.685))
    for name,title,eye,at,lens,width,height in VIEWS:
        saving = name=="nuvola" and ("tutte" in mode or "scena" in mode)
        if not (saving or "tutte" in mode or name in mode):
            continue
        group = name=="gruppo"
        fill.hide_render = bounce.hide_render = not group
        explode = name=="esploso"
        cross.hide_render = not explode
        ceiling = name not in ("esploso","dorso","tirante","cavo","scatola")
        cam.location = Vector(eye)/100
        cam.data.lens = lens
        aim(cam,Vector(at)/100)
        wall.location = (0,0,.005)
        wall.rotation_euler = (0,0,0)
        if not ceiling:
            wall.location = Vector(at)/100+(Vector(at)-Vector(eye)).normalized()*4.59
            wall.rotation_euler = (wall.location-cam.location).to_track_quat("Z","Y").to_euler()
        for i,obj in enumerate(lights):
            obj.data.energy = normal[i]*(.09 if group else 1.)
            obj.hide_render = i>=4 and ceiling
        for light in halo:
            light.hide_render = not ceiling
        pads.hide_render = not ceiling
        offsets = dict(chassis=.163,hangers=.38,diffuser=.074,feed=.364,
                       surround=-.105,infill=-.311,cushion=-.492,seam=-.492,slats=-.711)
        for k,obj in parts.items():
            obj.hide_render = False
            obj.location = (0,0,offsets[k]-(offsets["chassis"] if k!="chassis" else 0) if explode else 0.)
        copies = arrangement(scene,group,[*parts.values(),pads,*halo])
        scene.cycles.samples = 5 if "provini" in mode else 16
        scene.render.resolution_percentage = 39 if "provini" in mode else 100
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.filepath = str(OUT/(name+".png"))
        bpy.context.view_layer.update()
        if saving and "provini" not in mode:
            save(scene,parts["chassis"])
        if "tutte" in mode or name in mode:
            bpy.ops.render.render(write_still=True)
        for obj in copies:
            bpy.data.objects.remove(obj,do_unlink=True)


def gallery():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images = []
    for i,(name,title,*_) in enumerate(VIEWS,1):
        item = bpy.data.images.load(str(OUT/(name+".png")))
        item.name = f"{i:02}   {title}"
        item.use_fake_user = True
        item.pack()
        images.append(item)
    bpy.context.scene.name = "Regia · 065"
    ws = bpy.context.window.workspace
    ws.name = "Nuvola · Render Cycles"
    for screen in ws.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.type = "IMAGE_EDITOR"
                space = area.spaces.active
                space.image = images[0]
                space.mode = "VIEW"
                space.show_region_ui = False
                space.show_region_toolbar = False
                try:
                    region = next(r for r in area.regions if r.type=="WINDOW")
                    with bpy.context.temp_override(area=area,region=region):
                        bpy.ops.image.view_all(fit_view=True)
                except RuntimeError as err:
                    print(err)
            elif area.type=="OUTLINER":
                area.spaces.active.display_mode = "LIBRARIES"
    path = str(OUT/"galleria.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path,load_ui=True)
    assert any(a.type=="IMAGE_EDITOR" and a.spaces.active.image for a in bpy.context.screen.areas)
    items = [im for im in bpy.data.images if im.name[0].isdigit()]
    assert len(items)==len(VIEWS) and all(im.packed_file for im in items)
    print("Viste incorporate",len(items))


def verify():
    """Confronta l'FBX con le nove parti e rilegge le due librerie impacchettate."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"nuvola.blend"),load_ui=False)
    images = [im for im in bpy.data.images if im.source=="FILE"]
    assert len(images)==21 and all(im.packed_file for im in images)
    root = bpy.data.objects["SM_Nuvola"]
    assert {ob.name for ob in root.children}==set(PARTS.values())
    parts = [root,*root.children]
    assert all(ob.location.length<.000001 and not ob.hide_render for ob in parts)
    triangles = sum(len(ob.data.loop_triangles) for ob in parts)
    vertices = sum(len(ob.data.vertices) for ob in parts)
    slots = {m.name for m in root.data.materials}
    print("Scena verificata",len(images),len(parts),vertices,triangles,sorted(slots))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(MAPS/"SM_Nuvola.fbx"))
    obj = bpy.data.objects["SM_Nuvola"]
    assert len(bpy.context.scene.objects)==1 and len(obj.data.uv_layers)>0
    assert {m.name for m in obj.data.materials}==slots
    assert len(obj.data.loop_triangles)==triangles
    assert abs(max(v.co.z for v in obj.data.vertices))<.00001
    assert all(abs(a-b)<.00001 for a,b in zip(obj.dimensions,(2.224,1.214,.2795)))
    print("FBX verificato",tuple(round(100*v,3) for v in obj.dimensions))
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"galleria.blend"),load_ui=False)
    items = [im for im in bpy.data.images if im.name[0].isdigit()]
    assert len(items)==len(VIEWS) and all(im.packed_file for im in items)
    print("Galleria verificata",len(items))


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    bpy.context.preferences.filepaths.save_version = 0
    mode = set(sys.argv[sys.argv.index("--")+1:]) if "--" in sys.argv else {"tutte"}
    if mode-{"hip","galleria","verifica"}:
        pictures(mode)
    if "galleria" in mode or ("tutte" in mode and "provini" not in mode):
        gallery()

    if "verifica" in mode:
        verify()
