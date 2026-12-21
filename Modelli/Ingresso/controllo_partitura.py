"""091 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.
"""
from pathlib import Path
from collections import defaultdict
import importlib.util
import runpy
import json

import bpy
import bmesh
import numpy as np


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Saved/091'
NAME = 'SM_Partitura'
CHECKS = runpy.run_path(str(HERE/'controllo_banco.py'))


def footprints(mesh,tags,parts):
    """Intersezione delle impronte su XZ, anche se il supporto cade tutto entro una faccia."""
    clip=runpy.run_path(str(HERE.parent/'tramonto_blender.py'))['clipped_area']
    surfaces=defaultdict(list)
    keys={p['gruppo']:i for i,p in enumerate(parts)}
    for t in mesh.loop_triangles:
        if abs(t.normal.y)<.999999:
            continue
        tag=tags[t.vertices[0]]
        points=[mesh.vertices[v].co*100 for v in t.vertices]
        shape=[(p.x,p.z) for p in points]
        if t.normal.y<0:
            shape.reverse()
        surfaces[tag,t.normal.y>0,round(points[0].y,4)].append(shape)
    result={}
    for tag in keys:
        if tag.startswith('barline.') and '.stud.' in tag:
            target=tag.split('.stud.')[0]
        elif tag.endswith('.lip') and tag.startswith('pipe.'):
            target=tag[:-4]
        elif '.pin.' in tag:
            target=tag.split('.pin.')[0]+'.shoe'
        else:
            continue
        p,q=(target,tag) if tag.endswith('.lip') else (tag,target)
        i,j=keys[p],keys[q]
        d=min(depth for label,sign,depth in surfaces if label==p and not sign)
        top=surfaces[p,False,d]
        # Le boccole attraversano il piano d'appoggio e tornano nella canna.
        base=surfaces[q,True,d]
        shared=sum(clip(a,b) for a in top for b in base
                   if max(a)[0]>=min(b)[0] and max(b)[0]>=min(a)[0])
        result[tag]=round(shared*100,4)
        if shared>.00001 and j not in parts[i]['contatti']:
            parts[i]['contatti'].append(j)
            parts[j]['contatti'].append(i)
    return result


def audit(obj, spans, label):
    """Isole con nome univoco. I quattro appoggi si trovano sul muro Y +2 cm."""
    mesh = obj.data
    mesh.calc_loop_triangles()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bad = sum(not edge.is_contiguous for edge in bm.edges)
    bm.free()
    tags, expected = [], set()
    for name, end, links in spans:
        assert end > len(tags)
        tags.extend([name]*(end-len(tags)))
        expected.update(tuple(sorted((name, other))) for other in links)
    assert len(mesh.vertices) == len(tags)
    stats, parts = CHECKS['contacts'](mesh, tags)
    assert len(parts) == len(spans) == len({p['gruppo'] for p in parts})
    bearing_areas=footprints(mesh,tags,parts)
    actual, reached = set(), set()
    limits = [p['estremi'] for p in parts]
    lo = [min(a[i] for a,b in limits) for i in range(3)]
    hi = [max(b[i] for a,b in limits) for i in range(3)]
    # Parete nord, listelli su Y 309,57..310,03. Distanze fra scatole assiali
    # conservative, anche in presenza di smussi e di profili a Z.
    seam = 999
    for i, item in enumerate(parts):
        a,b = item['estremi']
        if abs(b[1]-2)<.0002:
            reached.add(i)
        for k in range(1,9):
            x = 298-712*k/9
            dx = max(0, x-.24-b[0], a[0]-x-.24)
            dy = max(0, 1.57-b[1])
            seam = min(seam,(dx**2+dy**2)**.5)
        for j in item['contatti']:
            actual.add(tuple(sorted((item['gruppo'],parts[j]['gruppo']))))
    wall = sorted(parts[i]['gruppo'] for i in reached)
    bearing = defaultdict(float)
    ledges = defaultdict(lambda:defaultdict(list))
    for tri in mesh.loop_triangles:
        ix = tri.vertices
        key = tags[ix[0]]
        if key in wall and all(abs(mesh.vertices[k].co.y-.02)<.000001 for k in ix):
            bearing[key] += tri.area*1e4
        if key.startswith(("clip.","rail.")) and abs(tri.normal.z)>.9999:
            for h in (.29,.3072):
                if all(abs(mesh.vertices[k].co.z-h)<.000001 for k in ix):
                    ledges[key.split('.')[1]+f" @ {100*h:g}"][key].append(tri)
    seats = {}
    for location, pair in ledges.items():
        # Le battute sono rettangolari. Intersecare solo i tratti piani.
        bounds = []
        for triangles in pair.values():
            points = [mesh.vertices[k].co*100 for tri in triangles for k in tri.vertices]
            x,y,_ = zip(*points)
            area = sum(t.area for t in triangles)*1e4
            assert abs(area-(max(x)-min(x))*(max(y)-min(y)))<.001
            bounds.append((min(x),max(x),min(y),max(y)))
        assert len(bounds)==2
        x0,x1,y0,y1 = zip(*bounds)
        seats[location] = max(0,min(x1)-max(x0))*max(0,min(y1)-max(y0))
    # La battuta visibile attorno al feltro è continua. Nessun ornamento
    # deve uscire dal rettangolo utile, neppure nei quattro angoli raggiati.
    margins = defaultdict(list)
    for v, tag in zip(mesh.vertices,tags):
        x,y,z = v.co*100
        family = tag.split('.')[0]
        if family in ('pipe','fastener','header','thread','line','clef','three','four','phrase','barline'):
            a,b = abs(x)-60.4,abs(z)-36.4
            margin = 8.9 - (max(a,0)**2 + max(b,0)**2)**.5 - min(max(a,b),0)
            margins[family].append(margin)
    gaps = {k:round(min(v)*10,4) for k,v in margins.items()}
    pending = list(reached)
    while pending:
        for i in parts[pending.pop()]['contatti']:
            if i not in reached:
                reached.add(i)
                pending.append(i)
    summary = dict(volumi=len(parts), collegati=len(reached), muro=wall,
                   isolati=[p['gruppo'] for i,p in enumerate(parts) if i not in reached],
                   invertiti=[parts[i]['gruppo'] for i in stats['invertiti']],
                   ripiegati=[parts[i]['gruppo'] for i in stats['ripiegati']],
                   contatti=len(actual), mancanti=sorted(expected-actual),
                   superficie_muro_cm2={k:round(v,4) for k,v in bearing.items()},
                   battute_cm2={k:round(v,4) for k,v in seats.items()},
                   margini_feltro_mm=gaps,
                   inattesi=sorted(actual-expected), bordi_errati=bad,
                   degeneri=sum(t.area<1e-12 for t in mesh.loop_triangles),
                   vertici=len(tags), triangoli=len(mesh.loop_triangles), estremi_cm=[lo,hi],
                   fuga_minima_mm=round(seam*10,3),
                   cornice_cm=round(297-176-hi[2],3), onda_cm=round(84+lo[0],3))
    summary['prese_minime_mm2']={kind:min(v for k,v in bearing_areas.items() if token in k)
                                 for kind,token in [('boccole','.lip'),('barre','.stud.'),('segni','.pin.')]}
    (OUT/(label+'-prese.json')).write_text(json.dumps(bearing_areas,indent=2),encoding='utf-8')
    (OUT/(label+'.json')).write_text(json.dumps(dict(riepilogo=summary, parti=parts),indent=1),
                                     encoding='utf-8')
    return summary


