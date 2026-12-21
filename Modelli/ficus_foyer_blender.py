"""088 · Inventario e totali prima della voce singola, fotografie e brief prima della
modellazione. Blender sempre via MCP, qualità da primo piano per tutte le parti.
Unreal e partita soltanto alla fine del foyer su richiesta esplicita.
"""
from collections import defaultdict
from pathlib import Path
from math import hypot, pi, tau, cos, sin, radians
import json
import runpy
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "Saved" / "088"
NAME = "SM_Ficus"
TOL = 0.00012  # cm

def natural(a,b):
    # Le spalle delle radici convergono all'interno del colletto.
    if a.startswith("root") and b.startswith("root"):
        return True
    if a.startswith("leaf"):
        return b == "bud"+a[4:] or b in ("tip"+a[4], "lip"+a[4])
    if a.startswith("lip"):
        return b=="stem"+a[-1]
    return False


def inspect_plant(obj, parts):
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
            floor = [p for p in local if p.z <= TOL]
            assert all(hypot(p.x,p.y) < 17.51 for p in floor)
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
    extra = {a: [b for b in found if not (natural(a,b) or natural(b,a))]
             for a,found in unexpected.items()}
    extra = {k: v for k, v in extra.items() if v}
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
                sedi=measure(data,points,spans,triangles,trees,contacts),
                appoggi=rest, contatti=sum(map(len, contacts.values())) // 2)


def shapes(scene):
    copies = sorted([ob for ob in scene.objects if ob.name.startswith("UCX_"+NAME)], key=lambda ob:ob.name)
    assert len(copies)==1
    hull=copies[0]
    assert len(hull.data.vertices)==18*6 and hull.location.length<TOL
    for i,(z,r) in enumerate(((0,19.5),(19,24),(25,24.8),(34,24.8),(41,23),(49,19.6))):
        for j in range(18):
            p=(hull.matrix_world @ hull.data.vertices[i*18+j].co)*100
            assert (p-Vector((r*cos(tau*j/18),r*sin(tau*j/18),z))).length<TOL
    return copies


def triangulated(source):
    """Fissare la diagonale di Blender anche sulle facce curve dei piccoli nodi."""
    import numpy as np
    source.calc_loop_triangles()
    mesh=bpy.data.meshes.new("088 · Diagonali di esportazione")
    mesh.from_pydata([v.co for v in source.vertices],[],[tuple(t.vertices) for t in source.loop_triangles])
    for m in source.materials:
        mesh.materials.append(m)
    uv=mesh.uv_layers.new(name=source.uv_layers.active.name)
    i=np.empty(len(mesh.loops),dtype=np.int32)
    coords=np.empty(2*len(source.loops),dtype=np.float32)
    source.loop_triangles.foreach_get('loops',i)
    source.uv_layers.active.data.foreach_get("uv",coords)
    uv.data.foreach_set("uv",coords.reshape(-1,2)[i].reshape(-1))
    for prop,dtype in (("material_index",np.int32),("use_smooth",np.bool_)):
        values=np.empty(len(mesh.polygons),dtype=dtype)
        source.loop_triangles.foreach_get(prop,values)
        mesh.polygons.foreach_set(prop,values)
    mesh.update()
    return mesh


