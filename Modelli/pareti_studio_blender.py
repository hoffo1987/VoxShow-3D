"""Set di sola fotografia. Le pareti e gli accessori si caricano da scene separate."""

import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE/'Ali'))
from posa_pareti_studio import MODEL, OUT, area, aim, setup, paint
from pareti_ali import gallery as corridor
from comune import Model

VIEWS = [
    ("pareti","Parete d’ingresso",(172,242,158),(19,-388,146),29,1632,1056),
    ("guscio","Rivestimenti isolati",(489,984,1696),(0,60,158),41,1600,1554),
    ("raccordi","Porta e finestra",(-87,-49,147),(85,-388,143),39,1552,1052),
    ("ingresso","Spalla in noce",(-169,-188,143),(-12,-385,112),30,1144,1584),
    ("finestra","Tagli sul tessuto",(359,-105,147),(213,-385,160),30,1594,1136),
    ("angolo","Il ritorno a sinistra",(-378,-336,38),(-432,-384,13),54,1544,1080),
    ("zoccolo","Giunzione del battiscopa",(-330,-350,24),(-311,-383,8),50,1554,1092),
    ("vite","Testa svasata",(-302.11,-372.8,9.42),(-306.478,-381.95,6.998),76,1348,918),
    ("piede","Protezione del montante",(-77,-356,15.79),(-60.49,-381.1,7.88),48,1368,1398),
    ("mitra","Taglio a quarantacinque gradi",(-83,-343,211),(-60.1,-383,225.45),57,1440,1080),
    ("spalla","Giunto sul coprifilo",(44.5,-337,128),(71.5,-386,138),55,1318,1318),
    ("davanzale","Risvolto sotto il davanzale",(56,-342,97),(78.2,-385,114),52,1440,1024),
    ("dettaglio","Binario fra le due tele",(-243.67,-365.16,96.19),(-252,-388,90.68),63,1472,1038),
    ("trama","Ordito e trama",(-231.67,-381.08,149.11),(-228,-388,150.39),63,1432,1028),
    ("fondo","Angolo della regia",(-123,135,128),(159,506,137),30,1632,1016),
    ("blu","Blu di studio",(-168,-122,124),(-71,-388,113),39,1496,988),
    ("petrolio","Verde petrolio",(-168,-122,124),(-71,-388,113),39,1496,988),
    ("vino","Rosso vino",(-168,-122,124),(-71,-388,113),39,1496,988),
    ("sabbia","Sabbia",(-168,-122,124),(-71,-388,113),39,1496,988),
    ("prugna","Prugna",(-168,-122,124),(-71,-388,113),39,1496,988),
]
COLORS = ("blu","petrolio","vino","sabbia","prugna")


def load(path,prefix,at=(0,0,0),yaw=0):
    path = (HERE.parent/path).resolve()
    with bpy.data.libraries.load(str(path),link=False) as (library,scene):
        scene.objects = [n for n in library.objects if not n.startswith(("UCX_","Camera","Fondale"))]
    items = []
    for obj in scene.objects:
        if not obj or obj.type not in ("MESH","EMPTY","CURVE","FONT"):
            continue
        root = obj
        while root.parent:
            root = root.parent
        if root.name.startswith(prefix):
            items.append(obj)
    if not items:
        raise ValueError(f"Sorgente incompleta in {path}")
    if prefix==MODEL:
        bpy.context.scene.collection.objects.link(items[0])
        return items[0]
    group = bpy.data.collections.new(path.stem.capitalize())
    bpy.context.scene.collection.children.link(group)
    parent = bpy.data.objects.new(path.stem.capitalize()+" in posa",None)
    group.objects.link(parent)
    parent.location = Vector(at)/100
    parent.rotation_euler.z = radians(yaw)
    for obj in items:
        group.objects.link(obj)
        if obj.parent is None:
            obj.parent = parent
    return group


def slab(name,center,size,color,rough=.6):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(center)/100)
    item = bpy.context.object
    item.name = name
    item.dimensions = Vector(size)/100
    coating = bpy.data.materials.new(name)
    coating.diffuse_color = (*color,1.)
    bs = coating.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color,1.)
    bs.inputs["Roughness"].default_value = rough
    item.data.materials.append(coating)
    return item


def backdrop():
    # Parete originale della sesta campata, visibile attraverso il vetro.
    m = Model()
    corridor(m,6)
    obj = m.finish("Parete del corridoio",160000)
    obj.rotation_euler.z = radians(180)
    obj.location = (.28,-5.88,0)
    return obj


