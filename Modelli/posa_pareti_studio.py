"""Scena autonoma delle quattro pareti, nel riferimento di BuildStudio."""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"Stanze"))
import SM_ParetiStudio
from tappezzeria_studio import COATS, FABRIC, WALNUT, EBONY, PAINTS

OUT = HERE.parent/"Saved"/"069"
MAPS = OUT/"Modello"
MODEL = "SM_ParetiStudio"


def finishes():
    for mat in list(bpy.data.materials):
        if mat.name not in COATS:
            continue
        tree = mat.node_tree
        bs = tree.nodes.get("Principled BSDF")
        rgb,rough,metal = COATS[mat.name]
        mat.diffuse_color = (*rgb,1.)
        bs.inputs["Base Color"].default_value = (*rgb,1.)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        prefix = {FABRIC:"TramaPareti",WALNUT:"NocePareti",EBONY:"NocePareti"}.get(mat.name,"Officina")
        if prefix=="NocePareti":
            bs.inputs["Coat Weight"].default_value = .211
            bs.inputs["Coat Roughness"].default_value = .287
        elif mat.name==FABRIC:
            bs.inputs["Sheen Weight"].default_value = .088
            bs.inputs["Sheen Roughness"].default_value = .64
        def node(kind,x,y):
            item = tree.nodes.new("ShaderNode"+kind)
            item.location = (x,y)
            return item
        link = tree.links.new
        uv = node("TexCoord",-1522,0)
        def tex(kind,y):
            img = node("TexImage",-1240,y)
            img.image = bpy.data.images.load(str(MAPS/f"T_{prefix}_{kind}.png"),check_existing=True)
            if kind!="Tinta":
                img.image.colorspace_settings.name = "Non-Color"
            link(uv.outputs["UV"],img.inputs[0])
            return img.outputs[0]
        color = node("VectorMath",-831,354)
        color.label = "Tint" if mat.name==FABRIC else "Finitura"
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
        relief.inputs["Strength"].default_value = .826 if prefix=="TramaPareti" else .879
        link(flip.outputs[0],relief.inputs["Color"])
        link(relief.outputs[0],bs.inputs["Normal"])


def paint_control(obj):
    # Le cinque tinte di SetPaint agiscono solo sul rivestimento.
    # Espressioni semplici, utilizzabili anche senza esecuzione di script.
    obj["Tinta"] = 0
    obj.id_properties_ui("Tinta").update(min=0,max=4,description=
        "0 Blu, 1 Petrolio, 2 Vino, 3 Sabbia, 4 Prugna")
    mat = obj.data.materials[FABRIC]
    tint = next(n for n in mat.node_tree.nodes if n.label=="Tint")
    for channel in range(3):
        curve = tint.inputs[1].driver_add("default_value",channel)
        driver = curve.driver
        var = driver.variables.new()
        var.name = "paint"
        var.type = "SINGLE_PROP"
        var.targets[0].id = obj
        var.targets[0].data_path = '["Tinta"]'
        driver.expression = "+".join(f"{rgb[channel]}*(paint=={i})" for i,rgb in enumerate(PAINTS))


def paint(obj,index):
    obj["Tinta"] = index
    obj.update_tag()
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    mat = obj.data.materials[FABRIC].evaluated_get(graph)
    tint = next(n for n in mat.node_tree.nodes if n.label=="Tint")
    found = tint.inputs[1].default_value
    assert (Vector(PAINTS[index])-Vector(found)).length<.00001,(found[:],PAINTS[index])


def model():
    obj = SM_ParetiStudio.build(MODEL)
    for helper in list(bpy.data.objects):
        if helper.name.startswith("UCX_"):
            bpy.data.objects.remove(helper,do_unlink=True)
    finishes()
    paint_control(obj)
    return obj