def export_and_check(scene, obj, parts):
    """Esportare a triangoli con il suo UCX. Reimportare in una scena separata."""
    assert bpy.context.scene == scene and obj.name == NAME
    hulls = shapes(scene)
    for ob in scene.objects:
        ob.select_set(ob == obj or ob in hulls)
    bpy.context.view_layer.objects.active = obj
    path = str(OUT / (NAME + ".fbx"))
    source=obj.data
    try:
        obj.data=triangulated(source)
        bpy.context.view_layer.update()
        ok = bpy.ops.export_scene.fbx(filepath=path, object_types={"MESH"}, use_selection=True,
                                  bake_anim=False, axis_forward="Y", axis_up="Z", apply_unit_scale=True,
                                  apply_scale_options="FBX_SCALE_UNITS", use_mesh_modifiers=True,
                                  use_triangles=True, mesh_smooth_type="FACE", add_leaf_bones=False)
    finally:
        obj.data=source
        bpy.context.view_layer.update()
    assert "FINISHED" in ok
    window = bpy.context.window
    staging = bpy.data.scenes.new("088 · Rilettura FBX")
    try:
        window.scene = staging
        assert "FINISHED" in bpy.ops.wm.fbx_import(filepath=path)
        bpy.context.view_layer.update()
        assert len(staging.objects)==2
        imported, = [ob for ob in staging.objects if ob.name.startswith(NAME)]
        imported_hulls = shapes(staging)
        largest = 0.
        for src, dst in zip([obj]+hulls,[imported]+imported_hulls):
            assert dst.type=="MESH" and len(src.data.vertices)==len(dst.data.vertices)
            delta = max((dst.matrix_world @ b.co - a.co).length
                        for a,b in zip(src.data.vertices,dst.data.vertices))
            largest = max(largest,delta)
        assert largest * 100 < TOL, ("Scarto sul ritorno",largest)
        # Tutte le UV devono ripresentarsi sullo stesso vertice anche
        # quando il triangolatore ripete un angolo su più triangoli.
        def uv_corners(ob):
            import numpy as np
            data=ob.data
            uv=np.empty(2*len(data.loops),dtype=np.float32)
            vi=np.empty(len(data.loops),dtype=np.int32)
            data.uv_layers.active.data.foreach_get("uv",uv)
            data.loops.foreach_get("vertex_index",vi)
            coords=np.column_stack((vi,uv.view(np.int32).reshape(-1,2)))
            return np.unique(coords,axis=0)
        import numpy as np
        a,b=uv_corners(obj),uv_corners(imported)
        assert np.array_equal(a,b),"UV differenti sul ritorno"
        check = inspect_plant(imported,parts)
        (OUT/"ritorno.json").write_text(json.dumps(check,indent=2),encoding="utf-8")
        staging["parts"]=json.dumps(parts)
        for ob in imported_hulls:
            ob.hide_render=True
            ob.hide_set(True)
        return check, largest*1000, staging.name
    finally:
        window.scene = scene


