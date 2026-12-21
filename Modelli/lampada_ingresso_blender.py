"""084 · Inventario con i totali, un solo modello per sottosessione, foto reali e brief prima
di modellare, Blender sempre tramite MCP, qualità da primo piano per ogni parte. Unreal e partita
solo alla fine su richiesta esplicita. Eseguire con runpy.run_path in modalità oggetto."""
from collections import defaultdict
from pathlib import Path
import json
import runpy
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "Saved" / "084"
NAME = "SM_LampadaIngresso"
AXIS = Vector((-61, 0, 104))
TOL = 0.0001  # cm, cioè un micron


def check_seats(points, spans, triangles):
    """Verificare l'intera impronta fra i filetti, anche dopo la triangolazione FBX."""
    from math import hypot
    def vertices(name):
        start,end,_ = spans[name]
        return points[start:end]
    def radial(p):
        return hypot(p.x,p.y)

    enamel = vertices("enamel")
    radii = sorted({round(radial(p),4) for p in enamel if abs(p.z-3.08)<TOL})
    assert len(radii)==4, radii
    inner,outer = radii[1:3]
    deck = [f for f in triangles["enamel"]
            if all(abs(points[i].z-3.08)<TOL and inner-TOL<=radial(points[i])<=outer+TOL for i in f)]
    field = BVHTree.FromPolygons(points,deck,all_triangles=True)
    ring = vertices("dial")
    y = (min(p.y for p in ring)+max(p.y for p in ring))/2
    radius = max(hypot(p.x,p.y-y) for p in ring)
    # Il filetto esterno è un poligono. Confrontare anche le corde fra i vertici.
    rim = [p for p in enamel if abs(p.z-3.08)<TOL and abs(radial(p)-outer)<TOL]
    apothem = min(radial((a+b)*.5) for a,b in zip(rim,rim[1:]+rim[:1]))
    clearance = -y-radius-inner, apothem+y-radius
    assert min(clearance)>.25, ("Ghiera oltre la sede",clearance)
    outline = [p for p in ring if abs(hypot(p.x,p.y-y)-radius)<TOL]
    assert len(outline)>=96
    for p in outline+[Vector((0,y,3.08))]:
        hit = field.ray_cast(Vector((p.x,p.y,5)),Vector((0,0,-1)))[0]
        assert hit is not None and abs(hit.z-3.08)<TOL, "Impronta non sostenuta"
    assert min(p.z for p in outline)<3.08<max(p.z for p in outline)
    # Le dimensioni delle superfici di appoggio vengono lette sulle parti tornite.
    def distance(p):
        return hypot(p.x,p.y-y)
    cap = vertices("cap")
    peak = max(p.z for p in cap)
    flat = max(distance(p) for p in cap if abs(p.z-peak)<TOL)
    mark = flat-max(map(distance,vertices("marker")))
    assert mark>.025
    scale_radii = sorted({round(distance(p),4) for p in ring if abs(p.z-3.26)<TOL})
    assert len(scale_radii)==4
    for label in ["bezel"]+["tick"+str(i) for i in range(-10,11)]:
        rr = [distance(p) for p in vertices(label)]
        assert scale_radii[1]<min(rr) and max(rr)<scale_radii[2], label
    for i in range(4):
        assert all(inner<radial(p)<apothem for p in vertices(f"washer{i}"))
    for i in range(3):
        assert all(29.68<p.z<30.16 for p in vertices(f"stud{i}"))
    return dict(asse_y_mm=round(y*10,3),diametro_mm=round(radius*20,3),
                margine_interno_mm=round(clearance[0]*10,3),
                margine_esterno_minimo_mm=round(clearance[1]*10,3),
                margine_indice_mm=round(mark*10,3),vertici_bordo_verificati=len(outline))


