"""083 · Inventario e totali, un solo modello, foto e brief prima della costruzione.
Blender MCP, dettagli da primo piano. Prove UE e in gioco solo alla fine su richiesta.
"""
from collections import defaultdict, Counter
import json
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parents[2]/'Saved/083'
NAME = 'SM_BancoIngresso'


def contacts(mesh, tags):
    # Isole di triangoli in cm. Per le superfici tangenti la tolleranza è 0,002 mm.
    parent = list(range(len(mesh.vertices)))
    def find(i):
        while parent[i]!=i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for edge in mesh.edges:
        a,b = edge.vertices
        parent[find(a)] = find(b)
    pieces = defaultdict(list)
    for tri in mesh.loop_triangles:
        a,b,c = tri.vertices
        pieces[find(a)].append((a,b,c))
    roots, links, bounds, trees = set(), [], [], []
    intersections, flipped, folds = [], [], []
    report = []
    eps = .0002
    for i,faces in enumerate(pieces.values()):
        idx = dict.fromkeys(v for f in faces for v in f)
        lut = {v:j for j,v in enumerate(idx)}
        points = [mesh.vertices[v].co*100 for v in idx]
        triangles = [tuple(lut[v] for v in f) for f in faces]
        lo,hi = tuple(map(min,zip(*points))),tuple(map(max,zip(*points)))
        origin = points[0]
        if sum((points[a]-origin).dot((points[b]-origin).cross(points[c]-origin))
               for a,b,c in triangles)<=0:
            flipped.append(i)
        tight = BVHTree.FromPolygons(points,triangles,all_triangles=True)
        for a,b in tight.overlap(tight):
            if a<b and set(triangles[a]).isdisjoint(triangles[b]):
                folds.append(i)
                break
        tree = BVHTree.FromPolygons(points,triangles,all_triangles=True,epsilon=eps)
        tag = tags[faces[0][0]]
        report.append(dict(gruppo=tag, estremi=[[round(v,5) for v in p] for p in (lo,hi)]))
        if lo[2]<eps:
            roots.add(i)
        links.append(set())
        for j,(low,high) in enumerate(bounds):
            if any(lo[k]>high[k]+eps or hi[k]<low[k]-eps for k in (2,0,1)):
                continue
            if tree.overlap(trees[j]) or any(trees[j].find_nearest(p,eps)[0] is not None for p in points):
                links[i].add(j)
                links[j].add(i)
                other = report[j]['gruppo']
                if tag!=other and 'mobile' not in (tag,other):
                    intersections.append((i,j))
        trees.append(tree)
        bounds.append((lo,hi))
    reached = set(roots)
    pending = list(roots)
    while pending:
        k = pending.pop()
        pending.extend(links[k]-reached)
        reached |= links[k]
    floating = sorted(set(range(len(trees)))-reached)
    for item,neighbors in zip(report,links):
        item['contatti'] = sorted(neighbors)
    stats = dict(volumi=len(trees),collegati=len(reached),pattini=len(roots),isolati=floating,
                 invertiti=flipped,ripiegati=folds,interferenze=intersections,
                 gruppi=Counter(item['gruppo'] for item in report))
    return stats, report


def audit(ob, tags, label):
    mesh=ob.data
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bad = sum(not e.is_contiguous for e in bm.edges)
    bm.free()
    stats,report=contacts(mesh,tags)
    stats.update(bordi_errati=bad,triangoli=len(mesh.loop_triangles),
                 degeneri=sum(t.area<1e-12 for t in mesh.loop_triangles))
    (OUT/(label+'.json')).write_text(json.dumps(dict(riepilogo=stats,parti=report),indent=1),encoding='utf-8')
    return stats


def labels(ob):
    return [ob.vertex_groups[v.groups[0].group].name for v in ob.data.vertices]


def export(s,obj):
    # Istanza privata dell'esportatore di Blender. I nomi locali del set fotografico
    # vengono tradotti nei nomi di contratto solo sull'FBX, senza rinominare materiali.
    import importlib.util
    from io_scene_fbx import export_fbx_bin as source
    spec = importlib.util.spec_from_file_location('io_scene_fbx.counter083',source.__file__)
    writer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(writer)
    def name_class(raw,kind):
        if kind==b'Material':
            raw=raw.decode().split(' · ')[-1].split('.')[0].encode()
        elif kind in (b'Model',b'Geometry'):
            raw=raw.split(b'.')[0]
        return source.fbx_name_class(raw,kind)
    writer.fbx_name_class=name_class
    class Report:
        def report(self,kind,info):
            if 'ERROR' in kind:
                raise RuntimeError(info)
    colliders=sorted((ob for ob in s.objects if ob.name.startswith('UCX_'+NAME)),key=lambda ob:ob.name)
    assert len(colliders)==2
    bpy.context.view_layer.update()
    status=writer.save_single(Report(),s,bpy.context.evaluated_depsgraph_get(),
           filepath=str(OUT/(NAME+'.fbx')),context_objects=[obj,*colliders],
           object_types={'MESH'},bake_anim=False,axis_forward='Y',axis_up='Z',
           apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_tspace=False,
           use_mesh_modifiers=True,use_triangles=True,mesh_smooth_type='FACE',add_leaf_bones=False)
    assert 'FINISHED' in status
    return colliders


def compare(original, imported):
    assert len(original.data.vertices)==len(imported.data.vertices)
    assert len(original.data.loop_triangles)==len(imported.data.loop_triangles)
    return max((original.matrix_world @ a.co - imported.matrix_world @ b.co).length*1000
               for a,b in zip(original.data.vertices,imported.data.vertices))