def measure(data,points,spans,triangles,trees,contacts):
    def group(key):
        a,b,_=spans[key]
        return points[a:b]

    def distance(other,p):
        near,normal,idx,d=trees[other].find_nearest(p)
        return d if (near-p).dot(normal)>=0 else -d

    def minimum(values):
        return round(min(values)*10,4)

    # La giunzione condivisa deve essere presente anche sul ritorno
    # triangolato. Distinguere il collo vero dalle superfici della foglia.
    joins=[]
    thickness=[]
    entries=[]
    leaf_range=[]
    for key,(a,b,_) in spans.items():
        if not key.startswith("leaf"):
            continue
        stem="stem"+key[4]
        edge=a+42+11*14
        assert b-edge==30*42
        blade,petiole=[],[]
        for f in triangles[key]:
            (petiole if min(f)<edge and max(f)<edge and max(f)>=a+42 else blade).append(f)
        seam=set().union(*blade)&set().union(*petiole)
        assert seam==set(range(a,a+42)), key
        joins.append(len(seam))
        for i in range(edge,b,42):
            thickness += [(points[i+j]-points[i+j+21]).length for j in range(21)]
        for other in contacts[key]:
            # Il lato che entra nel legno deve appartenere al picciolo.
            overlaps=trees[key].overlap(trees[other])
            assert all(max(triangles[key][i])<edge for i,j in overlaps), (key,other)
        # Profondità minima su tutto il tappo di base del picciolo.
        embed=min(distance(stem,p) for p in points[edge-14:edge])
        assert embed>0,(key,embed)
        entries.append(embed)
        leaf_range.append(max(hypot(p.x,p.y) for p in points[a:b]))
    assert len(joins)==48 and min(thickness)>.03
    # Misure positive alla radice e sulle sporgenze delle gemme.
    shoots={}
    for name in ("bud","scar","tip","lip","root","fork","chip"):
        inside=[]
        exposed=[]
        for key,(a,b,parents) in spans.items():
            if not key.startswith(name):
                continue
            parent="soil" if name in ("root","fork","chip") else next(iter(parents))
            test=[distance(parent,p) for p in points[a:b]]
            inside.append(max(test))
            exposed.append(-min(test))
        assert min(inside)>0 and min(exposed)>0,(name,min(inside),min(exposed))
        shoots[name]=dict(numero=len(inside),presa_min_mm=minimum(inside),
                          emersione_min_mm=minimum(exposed))
    # Verificare che gli incroci tra le radici al piede del tronco
    # rimangano interni alla corteccia o già sepolti nel terriccio.
    from mathutils.geometry import intersect_ray_tri
    meetings=[]
    for i in range(6):
        a=f"root{i}"
        for j in range(i):
            b=f"root{j}"
            for ia,ib in trees[a].overlap(trees[b]):
                ta=[points[k] for k in triangles[a][ia]]
                tb=[points[k] for k in triangles[b][ib]]
                for t,r in ((ta,tb),(tb,ta)):
                    for u,v in zip(t,t[1:]+t[:1]):
                        p=intersect_ray_tri(*r,v-u,u)
                        if p is not None and (p-u).length<=(v-u).length+TOL:
                            meetings.append(max(distance("stem0",p),distance("soil",p)))
    assert not meetings or min(meetings)>0,min(meetings)
    # Nessun tappo di coda compare attraverso la corteccia, compreso
    # l'ultimo vertice della sezione più lontano dall'asse del ramo.
    hidden={}
    for key in spans:
        count={"root":16,"fork":9,"scar":14,"bud":10,"tip":26,
               "lip":20,"stem":20}.get(key.rstrip(".0123456789"))
        if not count:
            continue
        parent=next(iter(spans[key][2])) if not key.startswith(("root","fork")) else "stem0"
        if key.startswith("fork"):
            parent="root"+key[-1]
        if key.startswith("lip"):
            parent="stem"+key[-1]
        if key=="stem0":
            count=28
        v=group(key)
        depths=[distance(parent,p) for p in v[:count]]
        if key.startswith(("root","fork")):
            depths += [distance("soil",p) for p in v[-count:]]
        hidden[key]=minimum(depths)
        assert hidden[key]>.01,(key,hidden[key])
    # Spessori e aggetti delle cerchiature lungo l'intero perimetro.
    collars={}
    for key,seat in (("lower","jar"),("upper","jar"),("inlay","plinth"),("rim","jar")):
        v=group(key)
        core=[distance(seat,p) for p in v[:160]+v[-160:]]
        edge=[-distance(seat,p) for p in v[4*160:6*160]]
        assert min(core)>.055 and min(edge)>.14,(key,min(core),min(edge))
        collars[key]=dict(presa_mm=minimum(core),sporgenza_mm=round(max(edge)*10,3))
    # Mancanza di tangenze e intersezioni fra le tessere dimostrata sopra.
    # Margine verticale nelle due fughe anulari, passo laterale all'apotema.
    from math import atan2
    seat,top,side,gap,tiles=[],[],[],[],[]
    for key in spans:
        if not key.startswith("tile"):
            continue
        tiles.append(key)
        v=group(key)
        seat += [distance("jar",p) for p in v[:30]]
        top += [-distance("jar",p) for p in v[-30:]]
        angle=tau*int(key[4:6])/24
        for p in v:
            a=atan2(p.y,p.x)-angle
            side.append(24.55*sin(pi/24-abs(atan2(sin(a),cos(a)))))
            gap.append(min(33.1975-p.z,p.z-25.7025,abs(p.z-29.45)))
    assert len(tiles)==48 and min(seat)>.085 and min(top)>.28 and min(side)>.18 and min(gap)>.23
    # Tutto il feltro appoggia sulla corona inferiore di noce. La base
    # della giara rientra rispetto alla sommità della modanatura.
    def band(key,height):
        radii=[hypot(p.x,p.y) for p in group(key) if abs(p.z-height)<TOL]
        return min(radii),max(radii)

    imin,imax=band("felt",.21)
    fmin,fmax=band("plinth",.21)
    shoulder=band("plinth",5.08)[1]
    foot=band("jar",5.08)[1]
    margin=(imin*cos(pi/160)-fmin,fmax*cos(pi/160)-imax,shoulder*cos(pi/160)-foot)
    assert min(margin)>.7
    lip=max(hypot(p.x,p.y) for k in spans if k.startswith("chip") for p in group(k))
    assert 17.2*cos(pi/160)-lip>.18
    k=radians(-148)
    x,y,z=zip(*[(-962+p.x*cos(k)-p.y*sin(k),-244+p.y*cos(k)+p.x*sin(k),p.z)
                 for p in points])
    # Proiezioni di separazione conservative. Per il portone racchiudere
    # entrambi i battenti in dischi da 110 cm attorno ai cardini.
    foyer=dict(muro=min(y)+305.475,quinte=min(x)+1027.,partitura=-914-max(x),
               soglia_anta=min(x)+1141.55-110.,asse_passaggio=-max(y),
               seminato_piede=244.-149.08-max(hypot(p.x,p.y) for p in group('felt')))
    assert min(foyer.values())>0,foyer
    return dict(tappi=len(hidden),copertura_minima_mm=min(hidden.values()),foglie=len(joins),cuciture=sum(joins),presa_piccioli_mm=minimum(entries),
                spessore_minimo_lamine_mm=minimum(thickness),innesti=shoots,
                copertura_incroci_radici_mm=minimum(meetings) if meetings else None,
                cerchiature=collars,margine_appoggi_mm=[round(a*10,3) for a in margin],
                smalti=dict(numero=len(tiles),presa_mm=minimum(seat),min_rilievo_mm=minimum(top),
                            margine_laterale_mm=minimum(side),margine_verticale_mm=minimum(gap)),
                margine_terra_bocca_mm=round(10*(17.2*cos(pi/160)-lip),3),
                corridoio_min_cm={k:round(v,3) for k,v in foyer.items()},
                estremi_cm=[[round(min(a),3),round(max(a),3)] for a in (x,y,z)],
                raggio_cm=round(max(leaf_range),3))


