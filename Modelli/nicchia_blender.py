"""Posa in Blender della nicchia e controllo delle otto coppie di cifre."""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from nicchia import BODY, DIGITS, FACE, LENS, WOOD, FELT, PALETTE, build

OUT = HERE.parent/"Saved"/"071"
MAPS = OUT/"Modello"
AT = (-4.38,0.,1.66)
PRESETS = ((.446,.292,1.),(.04,.88,.68),(1.,.21,.08))


def finishes():
    for mat in list(bpy.data.materials):
        if mat.name not in PALETTE:
            continue
        tree = mat.node_tree
        bs = tree.nodes.get("Principled BSDF")
        rgb,rough,metal = PALETTE[mat.name]
        mat.diffuse_color = (*rgb,1.)
        bs.inputs["Base Color"].default_value = (*rgb,1.)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        prefix = {FELT:"FeltroNicchia",WOOD:"NoceLeggio"}.get(mat.name,"Officina")
        if prefix=="NoceLeggio":
            bs.inputs["Coat Weight"].default_value = .211
            bs.inputs["Coat Roughness"].default_value = .287
        elif mat.name==LENS:
            bs.inputs["Emission Color"].default_value = (1.,.638,.344,1.)
            bs.inputs["Emission Strength"].default_value = 4.65
        elif mat.name==FACE:
            bs.inputs["Coat Weight"].default_value = .29
            bs.inputs["Coat Roughness"].default_value = .238
        elif mat.name==FELT:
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
        color.label = "Finitura"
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
        relief.inputs["Strength"].default_value = .826 if prefix=="FeltroNicchia" else .879
        link(flip.outputs[0],relief.inputs["Color"])
        link(relief.outputs[0],bs.inputs["Normal"])


def choose(root,index):
    root["Sala"] = index
    root.update_tag()
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    visible = [ob.name for ob in root.children if not ob.hide_render]
    assert visible==[DIGITS[index-1]],(index,visible)


def control(root):
    root["Luce"] = 0
    root.id_properties_ui("Luce").update(min=0,max=2,description="0 Lavanda   1 Laguna   2 Tramonto")
    led = root.data.materials[LENS].node_tree.nodes.get("Principled BSDF")
    for channel in range(3):
        curve = led.inputs["Emission Color"].driver_add("default_value",channel)
        driver = curve.driver
        var = driver.variables.new()
        var.name = "luce"
        var.type = "SINGLE_PROP"
        var.targets[0].id = root
        var.targets[0].data_path = '["Luce"]'
        driver.expression = "+".join(f"{rgb[channel]}*(luce=={i})" for i,rgb in enumerate(PRESETS))
    root["Sala"] = 1
    root.id_properties_ui("Sala").update(min=1,max=8,description="Numero della sala da 01 a 08")
    for number,name in enumerate(DIGITS,1):
        obj = bpy.data.objects[name]
        obj.parent = root
        for key in ("hide_render","hide_viewport"):
            curve = obj.driver_add(key)
            driver = curve.driver
            var = driver.variables.new()
            var.name = "sala"
            var.type = "SINGLE_PROP"
            var.targets[0].id = root
            var.targets[0].data_path = '["Sala"]'
            driver.expression = f"sala!={number}"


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
    if obj.name==BODY:
        assert (obj.dimensions-Vector((.09152,1.12,1.50))).length<.001
    else:
        assert obj.dimensions.y<.89 and obj.dimensions.z<.69
    return len(obj.data.vertices),len(tris),len(islands),len(crossings),len(collapsed)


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
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"nicchia.blend"))


def verify():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"nicchia.blend"),load_ui=False)
    images = [im for im in bpy.data.images if im.source=="FILE" and im.users]
    assert len(images)==9 and all(im.packed_file for im in images)
    root = bpy.data.objects[BODY]
    assert len(root.children)==8
    for i,rgb in enumerate(PRESETS):
        root["Luce"] = i
        root.update_tag()
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        led = root.data.materials[LENS].evaluated_get(graph).node_tree.nodes.get("Principled BSDF")
        assert (Vector(rgb)-Vector(led.inputs["Emission Color"].default_value[:3])).length<.00001
    print("Tre colori verificati",flush=True)
    for number in range(1,9):
        choose(root,number)
        child = bpy.data.objects[DIGITS[number-1]]
        assert (child.matrix_world.translation-Vector(AT)).length<.00001
    print("Mappe incorporate",len(images),"numeri verificati",len(root.children),flush=True)


def generate(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    objs = [build(name) for name in (BODY,*DIGITS)]
    for helper in list(bpy.data.objects):
        if helper.name.startswith("UCX_"):
            bpy.data.objects.remove(helper,do_unlink=True)
    bpy.context.view_layer.update()
    for obj in objs:
        check(obj)
    root = objs[0]
    finishes()
    root.location = AT
    control(root)
    choose(root,1)
    scene.world = bpy.data.worlds.new("Luce diffusa")
    scene.world.color = (.095,.105,.139)
    area("Pannello",(-2.861,-.893,2.38),47.,1.31,1.09,(1.,.791,.558),(-4.3,0.,1.5))
    area("Riflesso",(-3.834,1.73,2.14),32.,.9,1.841,(.677,.818,1.),(-4.34,0.,1.67))
    cam = setup(scene,args)
    cam.location = (-1.89,-.956,1.881)
    cam.data.lens = 49
    aim(cam,(-4.31,0,1.66))
    scene.render.resolution_x = 1220
    scene.render.resolution_y = 1500
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 18
    save(scene,root)
    verify()


if __name__=="__main__":
    if not bpy.app.background:
        raise RuntimeError("Usare Blender in background")
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    generate(args)