def export(scene, obj):
    """FBX statico senza collisione. Solo la mesh scelta, nessuna luce o camera del set."""
    from io_scene_fbx import export_fbx_bin as source
    spec = importlib.util.spec_from_file_location('io_scene_fbx.accordo091',source.__file__)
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
    bpy.context.view_layer.update()
    assert not any(ob.name.startswith('UCX_') for ob in scene.objects)
    status=writer.save_single(Report(),scene,bpy.context.evaluated_depsgraph_get(),
           filepath=str(OUT/(NAME+'.fbx')),context_objects=[obj],
           object_types={'MESH'},bake_anim=False,axis_forward='Y',axis_up='Z',
           apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_tspace=False,
           use_mesh_modifiers=True,use_triangles=True,mesh_smooth_type='FACE',add_leaf_bones=False)
    assert 'FINISHED' in status


def corners(mesh):
    assert len(mesh.uv_layers)==1
    n=len(mesh.loops)
    uv=np.empty(n*2,dtype=np.float32)
    ix=np.empty(n,dtype=np.int32)
    slots=np.empty(len(mesh.polygons),dtype=np.int32)
    size=np.empty_like(slots)
    mesh.loops.foreach_get('vertex_index',ix)
    mesh.uv_layers.active.data.foreach_get('uv',uv)
    mesh.polygons.foreach_get('material_index',slots)
    mesh.polygons.foreach_get('loop_total',size)
    assert np.all(np.isfinite(uv))
    return np.unique(np.column_stack((ix,np.repeat(slots,size),uv.view(np.int32).reshape(-1,2))),axis=0)


def verify(stats):
    assert len(stats['muro'])==4 and stats['estremi_cm'][1][1]==2
    assert len(stats['superficie_muro_cm2'])==4 and min(stats['superficie_muro_cm2'].values())>2
    assert len(stats['battute_cm2'])==4 and min(stats['battute_cm2'].values())>3
    assert min(stats['prese_minime_mm2'].values())>2
    assert min(stats['margini_feltro_mm'].values())>0
    assert stats['estremi_cm'][0][1]>=-10
    assert min(stats[k] for k in ('fuga_minima_mm','onda_cm','cornice_cm'))>0
    for k in ('isolati','invertiti','ripiegati','mancanti','inattesi','bordi_errati','degeneri'):
        assert not stats[k], (k,stats[k])


def roundtrip(scene):
    obj, = [o for o in scene.objects if o.name.startswith(NAME)]
    spans = json.loads(scene['parts'])
    before = audit(obj,spans,'sorgente')
    verify(before)
    export(scene,obj)
    check=bpy.data.scenes.new("091 · Ritorno FBX")
    try:
        bpy.context.window.scene=check
        assert 'FINISHED' in bpy.ops.wm.fbx_import(filepath=str(OUT/(NAME+'.fbx')))
        bpy.context.view_layer.update()
        model, = check.objects
        assert model.name.split('.')[0]==NAME
        slots=[m.name.split('.')[0] for m in model.data.materials]
        assert slots==[m.name.split(' · ')[-1].split('.')[0] for m in obj.data.materials], slots
        err=CHECKS['compare'](obj,model)
        assert err<.001,err
        after=audit(model,spans,'ritorno')
        verify(after)
        a,b=corners(obj.data),corners(model.data)
        assert np.array_equal(a,b),(len(a),len(b))
        result=dict(scarto_mm=err,slot=slots,esito=after,scena=check.name,coppie_uv=len(a))
        (OUT/'esportazione.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        return result
    finally:
        bpy.context.window.scene=scene