def check(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    bm.free()
    islands = {}
    indices = list(range(len(obj.data.vertices)))
    def root(k):
        while indices[k]!=k:
            indices[k] = indices[indices[k]]
            k = indices[k]
        return k
    for edge in obj.data.edges:
        i,j = edge.vertices
        indices[root(j)] = root(i)
    for tri in obj.data.loop_triangles:
        i = root(tri.vertices[0])
        base = obj.data.vertices[i].co
        a,b,c = (obj.data.vertices[j].co-base for j in tri.vertices)
        islands[i] = islands.get(i,0)+a.dot(b.cross(c))/6
    flipped = [(i,round(1e6*vol,6)) for i,vol in islands.items() if vol<=0]
    print(obj.name,len(obj.data.vertices),len(obj.data.loop_triangles),
          [m.name for m in obj.data.materials],len(islands),len(flipped),flipped[:5],flush=True)
    assert not flipped
    # Incastri fra parti diverse ammessi. Ogni singola parte deve avere
    # triangoli senza autointersezioni e coordinate del tessuto non collassate.
    mesh = obj.data
    tris = [tuple(t.vertices) for t in mesh.loop_triangles]
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],tris,all_triangles=True)
    crossings = [(i,j) for i,j in tree.overlap(tree)
                 if i<j and root(tris[i][0])==root(tris[j][0])
                 and set(tris[i]).isdisjoint(tris[j])]
    uv = mesh.uv_layers.active.data
    collapsed = []
    for t in mesh.loop_triangles:
        a,b,c = (uv[k].uv for k in t.loops)
        if abs((b-a).cross(c-a))<1e-14:
            collapsed.append((t.index,t.material_index))
    print("Autointersezioni",len(crossings),crossings[:4],"UV nulle",len(collapsed),collapsed[:4],flush=True)
    assert not crossings and not collapsed
    assert (obj.dimensions-Vector((8.8,9.,3.2))).length<.001
    assert obj.location.length<1e-6 and obj.parent is None
    assert obj.rotation_euler.to_matrix().is_identity and tuple(obj.scale)==(1.,1.,1.)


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
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"pareti.blend"))


def generate():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    obj = model()
    check(obj)
    scene.world = bpy.data.worlds.new("Luce diffusa")
    scene.world.color = (.063,.071,.098)
    for i,x in enumerate((-2.,2.)):
        area("Softbox "+str(i+1),(x,.61,4.96),451,3.8,5.6,(1,.842,.714),(x,.61,.364))
    cam = setup(scene,())
    cam.location = (4.531,7.812,17.521)
    cam.data.lens = 40
    aim(cam,(0,.6,1.43))
    scene.render.resolution_x = scene.render.resolution_y = 1500
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 18
    save(scene,obj)
    verify()


def verify():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"pareti.blend"),load_ui=False)
    images = [im for im in bpy.data.images if im.source=="FILE"]
    assert len(images)==9 and all(im.packed_file for im in images)
    root = bpy.data.objects[MODEL]
    for i in range(len(PAINTS)):
        paint(root,i)
    count = len(root.data.loop_triangles)
    slots = {m.name for m in root.data.materials}
    assert [ob.name for ob in bpy.data.objects if ob.type=="MESH"]==[MODEL]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(MAPS/(MODEL+".fbx")))
    obj = bpy.data.objects[MODEL]
    assert len(obj.data.uv_layers)>0 and obj.location.length<.000001
    assert {m.name for m in obj.data.materials}==slots
    assert len(obj.data.loop_triangles)==count
    shapes = [m for m in bpy.data.objects if m.name.startswith("UCX_"+MODEL)]
    assert len(shapes)==9 and len(bpy.data.objects)==10
    assert all(len(m.data.vertices)==8 for m in shapes)
    for m in shapes:
        x,y,z = [100*v for v in m.dimensions]
        c = sum((v.co for v in m.data.vertices),Vector())*(100/8)
        if c.y< -387:
            assert abs(c.x)-x*.5>=54.999 or c.z-z*.5>=219.999
            assert (c.x+x*.5<=82.001 or c.x-x*.5>=343.999 or
                    c.z+z*.5<=117.001 or c.z-z*.5>=238.999)
    print("FBX e scena verificati",len(images),count,len(slots),len(shapes),tuple(obj.dimensions))


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    generate()
