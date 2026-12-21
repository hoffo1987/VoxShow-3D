"""086 · Inventario con i totali, un solo modello per sottosessione, foto reali e brief prima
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
OUT = HERE.parent / "Saved" / "086"
NAME = "SM_TavoloLettura"
from math import hypot, pi, cos

TOL = 0.00012  # cm

def inspect_table(obj, parts):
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
    assert abs(min(p.z for p in points))<TOL
    assert abs(max(hypot(p.x,p.y) for p in points)-30.06)<TOL
    spans = {}
    labels = []
    for label, stop, seats, group in parts:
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
            floor = [p for p in local if p.z <= TOL]
            assert all(hypot(p.x,p.y) < 19.48 for p in floor)
            rest[key] = len(floor)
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
                sedi=check_seats(points,spans,triangles,trees,parts),
                appoggi=rest, contatti=sum(map(len, contacts.values())) // 2)


def shapes(scene):
    copies = sorted([ob for ob in scene.objects if ob.name.startswith("UCX_"+NAME)], key=lambda ob:ob.name)
    assert len(copies)==3
    return copies


def export_and_check(scene, obj, parts):
    """Esportare a triangoli con i tre UCX. Reimportare in una scena separata."""
    assert bpy.context.scene == scene and obj.name == NAME
    hulls = shapes(scene)
    for ob in scene.objects:
        ob.select_set(ob == obj or ob in hulls)
    bpy.context.view_layer.objects.active = obj
    path = str(OUT / (NAME + ".fbx"))
    ok = bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, use_selection=True,
                                  bake_anim=False, axis_forward="Y", axis_up="Z", apply_unit_scale=True,
                                  apply_scale_options="FBX_SCALE_UNITS", use_mesh_modifiers=True,
                                  use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False)
    assert "FINISHED" in ok
    window = bpy.context.window
    staging = bpy.data.scenes.new("086 · Rilettura FBX")
    try:
        window.scene = staging
        assert "FINISHED" in bpy.ops.wm.fbx_import(filepath=path)
        bpy.context.view_layer.update()
        assert len(staging.objects)==4
        imported, = [ob for ob in staging.objects if ob.name.startswith(NAME)]
        imported_hulls = shapes(staging)
        largest = 0.
        for src, dst in zip([obj]+hulls,[imported]+imported_hulls):
            assert dst.type=="MESH" and len(src.data.vertices)==len(dst.data.vertices)
            delta = max((dst.matrix_world @ b.co - a.co).length
                        for a,b in zip(src.data.vertices,dst.data.vertices))
            largest = max(largest,delta)
        assert largest * 100 < TOL, ("Scarto sul ritorno",largest)
        check = inspect_table(imported,parts)
        for ob in imported_hulls:
            ob.hide_render=True
            ob.hide_set(True)
        return check, largest*1000, staging.name
    finally:
        window.scene = scene


def check_seats(points,spans,triangles,trees,parts):
    """Ineguaglianze sul contorno completo, poi verifica sui triangoli reali di appoggio."""
    def vertices(part):
        i,j,_=spans[part]
        return points[i:j]
    def radial(p,x=0.,y=0.):
        return hypot(p.x-x,p.y-y)
    groups=defaultdict(list)
    for name,_,_,group in parts:
        groups[group].extend(vertices(name))
    flat=[p for p in vertices("rim") if abs(p.z-47.5)<TOL]
    inner=min(map(radial,flat))
    ring=[p for p in flat if radial(p)<inner+TOL]
    apothem=min(radial((a+b)*.5) for a,b in zip(ring,ring[1:]+ring[:1]))
    assert len(ring)==256 and 25.89<apothem<25.90
    edges={}
    for group,cloud in groups.items():
        if group=="desk":
            continue
        margin=apothem-max(map(radial,cloud))
        assert margin>.55 and min(p.z for p in cloud)>=47.5-TOL, (group,margin)
        edges[group]=round(10*margin,3)
    def seats(name,below,z):
        patch=vertices(name)
        floor=[p for p in patch if abs(p.z-z)<TOL]
        assert min(p.z for p in patch)>=z-TOL and len(floor)>1, name
        up=Vector((0,0,1))
        err=max(abs(trees[below].ray_cast(p+up,-up)[0].z-p.z) for p in floor)
        assert err<TOL,(name,len(floor),err,min(p.z for p in floor),max(p.z for p in vertices(below)))
        return len(floor)
    footprint={k:seats(k,"rim",47.5) for k in ("barrel","ferrule","bowl","stalk","linen0",
                                                  "saucer","back","ticket")}
    for a,b in (("linen1","linen0"),("linen2","linen1"),("dough","linen2"),("china","saucer")):
        footprint[a]=seats(a,b,min(p.z for p in vertices(a)))
    # Anello della tazzina, estremità della presa e bordo della crema.
    cx,cy=11.8,8.35
    saucer=max(radial(p,cx,cy) for p in vertices("saucer"))
    foot=[p for p in vertices("china") if abs(p.z-48.07)<TOL]
    foot_margin=2.89*cos(pi/144)-max(radial(p,cx,cy) for p in foot)
    loop_margin=saucer*cos(pi/144)-max(radial(p,cx,cy) for p in vertices("handle"))
    handle=vertices("handle")
    for section in (handle[:32],handle[-32:]):
        assert all(trees["china"].find_nearest(p)[1].dot(p-trees["china"].find_nearest(p)[0])<0
                   for p in section), "Ansa fuori parete"
    assert foot_margin>.35 and loop_margin>.2,(foot_margin,loop_margin)
    # La crema appoggia sull'intera circonferenza interna. La parete non deve filtrare luce.
    cream=vertices("cream")
    clearance=max(p.z for p in vertices("china"))-max(p.z for p in cream)
    assert clearance>.69
    # Tutto il bordo della crema entra nella ceramica, senza passare fuori dalla parete.
    band=[p for p in cream if radial(p,cx,cy)>3.92]
    assert len(band)==288
    for p in band:
        hit,normal,_,_=trees["china"].find_nearest(p)
        assert normal.dot(p-hit)<0, "Crema fuori dalla sede"
    # Verifica di ciascun profilo dei giunti concentrici su tutto il piano di posa.
    concentric={}
    for a,b,key in (("felt","foot","feltro"),("cover","foot","fondo"),("foot","stem","stelo"),
                    ("stem","boss","collo"),("boss","plate","attacco"),("plate","rim","disco")):
        pa,pb=vertices(a),vertices(b)
        za=max(p.z for p in pa)
        zb=min(p.z for p in pb)
        assert 0<za-zb<.049, key
        outer=max(radial(p) for p in pa if abs(p.z-za)<TOL)
        inner=max(radial(p) for p in pb if abs(p.z-zb)<TOL)
        concentric[key]=round((za-zb)*10,3)
        assert min(outer,inner)>6.1
    # L'impronta di tutta la stampa deve ricadere nella copertina e nei 4 margini di pagina.
    from math import radians,sin
    def in_book(p):
        x,y,a=p.x+8.45,p.y+2,radians(11)
        return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
    for i in range(8):
        for p in vertices(f"sheet{i}"):
            x,y=in_book(p)
            assert -8.63<x<8.63 and -11.8<y<11.8
    for p in vertices("ticket"):
        x,y=in_book(p)
        assert 2.38<x<7.14 and -15.01<y<-7.76
        if y>-11.79:
            assert .1879<p.z-47.5<.2161
    for i in range(51):
        sugar=vertices(f"sugar{i}")
        assert any(trees["dough"].find_nearest(p)[1].dot(p-trees["dough"].find_nearest(p)[0])<0
                   for p in sugar), i

    # Il cofanetto di fondo, i fermagli e gli otto anelli del sottopiano.
    for i in range(11):
        assert all(radial(p)<7.46 and .14<p.z<.21 for p in vertices(f"meter{i}"))
    screws=[]
    for i in range(6):
        head=vertices(f"bottom{i}")
        screws.append(min(min(p.z for p in head),.24-max(p.z for p in head)))
        assert min(p.z for p in head)>.066 and max(p.z for p in head)<.24
    for i in range(8):
        ring=vertices(f"washer{i}")
        assert all(12.58<radial(p)<14.87 for p in ring)
        ax=sum(v.x for v in ring)/len(ring)
        ay=sum(v.y for v in ring)/len(ring)
        assert all(radial(p,ax,ay)<.427 for p in vertices(f"seat{i}"))
    for i in range(32):
        assert all(46.63<p.z<47.13 for p in vertices(f"pin{i}"))
    # Nel riferimento del foglio controllare i quattro bordi e la fascia di goffratura.
    def box_margin(group,cx,cy,angle,dx,dy):
        a=radians(-angle)
        def local(p):
            x,y=p.x-cx,p.y-cy
            return min(dx-abs(x*cos(a)-y*sin(a)),dy-abs(x*sin(a)+y*cos(a)))
        return min(map(local,group))
    cookie_margin=box_margin(groups['cookie'],-1.55,16.91,-6,3.83,3.728)
    assert cookie_margin>.13,cookie_margin
    stamp=box_margin(vertices("foil"),9.23,-11.67,52,6.32,.367/3**.5)
    assert stamp>.02
    return dict(profondita_innesti_mm=concentric,margini_dal_filetto_mm=edges,vertici_sulle_sedi=footprint,
                margine_tazza_mm=round(10*foot_margin,3),margine_ansa_mm=round(10*loop_margin,3),
                crema_sotto_orlo_mm=round(clearance*10,3),margine_frolla_mm=round(10*cookie_margin,3),
                margine_sigla_matita_mm=round(10*stamp,3),margine_minimo_viti_mm=round(10*min(screws),3))

def prepare(final=False,lights=True):
    """Eseguire da Blender MCP. Conservare tutti i dati e tornare alla scena attiva."""
    import importlib.util
    window = bpy.context.window
    previous = window.scene
    original_path = sys.path[:]
    try:
        assert bpy.context.mode=="OBJECT"
        OUT.mkdir(exist_ok=True,parents=True)
        scene=bpy.data.scenes.new("086 · Tavolino" if final else "086 · Prova")
        window.scene=scene
        model=runpy.run_path(str(HERE/"Ingresso"/(NAME+".py")))
        spec=importlib.util.spec_from_file_location('comune086',HERE/"comune.py")
        local=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(local)
        local.material=lambda key:bpy.data.materials.get(key) or bpy.data.materials.new(key)
        model["build"].__globals__["Model"]=local.Model
        parts=[]
        obj=model["build"](NAME if final else NAME+"_086",parts)
        bpy.context.view_layer.update()
        stats={"sorgente":inspect_table(obj,parts)}
        if final:
            stats["fbx"],stats["scarto_mm"],stats["scena_fbx"]=export_and_check(scene,obj,parts)
            assert stats["sorgente"]==stats["fbx"]
            staging=bpy.data.scenes[stats["scena_fbx"]]
            imported, = [ob for ob in staging.objects if ob.name.startswith(NAME)]
            compose(staging,imported,parts)
            (OUT/"misure.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
        for ob in shapes(scene):
            ob.hide_render=True
            ob.hide_set(True)
        if lights:
            compose(scene,obj,parts)
        return scene.name,stats
    finally:
        window.scene=previous
        sys.path[:]=original_path

VIEWS={
    "01-tavolino": ((.748,-1.401,1.183),(0,0,.273),74,1344,1432),
    "02-retro": ((-.895,1.32,.819),(0,0,.267),73,1344,1352),
    "03-piano": ((0,-.153,1.565),(0,.004,.473),58,1424,1456),
    "04-traghetto": ((-.088,-.147,.978),(-.079,-.034,.478),69,1296,1528),
    "05-espresso": ((.29,-.193,.756),(.123,.078,.511),65,1472,1216),
    "06-frollino": ((-.021,-.078,.71),(-.014,.169,.48),91,1344,1216),
    "07-tagliando": ((.12,-.358,.555),(-.058,-.155,.476),78,1488,1120),
    "08-matita": ((.206,-.251,.714),(.091,-.118,.479),52,1440,1120),
    "09-cucchiaino": ((.404,-.108,.785),(.215,.023,.486),68,1296,1480),
    "10-fondo": ((.112,-.183,-.676),(0,0,0),51,1408,1280),
    "11-sottopiano": ((.414,-.514,.159),(.015,-.042,.413),67,1456,1152),
    "12-calice": ((.598,-.913,.357),(0,0,.214),69,1320,1408),
    "13-ghiera": ((.114,-.286,.569),(.054,-.168,.478),91,1376,1184),
    "14-crema": ((.131,.037,.811),(.12,.082,.532),77,1376,1216),
    "15-punta": ((.196,-.133,.543),(.135,-.061,.478),77,1376,1104),
    "16-rilegatura": ((-.386,-.022,.542),(-.183,-.061,.479),75,1424,1104),
}


def paint(key):
    palette={
        "MI_Ottone": ((.74,.412,.138),.30,.921),
        "MI_Smalto": ((.009,.143,.151),.174,.02),
        "MI_Argilla": ((.564,.084,.025),.376,.0),
        "MI_Ceramica": ((.876,.812,.687),.184,.0),
        "MI_Avorio": ((.861,.764,.546),.662,0.),
        "MI_Terra": ((.083,.022,.005),.359,0.),
        "MI_Miele": ((.627,.316,.077),.5,.0),
        "MI_Metallo": ((.058,.061,.071),.34,.73),
        "MI_Tela": ((.018,.036,.035),.72,.02),
        "MI_Noce": ((.184,.07,.032),.325,.0),
        "MI_Legno": ((.398,.172,.07),.344,.0),
        "paper": ((.905,.847,.697),.788,.0),
        "eraser": ((.806,.731,.624),.754,.0),
        "foam": ((.983,.887,.664),.486,0.),
        "latte": ((.454,.174,.034),.348,0.),
        "jam": ((.352,.011,.002),.144,.0),
        "sugar": ((.947,.878,.747),.393,.0),
        "pastry": ((.586,.248,.041),.65,.0),
        "teal": ((.008,.111,.122),.568,.0),
        "top": ((.319,.268,.218),.364,.0),
        "wall": ((.021,.067,.067),.712,0.),
    }
    mat = bpy.data.materials.new("086 · " + key)
    tree = mat.node_tree
    link = tree.links.new
    nodes = tree.nodes
    bs = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    color, roughness, metallic = palette[key]
    mat.diffuse_color = (*color,1)
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = roughness
    if key in ("MI_Smalto","MI_Ceramica","jam","MI_Ottone"):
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

    def multiply(vector,values):
        op=nodes.new("ShaderNodeVectorMath")
        op.operation='MULTIPLY'
        op.inputs[1].default_value=values
        link(vector,op.inputs[0])
        return op.outputs[0]
    def tint(value,colors):
        link(gradient(value,colors),bs.inputs["Base Color"])
    grain=noise(2405,2.38)
    amount,relief=.14,.000045
    if key in ("MI_Legno","MI_Noce"):
        uv=nodes.new("ShaderNodeTexCoord").outputs['UV']
        phase=multiply(uv,(4.72,35.6,4.4) if key=="MI_Legno" else (51.41,6.42,8.11))
        wood=nodes.new("ShaderNodeTexNoise")
        link(phase,wood.inputs["Vector"])
        wood.inputs["Scale"].default_value=1.98
        wood.inputs["Detail"].default_value=6.9
        wood.inputs["Roughness"].default_value=.616
        wood.inputs["Distortion"].default_value=.92
        fig=wood.outputs[0]
        tint(fig,[(f,tuple(v*s for v in color)) for f,s in
                  ((.14,.28),(.36,.525),(.422,.871),(.461,.779),(.494,.98),(.546,1.12),
                   (.581,1.059),(.664,1.43),(.825,1.66))])
        grain=noise(16.42,2.7,phase)
        link(gradient(grain,[(.19,(.252,)*3),(.89,(.383,)*3)]),bs.inputs['Roughness'])
        bs.inputs['Coat Weight'].default_value=.173
        bs.inputs['Coat Roughness'].default_value=.208
        amount=.255
    elif key=="MI_Ottone":
        grain=noise(1.71,2.36,multiply(pos,(68,61,1873)))
        tint(noise(238,4),[(.15,(.489,.229,.072)),(.48,color),(.88,(.96,.622,.254))])
        link(gradient(grain,[(.18,(.198,)*3),(.83,(.339,)*3)]),bs.inputs['Roughness'])
    elif key=="MI_Tela":
        grain=noise(3200,2)
        amount,relief=.36,.000136
    elif key in ("MI_Avorio","teal","MI_Argilla"):
        tint(grain,[(.16,tuple(v*.827 for v in color)),(.53,color),(.9,tuple(v*1.065 for v in color))])
        amount=.293
    elif key=="jam":
        tint(noise(230,4.4),[(.21,(.076,.002,.001)),(.46,color),(.69,(.556,.029,.008))])
        grain=noise(365,4.82)
        amount,relief=.446,.000348
    elif key=="pastry":
        tint(noise(193,4.3),[(.14,(.223,.041,.005)),(.287,(.334,.078,.011)),
                               (.39,(.441,.137,.021)),(.55,color),(.77,(.838,.514,.116))])
        grain=noise(1142,2.31)
        amount,relief=.815,.000872
    elif key in ("latte","foam","MI_Terra"):
        grain=noise(1696,3.8)
        tint(noise(465,3.4),[(.16,tuple(v*.54 for v in color)),(.53,color),(.91,tuple(v*1.39 for v in color))])
        amount,relief=.348,.000081
    elif key=="eraser":
        grain=noise(2590,3.54)
        tint(noise(803,3.26),[(.15,(.309,.284,.264)),(.395,(.714,.656,.577)),
                               (.58,color),(.87,(.922,.875,.812))])
        amount,relief=.544,.000154
    elif key=="paper":
        wav=nodes.new("ShaderNodeTexWave")
        wav.bands_direction='DIAGONAL'
        link(pos,wav.inputs['Vector'])
        wav.inputs["Scale"].default_value=207.
        grain=wav.outputs["Fac"]
        amount,relief=.334,.000133
        bs.inputs["Sheen Weight"].default_value=.219
    elif key=="top":
        tint(noise(119,1.9),[(.23,(.101,.08,.056)),(.308,(.215,.153,.127)),
                                (.36,color),(.664,(.363,.333,.279)),(.728,(.549,.462,.381))])
    else:
        amount=.06
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=amount
    bump.inputs['Distance'].default_value=relief
    link(grain,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def compose(scene,obj,parts):
    # La fotografia usa copie locali anche per la grana dello zucchero e la crema.
    mesh=obj.data
    names=[s.name.split(".")[0] for s in mesh.materials]
    for i,name in enumerate(names):
        mesh.materials[i]=paint(name)
    labels=[]
    for label,stop,seats,group in parts:
        labels.extend([(label,group)]*(stop-len(labels)))
    for f in mesh.polygons:
        material=names[f.material_index]
        key,group=labels[f.vertices[0]]
        alt=None
        if key=="jam":
            alt="jam"
        if key=="dough":
            alt="pastry"
        if key.startswith("sugar"):
            alt="sugar"
        if key=="cream":
            alt={"MI_Avorio":"foam","MI_Miele":"latte"}.get(material)
        if group=="napkin":
            alt="paper"
        if key=="eraser":
            alt="eraser"
        if group in ("book","ticket") and material=="MI_Smalto":
            alt="teal"
        if alt:
            if alt not in names:
                names.append(alt)
                mesh.materials.append(paint(alt))
            f.material_index=names.index(alt)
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
    scene.world = bpy.data.worlds.new("086 · Luce di sala")
    scene.world.color = (.13,.156,.17)
    def place(label, data, at, target=None):
        piece = bpy.data.objects.new("086 · "+label,data)
        scene.collection.objects.link(piece)
        piece.location = at
        if target is not None:
            piece.rotation_euler = (Vector(target)-piece.location).to_track_quat('-Z','Y').to_euler()
        return piece
    # Due superfici di studio, tenute fuori dall'esportazione.
    for key,verts in (
        ("top",[(-5,-5,0),(5,-5,0),(5,5,0),(-5,5,0)]),
        ("wall",[(-3,1.6,-2),(3,1.6,-2),(3,1.6,3),(-3,1.6,3)]),
        ("wall",[(-3,-1.7,-2),(-3,-1.7,3),(3,-1.7,3),(3,-1.7,-2)]),
        ("wall",[(-4,-2,-.04),(4,-2,-.04),(4,2,-.04),(-4,2,-.04)])):
        mesh = bpy.data.meshes.new("086 · "+key)
        mesh.from_pydata(verts,[],[(0,1,2,3)])
        piece = place(key,mesh,(0,0,0))
        mesh.materials.append(paint(key))
        piece["floor"] = key=="top" or verts[0][2]==-.04
    for label,at,power,w,h,color,target in (
        ("Soffusa",(-.615,-.725,.91),18.7,.64,.91,(1,.836,.725),(0,0,.22)),
        ("Lama",(.68,-.32,.62),7.8,.105,1.1,(1,.94,.838),(0,0,.21)),
        ("Finestra",(.46,.59,.94),22.1,.473,.89,(.661,.845,1),(0,0,.21)),
        ("Profilo",(-.7,.345,.359),11.2,.19,.63,(1,.71,.415),(0,0,.19)),
        ("Rimbalzo",(-.31,-.34,-.533),8.6,.47,.44,(1,.92,.79),(0,0,0))):
        light = bpy.data.lights.new("086 · "+label,'AREA')
        light.energy = power
        light.shape = 'RECTANGLE'
        light.color = color
        light.size,light.size_y = w,h
        placed = place(label,light,at,target)
        placed["bottom"] = label=="Rimbalzo"
    for label,(at,target,lens,w,h) in VIEWS.items():
        camera = bpy.data.cameras.new("086 · "+label)
        camera.sensor_fit = 'HORIZONTAL'
        camera.lens = lens
        camera.clip_start = .002
        cam = place(label,camera,at,target)
        cam["shot"] = label


def render(scene,label,quick):
    scene.camera = next(o for o in scene.objects if o.get("shot")==label)
    below = label=="10-fondo"
    scene.view_settings.exposure=.69 if below else -.13
    for ob in scene.objects:
        if ob.get("floor"):
            ob.hide_render = below
        if ob.get("bottom"):
            ob.hide_render = not below
    scene.render.resolution_x,scene.render.resolution_y = VIEWS[label][-2:]
    scene.render.resolution_percentage = 43 if quick else 100
    scene.cycles.samples = 5 if quick else (28 if label == "05-espresso" else 14)
    prefix="fbx-" if "FBX" in scene.name else "prova-" if quick else ""
    scene.render.filepath = str(OUT / (prefix + label+".png"))
    assert "FINISHED" in bpy.ops.render.render(write_still=True,scene=scene.name)


def shoot(scene_name, numbers, quick=False, save=False):
    window = bpy.context.window
    previous = window.scene
    try:
        scene = bpy.data.scenes[scene_name]
        assert scene.name.startswith("086 · ") and len([o for o in scene.objects if o.get("shot")])==len(VIEWS)
        window.scene = scene
        for number in numbers:
            render(scene,list(VIEWS)[number-1],quick)
        if save:
            scene.camera = next(o for o in scene.objects if o.get("shot")=="01-tavolino")
            for ob in scene.objects:
                if ob.get("floor"):
                    ob.hide_render = False
                if ob.get("bottom"):
                    ob.hide_render = True
            scene.render.resolution_x,scene.render.resolution_y = VIEWS["01-tavolino"][-2:]
            scene.render.filepath = str(OUT/"01-tavolino.png")
            scene.view_settings.exposure=-.13
            bpy.data.libraries.write(str(OUT/"Tavolino.blend"),{scene},fake_user=True,compress=True)
    finally:
        window.scene = previous




def perimeter_report(source, reimported):
    """Ripetibile senza toccare le due mesh, anche dopo aver assegnato i materiali Cycles."""
    from math import tau, cos, sin
    from mathutils.geometry import convex_hull_2d
    original_path=sys.path[:]
    try:
        # Ricostruire solo gli intervalli dei vertici, nessun oggetto viene creato o modificato.
        model=runpy.run_path(str(HERE/"Ingresso"/(NAME+".py")))
        sample=model["Table"]()
        for step in ("stand","paper","espresso","spoon","pencil","biscuit"):
            model[step](sample)
    finally:
        sys.path[:]=original_path

    def measure(scene):
        obj, = [o for o in scene.objects if o.name.startswith(NAME)]
        points=[(obj.matrix_world @ v.co)*100 for v in obj.data.vertices]
        parts,groups={},defaultdict(list)
        start=0
        for label,stop,_,group in sample.parts:
            parts[label]=points[start:stop]
            start=stop
            if group!="desk":
                groups[group].extend(parts[label])
        assert start==len(points)
        outlines={}
        for group,cloud in groups.items():
            shape=list({(p.x,p.y) for p in cloud})
            outlines[group]=[shape[i] for i in convex_hull_2d([Vector(p) for p in shape])]
        # Una separazione su un solo asse è già un limite inferiore per la distanza fra i due solidi.
        # Campionare 360 direzioni e conservare la migliore per ciascuna coppia indipendente.
        edges={}
        for i in range(360):
            u,v=cos(tau*i/360),sin(tau*i/360)
            intervals={}
            for group,loop in outlines.items():
                values=[x*u+y*v for x,y in loop]
                intervals[group]=min(values),max(values)
            for a,(lo,hi) in intervals.items():
                for b,(left,right) in intervals.items():
                    if b<=a or (a,b) in (("book","ticket"),("cookie","napkin")):
                        continue
                    key=a+" / "+b
                    edges[key]=max(edges.get(key,-100),left-hi,lo-right)
        assert len(edges)==19 and min(edges.values())>.1, edges
        # I sei giunti concentrici hanno un'impronta continua nella battuta più grande.
        concentric={}
        for a,b,n in (("felt","foot",160),("cover","foot",160),("foot","stem",160),
                      ("stem","boss",180),("boss","plate",128),("plate","rim",256)):
            z1=max(p.z for p in parts[a])
            z2=min(p.z for p in parts[b])
            r1=max(hypot(p.x,p.y) for p in parts[a] if abs(p.z-z1)<TOL)
            r2=max(hypot(p.x,p.y) for p in parts[b] if abs(p.z-z2)<TOL)
            over=max(r1,r2)*cos(pi/n)-min(r1,r2)
            concentric[a+" / "+b]=round(10*over,3)
            assert over>0
        # Tutte le radici dell'ansa restano esterne al bacino della tazza.
        china=parts["china"]
        inner=[(china[192*k].z,china[192*k].y-8.35) for k in range(46,37,-1)]
        def china_clearance(p):
            x,y,z=p
            bore=next(r+(s-r)*(z-a)/(b-a) for (a,r),(b,s) in zip(inner,inner[1:]) if a<=z<=b)
            return hypot(x-11.8,y-8.35)-bore
        thickness=min(map(china_clearance,parts["handle"]))
        assert thickness>.09, thickness
        # Ogni elemento della cornice rimane contenuto nel velo superiore.
        def emboss(p):
            x,y=p.x+1.55,p.y-16.91
            a=tau*6/360
            u,v=x*cos(a)-y*sin(a)+.024,x*sin(a)+y*cos(a)-.024
            b=-.3*tau/360
            return min(4.349-abs(u*cos(b)-v*sin(b)),4.154-abs(u*sin(b)+v*cos(b)))
        napkin=min(emboss(p) for k in parts if k.startswith("dot") for p in parts[k])
        assert napkin>.12
        return dict(distanze_minime_mm={k:round(10*v,3) for k,v in edges.items()},
                    battute_mm=concentric,spessore_interno_ansa_mm=round(10*thickness,3),
                    margine_bordo_carta_mm=round(napkin*10,3))
    result={"sorgente":measure(bpy.data.scenes[source]),"fbx":measure(bpy.data.scenes[reimported])}
    assert result["sorgente"]==result["fbx"]
    (OUT/"perimetri.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result["sorgente"]