def inspect_lamp(obj, parts):
    """Su entrambe le triangolazioni ricostruire gli appoggi a partire dalle superfici."""
    data = obj.data
    data.calc_loop_triangles()
    bm = bmesh.new()
    try:
        bm.from_mesh(data)
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges), "Cucitura aperta o invertita"
    finally:
        bm.free()
    assert obj.location.length < 1e-6 and len(data.uv_layers) > 0
    assert min(t.area for t in data.loop_triangles) > 1e-12
    points = [(obj.matrix_world @ v.co) * 100 for v in data.vertices]
    assert abs(max(p.z for p in points) - 48) < TOL
    assert abs(min(p.z for p in points)) < TOL
    assert abs(max(p.x for p in points) - 19.5) < TOL
    assert abs(min(p.x for p in points) + 19.5) < TOL
    spans = {}
    labels = []
    for label, stop, seats in parts:
        assert label not in spans and stop > len(labels)
        spans[label] = (len(labels), stop, set(seats))
        labels.extend([label] * (stop - len(labels)))
    assert len(labels) == len(points)
    triangles = defaultdict(list)
    for t in data.loop_triangles:
        a, b, c = t.vertices
        assert labels[a] == labels[b] == labels[c]
        triangles[labels[a]].append((a, b, c))
    trees, bounds, contacts, rest = {}, {}, defaultdict(set), {}
    for key, (start, stop, seats) in spans.items():
        local = points[start:stop]
        faces = [(a - start, b - start, c - start) for a, b, c in triangles[key]]
        volume = sum((local[a] - local[0]).dot((local[b] - local[0]).cross(local[c] - local[0]))
                     for a, b, c in faces) / 6
        assert volume > 0, (key, "Normali interne", volume)
        tree = BVHTree.FromPolygons(local, faces, all_triangles=True)
        for i, j in tree.overlap(tree):
            if i < j and set(faces[i]).isdisjoint(faces[j]):
                raise ValueError(f"{key} ripiegato sui triangoli {i} e {j}")
        lo = tuple(map(min, zip(*local)))
        hi = tuple(map(max, zip(*local)))
        if lo[2] <= TOL:
            floor = [p + AXIS for p in local if p.z <= TOL]
            assert all(-74 <= p.x <= 74 and abs(p.y) < 35.89 for p in floor)
            rest[key] = dict(vertici=len(floor), quota_mm=round(lo[2] * 10, 6),
                             margine_retro_cm=round(35.89 - max(p.y for p in floor), 3))
        for other, check in trees.items():
            amin, amax = bounds[other]
            if any(lo[i] > amax[i] + TOL or hi[i] < amin[i] - TOL for i in (2, 0, 1)):
                continue
            if tree.overlap(check) or any(check.find_nearest(p, TOL)[0] is not None for p in local):
                contacts[key].add(other)
                contacts[other].add(key)
        trees[key] = tree
        bounds[key] = (lo, hi)
    missing = {k: sorted(seats - contacts[k]) for k, (_, _, seats) in spans.items() if seats - contacts[k]}
    unexpected = {k: sorted(found - spans[k][2] - {n for n in found if k in spans[n][2]})
                  for k, found in contacts.items()}
    extra = {k: v for k, v in unexpected.items() if v}
    assert not missing and not extra, ("Innesti mancanti", missing, "Incroci inattesi", extra)
    reached = set(rest)
    pending = list(rest)
    while pending:
        new = contacts[pending.pop()] - reached
        reached.update(new)
        pending.extend(new)
    assert reached == set(spans), ("Parti isolate", set(spans) - reached)
    return dict(vertici=len(points), triangoli=len(data.loop_triangles), volumi=len(reached),
                materiali=sorted(m.name.split(".")[0] for m in data.materials),
                sedi=check_seats(points,spans,triangles),
                appoggi=rest, contatti=sum(map(len, contacts.values())) // 2)


def export_and_check(scene, obj, parts):
    """Esportare solo la lampada. Rileggere in un secondo ambiente vuoto."""
    assert bpy.context.scene == scene and obj.name == NAME
    for ob in scene.objects:
        ob.select_set(ob == obj)
    bpy.context.view_layer.objects.active = obj
    path = str(OUT / (NAME + ".fbx"))
    ok = bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, use_selection=True,
                                  bake_anim=False, axis_forward="Y", axis_up="Z", apply_unit_scale=True,
                                  apply_scale_options="FBX_SCALE_UNITS", use_mesh_modifiers=True,
                                  use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False)
    assert "FINISHED" in ok
    window = bpy.context.window
    staging = bpy.data.scenes.new("084 · FBX · Lampada")
    try:
        window.scene = staging
        assert "FINISHED" in bpy.ops.wm.fbx_import(filepath=path)
        bpy.context.view_layer.update()
        imported, = staging.objects
        assert imported.type == "MESH" and imported.name.startswith(NAME)
        mismatch = max((imported.matrix_world @ b.co - a.co).length
                       for a, b in zip(obj.data.vertices, imported.data.vertices))
        assert mismatch * 100 < TOL, ("Scarto sul ritorno", mismatch)
        check = inspect_lamp(imported, parts)
        return check, mismatch * 1000
    finally:
        window.scene = scene