def set_scene(args):
    # Gli accessori sono unicamente nel set. Le loro trasformazioni
    # rispettano la stanza di riferimento e la corsa originale della tenda.
    root = HERE.parents[2]
    if "fonti" in args:
        root = Path(args[args.index("fonti")+1])
    props = []
    if "solo" not in args:
        door = root/"porta067"/HERE.parent.name/"Saved"/"067"/"porta.blend"
        glass = root/"pareti064"/HERE.parent.name/"Saved"/"064"/"finestra.blend"
        slats = glass.with_name("boiserie.blend")
        prints = root/"stampe060"/HERE.parent.name/"Saved"/"060"/"stampe.blend"
        props.extend([
            load(slats,"SM_Listelli",(385,504,16)),
            load(prints,("01 ","02 "),(10,506,190)),
            load(door,"SM_Telaio",(0,-400,0)),
            load(glass,("SM_Finestra","Vetro della mappa","SM_Piega","Falda "),(213,-400,117),180)])
        # Muratura della pianta dietro il rivestimento, visibile nei giunti
        # fra zoccolo e telaio. Il centro della parete è a Y -400.
        for x,z,w,h in ((-247.5,160,385,320),(0,270,110,100),(68.5,160,27,320),
                        (213,58.5,262,117),(213,279.5,262,81),(392,160,96,320)):
            props.append(slab("Supporto in muratura",(x,-400,z),(w-.002,18.632,h-.002),
                              (.021,.028,.034),.86))
    if "parquet" in args:
        path = Path(args[args.index("parquet")+1])
        name = args[args.index("parquet")+2]
        props.append(load(path,name))
    else:
        props.append(slab("Piano di posa",(0,60,-.715),(879,899,2),(.108,.064,.043),.395))
    props.extend([
        slab("Schermo superiore",(0,60,321.3),(890,910,2),(.124,.132,.13)),
        slab("Fondo",(20,-771,170),(1710,3,378),(.069,.096,.134)),
        slab("Suolo esterno",(0,-584,-1.2),(1836,395,2),(.119,.078,.049)),
        backdrop()])
    lights = [
        area("Galleria",(1.888,-6.8,2.994),153,3.376,1.18,(1.,.766,.458),(2.15,-7.59,1.43)),
        area("Corridoio",(2.22,-5.52,1.71),96,3.61,1.93,(.586,.74,1.),(2.42,-7.53,1.97)),
        area("Angolo della regia",(2.101,2.356,2.213),127,3.231,2.073,(.672,.812,1.),(4.29,4.78,1.2)),
        area("Finestra",(.607,-.566,1.104),51,2.536,2.514,(.954,.897,.848),(2.,-3.77,.68)),
        area("Diffusore sinistro",(-2.141,.51,2.119),182,3.122,3.243,(1.,.839,.656),(-1.,-2.21,.1)),
        area("Diffusore destro",(2.281,-.035,2.219),167,3.112,3.854,(.828,.907,1.),(2.,-2.116,.3)),
        area("Rimbalzo",(.165,2.911,2.136),198,3.151,2.611,(.936,.842,.742),(1.6,4.52,.411)),
        area("Fondo",(2.215,4.804,3.121),84,3.613,.237,(1.,.728,.435),(2.215,4.841,.891)),
        area("Lama sul tessuto",(-2.581,-3.662,3.124),56,3.291,.196,(1.,.681,.394),(-2.581,-3.69,.872)),
        area("Radente",(-.081,-3.662,3.124),29,1.678,.196,(1.,.811,.614),(-.081,-3.69,.872)),
        area("Controcampo",(2.504,-3.662,3.124),61,3.487,.196,(.701,.84,1.),(2.504,-3.69,.872)),
        area("Porta",(-1.747,-1.414,1.732),41,.716,1.516,(.724,.855,1.),(.097,-3.88,1.225)),
        area("Controluce",(2.182,-4.191,1.836),92,2.374,1.16,(.761,.845,1.),(1.82,-2.14,.6))]
    return props,lights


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
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"studio.blend"))