def roundtrip(s,obj):
    colliders=export(s,obj)
    check=bpy.data.scenes.new("083 · Ritorno FBX")
    try:
        bpy.context.window.scene=check
        assert 'FINISHED' in bpy.ops.wm.fbx_import(filepath=str(OUT/(NAME+'.fbx')))
        bpy.context.view_layer.update()
        assert len(check.objects)==3
        model, = [ob for ob in check.objects if ob.name.startswith(NAME)]
        actual=sorted([ob for ob in check.objects if ob.name.startswith('UCX_')],key=lambda ob:ob.name)
        assert [x.name.split('.')[0] for x in actual]==['UCX_'+NAME+'_00','UCX_'+NAME+'_01']
        assert len(model.data.uv_layers)==1
        slots=[m.name.split('.')[0] for m in model.data.materials]
        assert slots==[m.name.split(' · ')[-1].split('.')[0] for m in obj.data.materials], slots
        err=[compare(a,b) for a,b in zip([obj]+colliders,[model]+actual)]
        assert max(err)<.001,err
        stats=audit(model,labels(obj),'ritorno')
        return dict(scarti_mm=err,slot=slots,esito=stats,scena=check.name)
    finally:
        bpy.context.window.scene=s


def installation(obj, colliders, label):
    """Quote lette sui vertici, in cm, contro il montaggio fisso del foyer."""
    report=json.loads((OUT/(label+'.json')).read_text(encoding="utf-8"))
    stats,parts=report["riepilogo"],report["parti"]
    assert stats['pattini']==6 and stats['volumi']==stats['collegati']
    for key in ('isolati','invertiti','ripiegati','interferenze','bordi_errati','degeneri'):
        assert not stats[key],(key,stats[key])
    slab,=[p for p in parts if p["gruppo"]=="mobile" and abs(p["estremi"][1][2]-104)<.0002]
    props=[parts[i] for i in slab["contatti"] if parts[i]["gruppo"]!="mobile"]
    feet=Counter(p["gruppo"] for p in props)
    assert feet==dict(registro=2,penna=2,campanello=1,cassetta=1,biglietti=1)
    assert all(abs(p["estremi"][0][2]-104)<.0002 for p in props)
    assert all(p["estremi"][0][2]>=103.9998 for p in parts if p["gruppo"] in feet)
    flutes=[(i,p) for i,p in enumerate(parts) if p["gruppo"]=='mobile'
            and abs(p["estremi"][0][2]-13.73)<.0002 and abs(p["estremi"][1][2]-93.67)<.0002
            and p["estremi"][1][0]-p["estremi"][0][0]<6]
    assert len(flutes)==76
    for i,strip in flutes:
        near=[parts[k] for k in strip["contatti"] if parts[k]["gruppo"]=="mobile"]
        assert len(near)==3 and min(p["estremi"][0][2] for p in near)<13.73
        assert max(p["estremi"][1][2] for p in near)>93.67
    # Il nastro deve toccare due matasse, due rulli e il feltrino. Lasciare libere le spalle.
    tape,=[p for p in parts if p["gruppo"]=="cassetta"
           and abs(p["estremi"][0][2]-104.37)<.0002 and abs(p["estremi"][1][2]-104.752)<.0002]
    neighbors=[parts[k] for k in tape['contatti']]
    assert sorted(round(p["estremi"][0][2],3) for p in neighbors)==[104.115]*2+[104.192]*2+[104.326]
    def points(ob):
        return [(ob.matrix_world @ v.co)*100 for v in ob.data.vertices]
    def extent(ob):
        coords=points(ob)
        return [[round(x,4) for x in map(fn,zip(*coords))] for fn in (min,max)]
    def convex(ob):
        vs=ob.data.vertices
        for p in ob.data.polygons:
            a=vs[p.vertices[0]].co
            if max(p.normal.dot(v.co-a) for v in vs)>.00001:
                return False
        return True
    assert len(colliders)==2 and all(convex(o) for o in colliders)
    hulls=[extent(o) for o in colliders]
    (low,high)=extent(obj)
    assert low==[-97,-36.5,0] and high[:2]==[97,36.5]
    # Y mondo = 197 + Y locale dopo la conversione FBX e la rotazione del banco.
    # Battiscopa fino a 14 cm. Parete a 310 cm. Raggio capsula 34 cm.
    base=306-197-hulls[0][1][1]
    wall=310-197-hulls[1][1][1]
    assert min(base,wall)>68 and 197+low[1]>149.08 and high[2]<136
    return dict(appoggi=feet,doghe=len(flutes),estremi_cm=[low,high],convessi_cm=hulls,
                luce_corpo_cm=round(base,3),luce_bordo_cm=round(wall,3),
                distanza_intarsio_cm=round(197+low[1]-149.08,3))


def validate(s,obj):
    audit(obj,labels(obj),'fonte')
    summary=roundtrip(s,obj)
    check=bpy.data.scenes[summary["scena"]]
    def read(scene,label):
        bank,=[o for o in scene.objects if o.name.startswith(NAME)]
        hulls=sorted([o for o in scene.objects if o.name.startswith("UCX_"+NAME)],key=lambda o:o.name)
        return installation(bank,hulls,label)
    summary["montaggio"]=read(s,"fonte")
    assert summary["montaggio"]==read(check,"ritorno")
    (OUT/'esportazione.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return summary