# Coordinate in metri rispetto al piede. Per il ritorno dopo l'FBX la camera
# guarda gli oggetti da sotto e la superficie di appoggio viene nascosta.
VIEWS = {
    "01-lampada": ((.435,-1.204,.485),(0,0,.24),84,1232,1456),
    "02-retro": ((-.76,1.08,.67),(.012,.036,.217),83,1232,1456),
    "03-variatore": ((.097,-.215,.152),(0,-.061,.042),76,1376,1200),
    "04-cavo": ((.297,.448,.239),(.039,.177,.019),65,1360,1200),
    "05-opalina": ((.432,-.652,.087),(0,.003,.349),65,1472,1120),
    "06-fondo": ((.151,-.212,-.478),(0,0,.01),72,1312,1192),
    "07-pomolo": ((-.127,-.154,.565),(0,.0,.464),67,1384,1040),
    "08-uscita": ((-.102,.261,.079),(0,.11,.015),81,1360,1112),
    "09-passacavo": ((.163,.321,.095),(.089,.258,.008),75,1384,1104),
    "10-profilo": ((.168,-.098,.070),(0,-.06165,.034),88,1376,1000),
    "11-sede": ((0,-.068,.277),(0,-.056,.032),54,1376,1144),
}


def paint(key):
    palette = {
        "MI_Ottone": ((.76,.428,.142),.265,.935),
        "MI_Smalto": ((.007,.093,.091),.22,.19),
        "MI_Opale": ((.94,.76,.565),.215,0.),
        "MI_Metallo": ((.043,.032,.024),.34,.72),
        "MI_Schermo": ((.013,.018,.021),.46,0.),
        "MI_Tela": ((.012,.02,.018),.62,.02),
        "top": ((.41,.335,.245),.34,0.),
        "wall": ((.013,.044,.048),.72,0.),
    }
    mat = bpy.data.materials.new("084 · " + key)
    tree = mat.node_tree
    link = tree.links.new
    nodes = tree.nodes
    bs = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    color, roughness, metallic = palette[key]
    mat.diffuse_color = (*color,1)
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = roughness
    if key in ("MI_Smalto","MI_Opale"):
        bs.inputs['Coat Weight'].default_value = .37
        bs.inputs['Coat Roughness'].default_value = .127
    pos = nodes.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale, detail, source=pos):
        tex = nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = detail
        link(source,tex.inputs['Vector'])
        return tex.outputs[0]
    def gradient(value, colors):
        ramp = nodes.new('ShaderNodeValToRGB')
        items = ramp.color_ramp.elements
        items.remove(items[1])
        for i,(level,tint) in enumerate(colors):
            item = items.new(level) if i else items[0]
            item.color = (*tint,1)
            item.position = level
        link(value,ramp.inputs[0])
        return ramp.outputs[0]
    if key == "MI_Opale":
        distance = nodes.new('ShaderNodeVectorMath')
        distance.operation = 'DISTANCE'
        distance.inputs[1].default_value = (0,0,.37)
        link(pos,distance.inputs[0])
        glow = gradient(distance.outputs[1],[(.01,(1,.55,.18)),(.099,(1,.693,.423)),
                                              (.142,(1,.543,.276)),(.2,(.58,.27,.12))])
        link(glow,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = 1.92
    if key == "MI_Ottone":
        brushed = nodes.new('ShaderNodeVectorMath')
        brushed.operation = 'MULTIPLY'
        brushed.inputs[1].default_value = (68,68,4130)
        link(pos,brushed.inputs[0])
        grain = noise(1.0,2.1,brushed.outputs[0])
        link(gradient(grain,[(.18,(.203,)*3),(.83,(.341,)*3)]),bs.inputs['Roughness'])
        tint = gradient(noise(231,3.8),[(.15,(.483,.219,.066)),(.48,color),(.88,(.96,.622,.254))])
        link(tint,bs.inputs['Base Color'])
    elif key == "MI_Smalto":
        grain = noise(1790,2)
        link(gradient(noise(93,4.7),[(.19,(.003,.045,.043)),(.48,color),(.82,(.011,.142,.139))]),
             bs.inputs['Base Color'])
    elif key == "MI_Tela":
        textile = nodes.new('ShaderNodeTexCoord').outputs['UV']
        grain = noise(3600,1.42,textile)
        link(gradient(grain,[(.13,(.003,.005,.004)),(.44,color),(.83,(.078,.086,.084))]),
             bs.inputs['Base Color'])
        bs.inputs['Sheen Weight'].default_value = .18
    elif key == "top":
        stone = gradient(noise(246,1.94),[(.26,(.141,.121,.083)),(.326,(.276,.207,.142)),
                                            (.365,(.50,.407,.321)),(.66,(.531,.487,.362)),
                                            (.716,(.8,.74,.529)),(.79,(.93,.84,.69))])
        link(stone,bs.inputs['Base Color'])
        grain = noise(1572,2.76)
    else:
        grain = noise(2354,2.4)
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = {"MI_Opale":.038,"MI_Tela":.316,"top":.116}.get(key,.089)
    bump.inputs['Distance'].default_value = .000153 if key=="MI_Tela" else .000051
    link(grain,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def compose(scene,obj):
    for i,slot in enumerate(obj.data.materials):
        obj.data.materials[i] = paint(slot.name.split(".")[0])
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type == prefs.compute_device_type for d in prefs.devices):
        scene.cycles.device = 'GPU'
    scene.cycles.max_bounces = 6
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = .016
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new("084 · Luce di sala")
    scene.world.color = (.13,.156,.17)
    def place(label, data, at, target=None):
        piece = bpy.data.objects.new("084 · "+label,data)
        scene.collection.objects.link(piece)
        piece.location = at
        if target is not None:
            piece.rotation_euler = (Vector(target)-piece.location).to_track_quat('-Z','Y').to_euler()
        return piece
    # Due superfici di studio, tenute fuori dall'esportazione.
    for key,verts in (
        ("top",[(-3,-.36,0),(3,-.36,0),(3,.359,0),(-3,.359,0)]),
        ("wall",[(-3,1.6,-2),(3,1.6,-2),(3,1.6,3),(-3,1.6,3)]),
        ("wall",[(-3,-1.7,-2),(-3,-1.7,3),(3,-1.7,3),(3,-1.7,-2)]),
        ("wall",[(-4,-2,-.04),(4,-2,-.04),(4,2,-.04),(-4,2,-.04)])):
        mesh = bpy.data.meshes.new("084 · "+key)
        mesh.from_pydata(verts,[],[(0,1,2,3)])
        piece = place(key,mesh,(0,0,0))
        mesh.materials.append(paint(key))
        piece["floor"] = key=="top" or verts[0][2]==-.04
    for label,at,power,w,h,color,target in (
        ("Soffusa",(-.615,-.725,.91),11.7,.64,.91,(1,.836,.725),(0,0,.22)),
        ("Lama",(.61,-.32,.42),4.8,.105,1.1,(1,.94,.838),(0,0,.21)),
        ("Finestra",(.46,.59,.79),18.1,.473,.89,(.661,.845,1),(0,0,.21)),
        ("Profilo",(-.7,.345,.359),6.2,.19,.63,(1,.71,.415),(0,0,.19)),
        ("Rimbalzo",(0,.14,-.664),8.,.57,.64,(1,.92,.79),(0,0,0))):
        light = bpy.data.lights.new("084 · "+label,'AREA')
        light.energy = power
        light.shape = 'RECTANGLE'
        light.color = color
        light.size,light.size_y = w,h
        placed = place(label,light,at,target)
        placed["bottom"] = label=="Rimbalzo"
    for label,(at,target,lens,w,h) in VIEWS.items():
        camera = bpy.data.cameras.new("084 · "+label)
        camera.sensor_fit = 'HORIZONTAL'
        camera.lens = lens
        camera.clip_start = .002
        cam = place(label,camera,at,target)
        cam["shot"] = label


def render(scene,label,quick):
    scene.camera = next(o for o in scene.objects if o.get("shot")==label)
    below = label=="06-fondo"
    for ob in scene.objects:
        if ob.get("floor"):
            ob.hide_render = below
        if ob.get("bottom"):
            ob.hide_render = not below
    scene.render.resolution_x,scene.render.resolution_y = VIEWS[label][-2:]
    scene.render.resolution_percentage = 42 if quick else 100
    scene.cycles.samples = 5 if quick else (28 if label == "03-variatore" else 16)
    scene.render.filepath = str(OUT / (("prova-" if quick else "") + label+".png"))
    assert "FINISHED" in bpy.ops.render.render(write_still=True,scene=scene.name)


def prepare(final=False):
    """Eseguire da Blender MCP. Conservare i materiali del file e la scena attiva."""
    import importlib.util
    window = bpy.context.window
    previous = window.scene
    original_path = sys.path[:]
    try:
        assert bpy.context.mode == "OBJECT"
        OUT.mkdir(exist_ok=True,parents=True)
        scene = bpy.data.scenes.new("084 · Lampada" if final else "084 · Luci di prova")
        window.scene = scene
        scene.unit_settings.system = 'METRIC'
        model = runpy.run_path(str(HERE/"Ingresso"/(NAME+".py")))
        spec = importlib.util.spec_from_file_location('comune084',HERE/"comune.py")
        local = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(local)
        # Leggere i nomi degli slot standard. Solo l'oggetto nuovo riceve i materiali da studio.
        local.material = lambda key: bpy.data.materials.get(key) or bpy.data.materials.new(key)
        model["build"].__globals__["Model"] = local.Model
        parts = []
        obj = model["build"](NAME if final else NAME+"_084",parts)
        bpy.context.view_layer.update()
        stats = {"sorgente":inspect_lamp(obj,parts)}
        if final:
            stats["fbx"],stats["scarto_mm"] = export_and_check(scene,obj,parts)
            assert stats["sorgente"] == stats["fbx"]
            (OUT/"misure.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
        compose(scene,obj)
        return scene.name,stats
    finally:
        window.scene = previous
        sys.path[:] = original_path


def shoot(scene_name, numbers, quick=False, save=False):
    window = bpy.context.window
    previous = window.scene
    try:
        scene = bpy.data.scenes[scene_name]
        assert scene.name.startswith("084 · ") and len([o for o in scene.objects if o.get("shot")])==len(VIEWS)
        window.scene = scene
        for number in numbers:
            render(scene,list(VIEWS)[number-1],quick)
        if save:
            scene.camera = next(o for o in scene.objects if o.get("shot")=="01-lampada")
            for ob in scene.objects:
                if ob.get("floor"):
                    ob.hide_render = False
                if ob.get("bottom"):
                    ob.hide_render = True
            scene.render.resolution_x,scene.render.resolution_y = VIEWS["01-lampada"][-2:]
            scene.render.filepath = str(OUT/"01-lampada.png")
            bpy.data.libraries.write(str(OUT/"Lampada.blend"),{scene},fake_user=True,compress=True)
    finally:
        window.scene = previous


def on_counter():
    """Confronta le esportazioni del banco e della lampada alle quote di DressVoxFoyer."""
    window = bpy.context.window
    previous = window.scene
    try:
        scene = bpy.data.scenes.new("084 · Appoggi sul banco · FBX")
        window.scene = scene
        scene.unit_settings.system = 'METRIC'
        for path in (OUT.parent/"083"/"SM_BancoIngresso.fbx", OUT/(NAME+".fbx")):
            assert "FINISHED" in bpy.ops.wm.fbx_import(filepath=str(path))
        bank, = (o for o in scene.objects if o.name.startswith("SM_BancoIngresso"))
        lamp, = (o for o in scene.objects if o.name.startswith(NAME))
        volumes = [o for o in scene.objects if o.name.startswith("UCX_SM_BancoIngresso")]
        assert len(volumes)==2
        for o in volumes:
            o.hide_set(True)
        lamp.location = AXIS*.01
        bpy.context.view_layer.update()
        top = [(bank.matrix_world @ v.co)*100 for v in bank.data.vertices]
        pts = [(lamp.matrix_world @ v.co)*100 for v in lamp.data.vertices]
        assert abs(min(p.z for p in pts)-104)<TOL
        surface = [tuple(t.vertices) for t in bank.data.loop_triangles
                   if all(abs(top[v].z-104) < TOL for v in t.vertices)]
        slab = BVHTree.FromPolygons(top,surface,all_triangles=True)
        on_plane = [p for p in pts if p.z-104 < TOL]
        assert len(on_plane) > 500 and all(slab.find_nearest(p)[3] < TOL for p in on_plane)
        props = [tuple(t.vertices) for t in bank.data.loop_triangles if any(top[v].z>104+TOL for v in t.vertices)]
        assert props
        items = BVHTree.FromPolygons(top,props,all_triangles=True)
        form = BVHTree.FromPolygons(pts,[tuple(t.vertices) for t in lamp.data.loop_triangles],all_triangles=True)
        assert not form.overlap(items)
        # Identificare i punti più vicini sui due oggetti, senza usare i soli limiti rettangolari.
        dist = min(items.find_nearest(p)[3] for p in pts if p.z<110 and p.x>-57 and p.y<1)
        stats = dict(vertici_in_appoggio=len(on_plane),quota_cm=104,incroci_accessori=0,
                     distanza_minima_campionata_piede_cm=round(dist,4),scene=scene.name)
        (OUT/"appoggi.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
        return stats
    finally:
        window.scene = previous


def inspect_export(scene_name):
    """Fotografare una copia dell’FBX riletto da on_counter, in coordinate locali."""
    window = bpy.context.window
    previous = window.scene
    try:
        pair = bpy.data.scenes[scene_name]
        imported, = [ob for ob in pair.objects if ob.name.startswith(NAME)]
        scene = bpy.data.scenes.new("084 · Riscontro visivo FBX")
        window.scene = scene
        model = imported.copy()
        model.data = imported.data.copy()
        model.location = (0,0,0)
        scene.collection.objects.link(model)
        compose(scene,model)
        for label in ("01-lampada","02-retro","03-variatore","06-fondo","09-passacavo",
                      "10-profilo","11-sede"):
            scene.camera = next(ob for ob in scene.objects if ob.get("shot")==label)
            for ob in scene.objects:
                if ob.get("floor"):
                    ob.hide_render = label=="06-fondo"
                if ob.get("bottom"):
                    ob.hide_render = label!="06-fondo"
            scene.render.resolution_x,scene.render.resolution_y = VIEWS[label][-2:]
            scene.render.resolution_percentage = 42
            scene.render.filepath = str(OUT/("fbx-"+label+".png"))
            scene.cycles.samples = 6
            assert "FINISHED" in bpy.ops.render.render(write_still=True,scene=scene.name)
        return scene.name
    finally:
        window.scene = previous