def pictures(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    root = load(OUT/"pareti.blend",MODEL)
    scene.world = bpy.data.worlds.new("Ambiente")
    scene.world.color = (.095,.124,.149)
    cam = setup(scene,args)
    scene.view_settings.exposure = -.61
    props,lights = set_scene(args)
    scene.frame_set(1)
    fill = area("Zenitale",(.27,.682,9.441),8713,7.82,7.31,(1.,.876,.726),(0,.66,0))
    turn = area("Spalla",(-3.251,-3.563,.534),4.723,.347,.578,
                (1.,.766,.62),(-3.158,-3.883,.073))
    corner = area("Angolo",(-3.779,-3.154,.756),15,.534,.633,
                  (1.,.792,.52),(-4.27,-3.816,.135))
    dobby = area("Ordito",(-2.659,-3.801,1.491),7.3,.181,.196,
                 (.923,.934,1.),(-2.28,-3.88,1.5))
    draft = "provini" in args
    target = OUT/"Provini" if draft else OUT
    target.mkdir(exist_ok=True,parents=True)
    for name,title,eye,at,lens,width,height in VIEWS:
        saving = name=="pareti" and ("tutte" in args or "scena" in args)
        if not (saving or "tutte" in args or name in args):
            continue
        index = COLORS.index(name) if name in COLORS else 0
        if root["Tinta"]!=index:
            paint(root,index)
        corner.hide_render = name!="angolo"
        dobby.hide_render = name!="trama"
        cam.location = Vector(eye)/100
        cam.data.lens = lens
        aim(cam,Vector(at)/100)
        fill.hide_render = name!="guscio"
        turn.hide_render = name not in ("angolo","zoccolo","vite")
        for item in [*props,*lights]:
            if item.hide_render!=(name=="guscio"):
                item.hide_render = name=="guscio"
        scene.cycles.samples = 4 if draft else 16
        scene.render.resolution_percentage = 34 if draft else 100
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.filepath = str(target/(name+".png"))
        bpy.context.view_layer.update()
        if saving and not draft:
            save(scene,root)
        if "tutte" in args or name in args:
            bpy.ops.render.render(write_still=True)
    if not draft and ("tutte" in args or "scena" in args):
        bpy.ops.wm.open_mainfile(filepath=str(OUT/"studio.blend"),load_ui=False)
        files = [im for im in bpy.data.images if im.source=="FILE" and im.users]
        assert all(im.packed_file for im in files)
        paint(bpy.data.objects[MODEL],0)
        print("Mappe incorporate nel set",len(files),flush=True)


def verify_set():
    """Verifica del set completo con i serramenti 064/067 e il pavimento 068."""
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"studio.blend"),load_ui=False)
    bpy.context.view_layer.update()
    body = bpy.data.objects[MODEL]

    def meshes(name):
        return [obj for obj in bpy.context.scene.objects if obj.type=="MESH"
                and any(group.name.startswith(name) for group in obj.users_collection)]

    def tree(obj):
        vertices = [obj.matrix_world@v.co for v in obj.data.vertices]
        faces = [list(t.vertices) for t in obj.data.loop_triangles]
        return BVHTree.FromPolygons(vertices,faces,all_triangles=True)

    wall = tree(body)
    for name in ("Porta","Finestra"):
        items = meshes(name)
        assert items,name
        for item in items:
            assert not wall.overlap(tree(item)),item.name
        print(name,len(items),"pezzi senza interferenze",flush=True)

    # Verifica i quattro sormonti misurando la sommità delle doghe.
    # Per il lato dell'ingresso si esclude il traverso della soglia.
    flooring = [100*(o.matrix_world@v.co) for o in meshes("Parquet") for v in o.data.vertices]
    assert flooring and abs(max(p.z for p in flooring)-.285)<.0001
    boards = [p for p in flooring if abs(p.z-.285)<.0001 and abs(p.x)>60]
    seal = [100*v.co for v in body.data.vertices if abs(100*v.co.z-.285)<.0001]
    margins = []
    for sign in (-1,1):
        inside = min(sign*x for x,y,z in seal if sign*x>425 and abs(y-60)<340)
        margins.append(max(sign*p.x for p in boards)-inside)
        inside = min(sign*y for x,y,z in seal if sign*y>370 and 75<abs(x)<416)
        margins.append(max(sign*p.y for p in boards)-inside)
    print("Sormonti della guarnizione in cm",[round(n,3) for n in margins],flush=True)
    assert min(margins)>=1.
    for index in range(len(COLORS)):
        paint(body,index)


def gallery():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images = []
    for i,(name,title,*_) in enumerate(VIEWS,1):
        item = bpy.data.images.load(str(OUT/(name+".png")))
        item.name = f"{i:02}   {title}"
        item.use_fake_user = True
        item.pack()
        images.append(item)
    bpy.context.scene.name = "Studio · 069"
    ws = bpy.context.window.workspace
    ws.name = "Pareti · Render Cycles"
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
    bpy.context.preferences.filepaths.save_version = 0
    path = str(OUT/"galleria.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path,load_ui=True)
    assert any(a.type=="IMAGE_EDITOR" and a.spaces.active.image for a in bpy.context.screen.areas)
    items = [im for im in bpy.data.images if im.name[0].isdigit()]
    assert len(items)==len(VIEWS) and all(im.packed_file for im in items)
    print("Viste incorporate",len(items))


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    bpy.context.preferences.filepaths.save_version = 0
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["tutte"]
    if set(args)-{"hip","galleria","verifica"}:
        pictures(args)
    if "verifica" in args:
        verify_set()
    if "galleria" in args or ("tutte" in args and "provini" not in args):
        gallery()