def build_scene(final=False):
    """Eseguire da Blender MCP. Conservare tutti i dati e tornare alla scena attiva."""
    import importlib.util
    window = bpy.context.window
    previous = window.scene
    original_path = sys.path[:]
    try:
        assert bpy.context.mode=="OBJECT"
        OUT.mkdir(exist_ok=True,parents=True)
        scene=bpy.data.scenes.new("088 · Ficus del foyer" if final else "088 · Prova")
        window.scene=scene
        model=runpy.run_path(str(HERE/"Ingresso"/(NAME+".py")))
        spec=importlib.util.spec_from_file_location('comune088',HERE/"comune.py")
        local=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(local)
        local.material=lambda key:bpy.data.materials.get(key) or bpy.data.materials.new(key)
        model["build"].__globals__["Model"]=local.Model
        parts=[]
        obj=model["build"](NAME if final else NAME+"_088",parts)
        bpy.context.view_layer.update()
        scene["parts"]=json.dumps(parts)
        return scene.name
    finally:
        window.scene=previous
        sys.path[:]=original_path


def verify_scene(scene_name,lights=True,export=True):
    window=bpy.context.window
    previous=window.scene
    try:
        scene=bpy.data.scenes[scene_name]
        assert scene.name.startswith("088 · ")
        window.scene=scene
        obj, = [ob for ob in scene.objects if ob.name.startswith(NAME)]
        parts=json.loads(scene["parts"])
        final=obj.name==NAME
        source=OUT/"sorgente.json"
        if final and export and source.exists() and scene.get("verified"):
            stats={"sorgente":json.loads(source.read_text(encoding="utf-8"))}
        else:
            stats={"sorgente":inspect_plant(obj,parts)}
        if final and not export:
            scene["verified"]=True
            (OUT/"sorgente.json").write_text(json.dumps(stats["sorgente"],indent=2),encoding="utf-8")
            return scene.name,stats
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

def maps():
    """Atlante 2048 dedicato al foyer, diretto nell'UV attivo della chioma."""
    original = sys.path[:]
    try:
        import numpy as np
        model=runpy.run_path(str(HERE/"Ingresso"/(NAME+".py")))
        import chiome
        species=model["species"]()
        anatomy=species.paint

        def paint(kind,u,v,noise):
            rgb,relief,rough=anatomy(kind,u,v,noise)
            if kind in ("jade","forest","wine","copper","reverse"):
                # Sulle foglie mature il rosso cede al verde. Resta la
                # nervatura chiara col filetto rosa, opaca sul rovescio.
                x=abs(2*u-1)
                vein=np.exp(-(x/(.017+.024*(1-v)))**2)
                young=kind=="copper"
                red,green,blue=rgb
                if kind=="reverse":
                    rgb=(red*.95,green*1.51+.014,blue*1.27+.008)
                elif young:
                    rgb=(red*1.18,green*1.68+.021*v,blue*1.11)
                else:
                    hue={"jade":1.1,"forest":1.48,"wine":1.87}[kind]
                    rgb=(red*.623,green*hue+.003,blue*1.088)
                rgb=[c*(1-.59*vein)+a*.59*vein for c,a in zip(rgb,(.578,.292,.169))]
                rough += .015 if kind=="reverse" else -.011
            if kind in ("stipule","petiole"):
                d=np.clip((.46-v)*2.3,0.,1.) if kind=="stipule" else .45
                rgb=[a*(1-d)+b*d for a,b in zip(rgb,(.086,.148,.037))]
            if kind=="bark":
                rgb=[rgb[0]*.91,rgb[1]*1.18,rgb[2]*1.24]
            return np.clip(rgb,.001,1.),relief,rough

        species.paint=paint
        folder=OUT/"mappe"
        folder.mkdir(exist_ok=True,parents=True)
        chiome.atlas(folder,"Ficus",species)
    finally:
        sys.path[:]=original


