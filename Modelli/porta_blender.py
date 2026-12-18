"""Scena fotografica e verifiche della porta dello studio, solo Blender.

Esportare prima anta e telaio in Saved/067/Modello. Dopo -- usare «hip tutte»,
uno o più nomi di vista, «scena» o «galleria». «provini» riduce i campioni.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"Stanze"))
sys.path.insert(0,str(HERE/"Ali"))
import SM_Porta
import SM_Telaio
import cerniera_porta as rig
from comune import PANEL_DEPTH, door_dimensions, material
from pareti_ali import wall
from regia import FRONT

OUT = HERE.parent/"Saved"/"067"
MAPS = OUT/"Modello"
VIEWS = [
    ("porta","Entrata dello studio",(-169,-389,145),(-38,0,126),50,1614,1622,0),
    ("chiusa","Rovere a libro",(-8,-374,121),(-3,0,117),51,1200,1648,0),
    ("aperta","Dalla soglia",(-116,-322,148),(-24,15,118),44,1560,1636,51),
    ("sala","Dalla sala di registrazione",(108,324,148),(2,0,116),45,1276,1630,0),
    ("passaggio","Apertura completa",(78,-324,137),(-22,19,118),44,1352,1548,90),
    ("maniglia","La presa in noce",(19,-38,116),(40.8,-5,102.2),55,1552,1230,0),
    ("cilindro","Rotore del cilindro",(39.8,-18.7,100.3),(44.5,-3.15,96.4),74,1392,1138,0),
    ("nottolino","Chiusura interna",(54.6,34.4,110.3),(40.9,4.1,100.1),53,1408,1152,0),
    ("taglio","Serratura sul bordo",(17.1,132.1,108.1),(-8.1,98.4,101.2),51,1398,1492,66),
    ("incontro","Piastra di incontro",(13.8,14.4,106.3),(53.45,0,101.2),59,1072,1492,85),
    ("cerniera","Il perno aperto",(-35.6,-14,120.4),(-53,.89,114.41),54,1284,1408,86),
    ("battuta","Battuta e guarnizioni",(18.1,-19.3,201.1),(52.51,-2.14,218.5),63,1392,1038,72),
    ("soglia","Soglia a scomparsa",(18.9,114.1,7.7),(-8.42,97.3,3.8),63,1488,1098,66),
    ("intarsio","Intarsio in ottone",(25.2,-43.1,169.6),(0,-2,175.91),61,1474,1126,0),
    ("onda","L’onda alla base",(-12.1,-31.5,13.4),(0,-2,17.52),59,1490,945,0),
    ("tenuta","Profilo inferiore senza pavimento",(5.4,107.2,-11.2),(-10.3,94.2,.6),56,1496,1100,66),
    ("presa","Testa della presa in noce",(20.6,-17.2,107.1),(33.19,-7.55,103.45),68,1472,1086,0),
    ("targa","Segnaletica del corridoio",(-17.7,-231,149),(-90,-11.2,169),52,1410,1488,0),
]


def model():
    leaf = SM_Porta.build("SM_Porta")
    frame = SM_Telaio.build("SM_Telaio")
    for obj in (leaf,frame):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
        bm.free()
        print("Geometria",obj.name,len(obj.data.vertices),len(obj.data.loop_triangles),flush=True)
    for obj in list(bpy.data.objects):
        if obj.name.startswith("UCX_"):
            bpy.data.objects.remove(obj,do_unlink=True)
    leaf.parent = frame
    leaf.location = (-door_dimensions()[3]/2,PANEL_DEPTH/2,0)
    return leaf


LOOK = {
    **rig.COATS,
    "MI_Parete":((.043,.084,.093),.782,0.),
    "MI_Schermo":((.009,.014,.017),.331,.031),
    "MI_Tela":((.222,.190,.144),.728,0.),
    "MI_Petrolio":((.033,.132,.134),.396,.23),
    "MI_Alluminio":((.381,.416,.433),.378,.781),
    "MI_Opale":((1.,.839,.621),.271,0.),
    "MI_InOnda":((.495,.021,.009),.334,0.),
}

def finishes():
    from finiture import _oak, _cloth, _satin
    for series,make in (("Vena",_oak),("Fibra",_cloth),("Studio_Satinato",_satin)):
        if not all((MAPS/f"T_{series}_{m}.png").exists() for m in ("Tinta","Rilievo","Ruvido")):
            make(MAPS)
    recipes = {rig.LINER:("Fibra",1.,1.), "MI_Parete":("Fibra",.325,.325),
               rig.OAK:("Vena",1.,1.),rig.WALNUT:("Vena",1.24,1.3),
               rig.VENEER:("RoverePorta",1.,1.),rig.WOOD:("NoceLeggio",1.,1.),
               rig.BRASS:("OttonePorta",1.,1.),rig.INLAY:("Studio_Satinato",2.4,2.4)}
    for mat in list(bpy.data.materials):
        if mat.name not in LOOK:
            continue
        tree = mat.node_tree
        bs = tree.nodes.get("Principled BSDF")
        rgb,rough,metal = LOOK[mat.name]
        mat.diffuse_color = (*rgb,1.)
        bs.inputs["Base Color"].default_value = (*rgb,1.)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if mat.name in ("MI_Opale","MI_InOnda"):
            bs.inputs["Emission Color"].default_value = (*rgb,1.)
            bs.inputs["Emission Strength"].default_value = .478 if mat.name=="MI_InOnda" else 1.65
            continue
        prefix,u,v = recipes.get(mat.name,("Officina",1.,1.))
        if prefix in ("Vena","NoceLeggio","RoverePorta"):
            bs.inputs["Coat Weight"].default_value = .208
            bs.inputs["Coat Roughness"].default_value = .292
        if prefix in ("Fibra",):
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
            if prefix in ("RoverePorta","NoceLeggio"):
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


def area(name,location,power,w,h,rgb,look=(0,0,1.131)):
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
    # L'imbotte e la spia sono quelle della prima ala. Soltanto nel set
    # fotografico si ribalta la parete davanti al telaio e si aggiunge il testo.
    hall = rig.Door()
    wall(hall,1)
    for p in hall.vertices:
        p.y = -190-p.y
    hall.faces = [tuple(reversed(f)) for f in hall.faces]
    hall.finish("Parete del corridoio",65000)
    for label,x,z,h,b in (("01",-115,167,54,49),("STUDIO",-109,121,9,47)):
        bpy.ops.object.text_add(location=(x/100,-.193,z/100),rotation=(radians(90),0,0))
        obj = bpy.context.object
        obj.name = "Segnaletica "+label
        obj.data.body = label
        font = Path("C:/Windows/Fonts/arialbd.ttf")
        if font.is_file():
            obj.data.font = bpy.data.fonts.load(str(font),check_existing=True)
        obj.data.align_x = obj.data.align_y = "CENTER"
        obj.data.size = h/100
        obj.data.extrude = .0008
        obj.data.materials.append(material("MI_Avorio"))
        bpy.context.view_layer.update()
        obj.scale.x = min(1.,b/100/obj.dimensions.x)
        bpy.ops.object.convert(target="MESH")
    for curve in list(bpy.data.curves):
        if not curve.users:
            bpy.data.curves.remove(curve)
    for font in list(bpy.data.fonts):
        if font.filepath.lower().endswith("arialbd.ttf"):
            bpy.data.fonts.remove(font,do_unlink=True)
    # Il set è indipendente dai due FBX. Alle spalle, una parete fonoassorbente
    # chiude il campo nelle foto ad anta aperta, con illuminazione radente.
    m = rig.Door()
    for s in (-1,1):
        m.box("MI_Tela",(s*252.5,0,179),(395,20,358))
        m.box(rig.WALNUT,(s*58.1,11.31,110.5),(6,2.88,221),.581,.241)
        m.box(rig.INLAY,(s*57.211,12.76,111),(.48,.33,219.3),.154,.071)
        m.box(rig.WALNUT,(s*243,11.56,6),(365,3.825,12),.421,.186)
        for i in range(10):
            m.box("MI_Parete",(s*(80+37.5*i),11.35,162),(36.99,300,3.42),1.843,.69,4,FRONT)
        for i in range(16):
            m.box(rig.OAK,(s*(100.4+5.416*i),14.51,154),(3.125,3.24,283),.193,.148)
    m.box("MI_Tela",(0,0,289),(110,20,138))
    m.box(rig.WALNUT,(0,11.31,222.9),(122,2.895,4.14),.432,.263)
    m.box("MI_Parete",(0,11.622,270),(122,89.3,3.18),1.513,.91,4,FRONT)
    # Piano di posa con giunto a filo, nessun rilievo nel passaggio.
    m.box(rig.DARK,(0,0,-1.34),(900,1280,2.111))
    for i in range(-26,26):
        m.box(rig.WALNUT,(0,11+i*22,-.662),(899,21.948,1.321),.153,.086)
    m.box(rig.IRON,(0,0,-.116),(106.48,5.63,.285),.131,.064)
    for s in (-1,1):
        m.box(rig.INLAY,(0,s*2.39,.011),(105.63,.21,.057),.083,.021)
    m.box(rig.IRON,(0,492,162),(1045,11,330))
    for i in range(-10,11):
        m.box("MI_Parete",(i*52,483,157),(51.37,299,7.471),3.49,1.63,5,FRONT)
    for i in range(60):
        m.box(rig.WALNUT,((i-39.5)*7.5,478,170),(4.5,6.45,296),.519,.286)
    m.box("MI_Opale",(0,475,234),(330,1.5,1.91),.572,.29)
    for s in (-1,1):
        m.box("MI_Parete",(s*391,247,162),(9,483,329))
    m.finish("Allestimento fotografico",88000)
    area("Porta",(-1.85,-1.95,2.81),116,.667,2.311,(1.,.823,.651))
    area("Riflessione destra",(1.741,-1.019,1.952),63,.477,2.36,(.69,.815,1.))
    area("Taglio superiore",(-.136,-.664,2.924),33,1.438,.211,(1.,.762,.484))
    area("Luce di sala",(2.25,1.21,2.23),103,1.33,2.71,(1.,.853,.674))
    area("Riflesso di sala",(-1.869,1.28,1.346),76,.419,2.148,(.649,.786,1.))
    area("Controlluce",(.126,1.332,2.741),49,1.489,.436,(1.,.701,.437))
    area("Ingresso",(.373,2.117,1.091),19,.512,.974,(1.,.823,.616),(-.079,.998,.86))
    area("Riflesso basso",(.333,-1.647,.597),8,.398,.796,(1.,.839,.633),(0,0,.412))
    area("Fondale",(0,3.718,2.992),109,3.171,.592,(1.,.721,.467),(0,4.8,1.13))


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
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"porta.blend"))


def pictures(mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    leaf = model()
    stage(scene)
    finishes()
    cam = setup(scene,mode)
    base = area("Luce sottoporta",(.114,.744,-.207),12,.668,.624,(.878,.942,1.),(-.103,.942,.006))
    rim = area("Luce della battuta",(.221,-.165,1.73),6,.221,.607,(1.,.876,.719),(.526,-.01,2.184))
    for name,title,eye,at,lens,width,height,angle in VIEWS:
        saving = name=="porta" and ("tutte" in mode or "scena" in mode)
        if not (saving or "tutte" in mode or name in mode):
            continue
        bpy.data.objects["Allestimento fotografico"].hide_render = name=="tenuta"
        base.hide_render = name!="tenuta"
        rim.hide_render = name!="battuta"
        leaf.rotation_euler.z = radians(angle)
        cam.location = Vector(eye)/100
        cam.data.lens = lens
        aim(cam,Vector(at)/100)
        scene.cycles.samples = 5 if "provini" in mode else 22
        scene.render.resolution_percentage = 36 if "provini" in mode else 100
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.filepath = str(OUT/(name+".png"))
        bpy.context.view_layer.update()
        if saving and "provini" not in mode:
            save(scene,leaf)
        if "tutte" in mode or name in mode:
            bpy.ops.render.render(write_still=True)


def gallery():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images = []
    for i,(name,title,*_) in enumerate(VIEWS,1):
        item = bpy.data.images.load(str(OUT/(name+".png")))
        item.name = f"{i:02}   {title}"
        item.use_fake_user = True
        item.pack()
        images.append(item)
    bpy.context.scene.name = "Studio · 067"
    ws = bpy.context.window.workspace
    ws.name = "Porta · Render Cycles"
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
    """Controlli geometrici eseguiti sui due FBX riletti da Blender."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"porta.blend"),load_ui=False)
    images = [im for im in bpy.data.images if im.source=="FILE"]
    assert len(images)==21 and all(im.packed_file for im in images)
    root = bpy.data.objects["SM_Telaio"]
    leaf = bpy.data.objects["SM_Porta"]
    assert leaf.parent==root and leaf.rotation_euler.z==0
    assert (leaf.location-Vector((-.53,.02,0))).length<.000001
    print("Mappe incorporate",len(images))
    source = {obj.name:(len(obj.data.loop_triangles),{m.name for m in obj.data.materials})
              for obj in (leaf,root)}
    # Due importazioni distinte impediscono a Blender di rinominare i materiali condivisi.
    for name in source:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.fbx_import(filepath=str(MAPS/(name+".fbx")))
        obj = bpy.data.objects[name]
        count,slots = source[name]
        assert len(obj.data.uv_layers)>0 and obj.location.length<.000001
        assert {m.name for m in obj.data.materials}==slots
        assert len(obj.data.loop_triangles)==count
        print("FBX",name,count,len(obj.data.vertices),len(slots),
              [round(100*v,4) for v in obj.dimensions],flush=True)
    # Ricomponiamo la coppia appena verificata per provare le sole geometrie.
    bpy.ops.wm.fbx_import(filepath=str(MAPS/"SM_Porta.fbx"))
    objs = bpy.data.objects
    assert len(objs)==6 and len([m for m in objs if m.name.startswith("UCX_SM_Telaio")])==3
    assert all(abs(a-b)<.00001 for a,b in zip(objs["UCX_SM_Porta_00"].dimensions,(1.06,.04,2.19)))
    assert all(abs(a-b)<.0006 for a,b in zip(objs["SM_Telaio"].dimensions,(1.10,.20,2.20)))
    verts = [v.co*100 for v in objs["SM_Porta"].data.vertices]
    assert 0<min(v.z for v in verts) and max(v.z for v in verts)<220
    for side in (-1,1):
        hands = [v.x-53 for v in verts if (v.y+2)*side>3.]
        assert sum(hands)/len(hands)>27.5
    # Volumi semplici di collisione. Il massimo ingombro è vicino alla
    # chiusura, quando lo spigolo esterno passa davanti alla battuta.
    slab = [v.co*100 for v in objs["UCX_SM_Porta_00"].data.vertices]
    frame = [[v.co*100 for v in objs[f"UCX_SM_Telaio_{i:02}"].data.vertices] for i in range(3)]
    right = min(v.x for v in frame[1])
    left = max(v.x for v in frame[0])
    head = min(v.z for v in frame[2])
    clearance = []
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    moving,fixed = objs["SM_Porta"].data,objs["SM_Telaio"].data
    target = BVHTree.FromPolygons([v.co.copy() for v in fixed.vertices],
                                  [list(f.vertices) for f in fixed.polygons],all_triangles=True)
    coords = [v.co.copy() for v in moving.vertices]
    faces = [list(f.vertices) for f in moving.polygons]
    for i in range(91):
        a = radians(i)
        x = [v.x*cos(a)-v.y*sin(a)-53 for v in slab]
        clearance.append(min(right-max(x),min(x)-left))
        matrix = Matrix.Translation(Vector((-.53,.02,0))) @ Matrix.Rotation(a,4,'Z')
        turned = BVHTree.FromPolygons([matrix @ v for v in coords],faces,all_triangles=True)
        assert not turned.overlap(target),f"Contatto fra le superfici a {i} gradi"
    assert min(clearance)>.27 and head-max(v.z for v in slab)>.199
    assert max(v.x for v in slab)-53+1>right
    print("Giochi minimi in mm",round(min(clearance)*10,3),round((head-max(v.z for v in slab))*10,3))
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