def foliage():
    original=sys.path[:]
    try:
        sys.path.insert(0,str(HERE))
        from foto_botanica import finish
        mat=bpy.data.materials.new("088 · Ficus elastica")
        finish(mat,"Ficus",OUT/"mappe")
        for tex in mat.node_tree.nodes:
            if tex.type=="TEX_IMAGE":
                tex.image.pack()
        return mat
    finally:
        sys.path[:]=original


VIEWS={
    "01-ficus": ((1.38,-3.22,1.31),(-.012,0,.915),94,1280,2064),
    "02-retro": ((-1.42,3.55,1.48),(-.02,0,.919),101,1280,2040),
    "03-giara": ((.46,-1.23,.55),(0,0,.265),65,1360,1488),
    "04-stipola": ((-.245,-.277,1.849),(.011,.075,1.707),76,1376,1552),
    "05-costa": ((.201,-.257,1.919),(.153,.012,1.559),73,1472,1216),
    "06-radici": ((.074,-.39,.682),(0,0,.488),54,1472,1232),
    "07-losanghe": ((-.143,-.58,.383),(-.06,-.234,.306),73,1456,1248),
    "08-innesto": ((.159,-.249,.724),(-.007,.014,.643),61,1312,1488),
    "09-terriccio": ((-.077,.179,.596),(-.03,.05,.472),61,1312,1232),
    "10-sotto": ((.133,-.139,-.891),(0,0,0),62,1376,1440),
    "11-piede": ((.294,-.486,.145),(.091,-.141,.053),69,1392,1152),
    "12-colletto": ((-.289,-.071,.614),(0,0,.497),64,1392,1152),
    "13-palchi": ((-.784,-1.47,1.604),(-.012,0,1.281),59,1376,1616),
    "14-gemma": ((.112,-.357,1.116),(-.041,-.183,1.005),81,1376,1424),
    "15-rovescio": ((-.291,.428,1.351),(-.151,.189,1.621),61,1376,1200),
}

def paint(key):
    palette={
        "MI_Ottone": ((.743,.418,.146),.295,.934),
        "MI_Smalto": ((.005,.124,.144),.181,.008),
        "MI_Argilla": ((.496,.158,.083),.518,.0),
        "MI_Ceramica": ((.791,.722,.551),.202,.0),
        "MI_Avorio": ((.709,.656,.573),.718,0.),
        "MI_Terra": ((.044,.019,.012),.782,0.),
        "MI_FibraSecca": ((.286,.096,.043),.639,0.),
        "MI_Torba": ((.071,.03,.015),.734,0.),
        "MI_Tela": ((.022,.03,.034),.82,.0),
        "MI_Noce": ((.196,.079,.031),.327,.0),
        "wall": ((.281,.218,.173),.748,0.),
    }
    mat = bpy.data.materials.new("088 · " + key)
    tree = mat.node_tree
    link = tree.links.new
    nodes = tree.nodes
    bs = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    color, roughness, metallic = palette[key]
    mat.diffuse_color = (*color,1)
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = roughness
    if key in ("MI_Smalto","MI_Ceramica","MI_Ottone"):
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
    if key=="MI_Noce":
        phase=multiply(pos,(6.4,40.31,74.55))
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
    elif key=="MI_Argilla":
        # Terracotta con grani d'argilla refrattaria e solchi
        # di tornitura alla scala reale in millimetri.
        patch=noise(12.1,5.43)
        speck=noise(1123,1.76)
        wave=nodes.new("ShaderNodeTexWave")
        wave.bands_direction='Z'
        link(pos,wave.inputs['Vector'])
        wave.inputs["Scale"].default_value=138.
        wave.inputs["Distortion"].default_value=1.27
        wave.inputs["Detail Scale"].default_value=1.89
        def add(a,b,weight):
            op=nodes.new('ShaderNodeMath')
            op.operation='MULTIPLY_ADD'
            link(b,op.inputs[0])
            op.inputs[1].default_value=weight
            link(a,op.inputs[2])
            return op.outputs[0]
        tint(add(add(patch,speck,.62),wave.outputs[0],.064),[
            (.352,(.146,.047,.021)),(.532,(.324,.087,.033)),(.814,color),
            (.962,(.586,.207,.109)),(1.,(.637,.29,.17))])
        link(gradient(speck,[(.18,(.417,)*3),(.89,(.709,)*3)]),bs.inputs['Roughness'])
        grain=add(add(speck,wave.outputs[0],.318),grain,.462)
        amount,relief=.471,.000207
    elif key in ("MI_Smalto","MI_Ceramica"):
        tint(noise(72,3.4),[(level,tuple(scale*a for a in color)) for level,scale in
                             ((.18,.626),(.411,.889),(.553,1.027),(.82,1.238))])
        grain=noise(166,4.7)
        amount,relief=.218,.000158
        link(gradient(grain,[(.17,(.125,)*3),(.88,(.219,)*3)]),bs.inputs['Roughness'])
    elif key in ("MI_Terra","MI_Torba"):
        # Terriccio fine negli interstizi fra le scaglie. La granulometria
        # cambia fra le zone compresse e le zolle in rilievo.
        speck=noise(697,4.474)
        broad=noise(126,3.8)
        mix=nodes.new("ShaderNodeMath")
        mix.operation="MULTIPLY_ADD"
        mix.inputs[1].default_value=.48
        link(broad,mix.inputs[0])
        link(speck,mix.inputs[2])
        grain=mix.outputs[0]
        tint(grain,[(.18,(.004,.003,.002)),(.476,(.012,.006,.003)),
                    (.666,tuple(x*.49 for x in color)),(.771,color),
                    (.83,tuple(x*1.468 for x in color)),(.931,(.153,.071,.032)),(1.,(.29,.145,.082))])
        amount,relief=.851,.001176
    elif key=="wall":
        tint(noise(5.3,4),[(.19,(.244,.202,.16)),(.729,(.287,.239,.193))])
        grain=noise(362,3.62)
        amount,relief=.228,.000171
    else:
        grain=noise(1821,2.95)
        tint(noise(511,3),[(.19,tuple(x*.31 for x in color)),(.483,color),
                           (.865,tuple(x*1.467 for x in color))])
        amount,relief=.634,.000344
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=amount
    bump.inputs['Distance'].default_value=relief
    link(grain,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def compose(scene,obj,parts):
    mesh=obj.data
    names=[s.name.split(".")[0] for s in mesh.materials]
    leaves=foliage()
    for i,name in enumerate(names):
        mesh.materials[i] = leaves if name in (
            "MI_Foglia","MI_Germoglio","MI_Lamina","MI_Stelo",
            "MI_Sepalo","MI_Corteccia","MI_Costa") else paint(name)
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
    scene.world = bpy.data.worlds.new("088 · Luce di sala")
    scene.world.color = (.13,.156,.17)
    def place(label, data, at, target=None):
        piece = bpy.data.objects.new("088 · "+label,data)
        scene.collection.objects.link(piece)
        piece.location = at
        if target is not None:
            piece.rotation_euler = (Vector(target)-piece.location).to_track_quat('-Z','Y').to_euler()
        return piece
    # Fondale ciclorama continuo. Rimuovere solo il pavimento per le
    # riprese dal basso. Le luci si trovano all'interno del set.
    stations=[(3.977,0.)]
    for j in range(1,33):
        a=pi*.5*j/32
        stations.append((3.977+1.04*sin(a),1.04*(1-cos(a))))
    stations.append((5.017,7.))
    sides=96
    pts=[(x*cos(tau*j/sides),x*sin(tau*j/sides),z) for x,z in stations for j in range(sides)]
    faces=[tuple(range(sides))]
    for k in range(len(stations)-1):
        for j in range(sides):
            a,b=k*sides+j,k*sides+(j+1)%sides
            faces.append((a,a+sides,b+sides,b))
    stage=bpy.data.meshes.new("088 · Ciclorama")
    stage.from_pydata(pts,[],faces)
    for f in stage.polygons:
        f.use_smooth=True
    piece=place("Ciclorama",stage,(0,0,0))
    piece["floor"]=True
    piece.visible_camera=True
    stage.materials.append(paint("wall"))
    stage=bpy.data.meshes.new("088 · Altana")
    stage.from_pydata([(-9,-9,3.8),(9,-9,3.8),(9,9,3.8),(-9,9,3.8)],[],[(3,2,1,0)])
    piece=place("Altana",stage,(0,0,0))
    piece["bottom"]=True
    stage.materials.append(paint("wall"))
    for label,at,power,w,h,color,target in (
        ("Soffusa",(-1.377,-1.621,2.411),116.,1.247,1.96,(1,.858,.731),(0,0,.91)),
        ("Lama",(1.41,-.731,1.711),46.3,.411,1.736,(1,.916,.793),(0,0,.92)),
        ("Finestra",(.753,1.513,2.361),128.7,1.328,1.631,(.762,.897,1),(0,0,1.11)),
        ("Profilo",(-1.311,.548,.93),44.611,.391,1.64,(1,.741,.491),(0,0,.84)),
        ("Interno",(-.044,-1.353,.669),12.8,.91,.551,(1,.889,.791),(0,0,.614)),
        ("Rimbalzo",(-.542,-.56,-.815),25.1,.715,.541,(1,.92,.79),(0,0,0))):
        light = bpy.data.lights.new("088 · "+label,'AREA')
        light.energy = power
        light.shape = 'RECTANGLE'
        light.color = color
        light.size,light.size_y = w,h
        placed = place(label,light,at,target)
        placed["bottom"] = label=="Rimbalzo"
    for label,(at,target,lens,w,h) in VIEWS.items():
        camera = bpy.data.cameras.new("088 · "+label)
        camera.sensor_fit = 'HORIZONTAL'
        camera.lens = lens
        camera.clip_start = .002
        cam = place(label,camera,at,target)
        cam["shot"] = label


def render(scene,label,quick):
    scene.camera = next(o for o in scene.objects if o.get("shot")==label)
    at,target,lens,w,h=VIEWS[label]
    scene.camera.data.lens=lens
    scene.camera.location=at
    scene.camera.rotation_euler=(Vector(target)-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    below = label=="10-sotto"
    scene.view_settings.exposure=.69 if below else -.13
    for ob in scene.objects:
        if ob.get("floor"):
            ob.hide_render = below
        if ob.get("bottom"):
            ob.hide_render = not (below or (label=='15-rovescio' and ob.type=='MESH'))
    scene.render.resolution_x,scene.render.resolution_y = VIEWS[label][-2:]
    full = label in ("01-ficus","02-retro")
    feedback = "FBX" in scene.name
    scene.render.resolution_percentage = 34 if quick else 55 if feedback else 100 if full else 89
    scene.cycles.samples = 4 if quick else 8 if feedback else 18 if full else 14
    prefix="fbx-" if "FBX" in scene.name else "prova-" if quick else ""
    scene.render.filepath = str(OUT / (prefix + label+".png"))
    assert "FINISHED" in bpy.ops.render.render(write_still=True,scene=scene.name)


def shoot(scene_name, numbers, quick=False, save=False):
    window = bpy.context.window
    previous = window.scene
    try:
        scene = bpy.data.scenes[scene_name]
        assert scene.name.startswith("088 · ") and len([o for o in scene.objects if o.get("shot")])==len(VIEWS)
        window.scene = scene
        for number in numbers:
            render(scene,list(VIEWS)[number-1],quick)
        if save:
            scene.camera = next(o for o in scene.objects if o.get("shot")=="01-ficus")
            for ob in scene.objects:
                if ob.get("floor"):
                    ob.hide_render = False
                if ob.get("bottom"):
                    ob.hide_render = True
            scene.render.resolution_x,scene.render.resolution_y = VIEWS["01-ficus"][-2:]
            scene.render.resolution_percentage=100
            scene.cycles.samples=18
            scene.render.filepath = str(OUT/"01-ficus.png")
            scene.view_settings.exposure=-.13
            bpy.data.libraries.write(str(OUT/"Ficus.blend"),{scene},fake_user=True,compress=True)
    finally:
        window.scene = previous
