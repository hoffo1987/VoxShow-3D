"""093 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.
"""
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
from mathutils.geometry import intersect_point_tri_2d
import runpy
import json

import bpy
import bmesh


HERE = Path(__file__).resolve().parent
CHECKS = runpy.run_path(str(HERE/'controllo_banco.py'))


def inspect(obj,spans,label,out,scale,wall,center,height):
    """Verifica le singole battute sul fondale, comprese le impronte sul dorso."""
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
    actual, reached = set(), set()
    limits = [p['estremi'] for p in parts]
    lo = [min(a[i] for a,b in limits) for i in range(3)]
    hi = [max(b[i] for a,b in limits) for i in range(3)]
    overlaps=[]
    for i,part in enumerate(parts):
        key=part['gruppo']
        a,b=part['estremi']
        if key.endswith('.wall'):
            assert abs(b[1]-wall)<.0001
            reached.add(i)
        else:
            assert b[1]<wall-.01,key
        for j in part['contatti']:
            if j<i:
                continue
            c,d=parts[j]['estremi']
            other=parts[j]['gruppo']
            actual.add(tuple(sorted((key,other))))
            # La profondità di ogni coppia deve incontrarsi su un solo piano.
            if min(b[1],d[1])-max(a[1],c[1])>.00015:
                overlaps.append([key,other])
    bearings=defaultdict(float)
    bottoms=defaultdict(list)
    offsets={k:[p for p in links if p.endswith('.seat')] for k,_,links in spans}
    bases={key for key,v in offsets.items() if v}
    flanges=defaultdict(list)
    for t in mesh.loop_triangles:
        ids=t.vertices
        key=tags[ids[0]]
        if abs(t.normal.y)<.999999:
            continue
        if key.endswith('.wall') and all(abs(mesh.vertices[k].co.y*100-wall)<.0001 for k in ids):
            bearings[key]+=t.area*1e4*scale**2
        if key in bases and t.normal.y>0:
            bottoms[key].append(tuple(ids))
        if key.endswith('.seat') and t.normal.y<0:
            flanges[key].extend(ids)
    def xz(i):
        p=mesh.vertices[i].co*100
        return Vector((p.x,p.z))
    seats={}
    for key in bases:
        outline=set()
        triangles=[]
        for tri in bottoms[key]:
            triangles.append(tuple(map(xz,tri)))
            for i,j in zip(tri,tri[1:]+tri[:1]):
                edge=tuple(sorted((i,j)))
                outline.symmetric_difference_update([edge])
        for pin in offsets[key]:
            points=[xz(i) for i in set(flanges[pin])]
            center_pt=sum(points,Vector((0,0)))/len(points)
            assert any(intersect_point_tri_2d(center_pt,*t) for t in triangles),pin
            def gap(u,v):
                step=v-u
                t=max(0,min(1,(center_pt-u).dot(step)/step.length_squared))
                return (center_pt-u-t*step).length
            radius=max((p-center_pt).length for p in points)
            margin=min(gap(xz(i),xz(j)) for i,j in outline)-radius
            seats[pin]=round(margin*10*scale,4)
    assert len(bearings)==len(seats)==len(reached)
    pending=list(reached)
    while pending:
        for i in parts[pending.pop()]['contatti']:
            if i not in reached:
                reached.add(i)
                pending.append(i)
    x0=center+scale*lo[0]
    x1=center+scale*hi[0]
    z0=height+scale*lo[2]
    z1=height+scale*hi[2]
    summary=dict(volumi=len(parts),collegati=len(reached),attacchi=len(seats),
                 isolati=[p['gruppo'] for i,p in enumerate(parts) if i not in reached],
                 invertiti=[parts[i]['gruppo'] for i in stats['invertiti']],
                 ripiegati=[parts[i]['gruppo'] for i in stats['ripiegati']],
                 contatti=len(actual),mancanti=sorted(expected-actual),compenetrazioni=overlaps,
                 inattesi=sorted(actual-expected),bordi_errati=bad,
                 degeneri=sum(t.area<1e-12 for t in mesh.loop_triangles),
                 vertici=len(tags),triangoli=len(mesh.loop_triangles),estremi_cm=[lo,hi],
                 margine_perni_mm=min(seats.values()),impronta_minima_mm2=round(min(bearings.values())*100,4),
                 larghezza_cm=round(x1-x0,4),altezza_cm=round(z1-z0,4),
                 limiti_setto_cm=[round(k,5) for k in (x0,x1,z0,z1)],
                 distanza_bordo_mm=round(10*min(223+x0,223-x1,z0-18,300-z1),4),
                 sporgenza_cm=round((wall-lo[1])*scale,4))
    report=dict(riepilogo=summary,parti=parts,impronte_cm2=bearings,margini_mm=seats)
    (out/(label+'.json')).write_text(json.dumps(report,indent=1),encoding='utf-8')
    return summary


def verify(stats):
    for k in ('isolati','compenetrazioni','invertiti','ripiegati','mancanti',
              'inattesi','bordi_errati','degeneri'):
        assert not stats[k],(k,stats[k])
    assert min(stats[k] for k in ('margine_perni_mm','impronta_minima_mm2','distanza_bordo_mm'))>0


def roundtrip(scene,name,out,audit,check):
    # Isolare i nomi dell'esportatore in un modulo nuovo per ogni chiamata MCP.
    library=runpy.run_path(str(HERE/'controllo_partitura.py'))
    export=library['export']
    corners=library['corners']
    export.__globals__.update(OUT=out,NAME=name)
    import numpy as np
    obj, = [o for o in scene.objects if o.name.startswith(name)]
    spans = json.loads(scene['parts'])
    before = audit(obj,spans,'sorgente')
    check(before)
    export(scene,obj)
    check_scene=bpy.data.scenes.new(out.name+" · Ritorno FBX")
    try:
        bpy.context.window.scene=check_scene
        assert 'FINISHED' in bpy.ops.wm.fbx_import(filepath=str(out/(name+'.fbx')))
        bpy.context.view_layer.update()
        model, = check_scene.objects
        assert model.name.split('.')[0]==name
        slots=[m.name.split('.')[0] for m in model.data.materials]
        assert slots==[m.name.split(' · ')[-1].split('.')[0] for m in obj.data.materials], slots
        err=CHECKS['compare'](obj,model)
        assert err<.001,err
        after=audit(model,spans,'ritorno')
        check(after)
        a,b=corners(obj.data),corners(model.data)
        assert np.array_equal(a,b),(len(a),len(b))
        result=dict(scarto_mm=err,slot=slots,esito=after,scena=check_scene.name,coppie_uv=len(a))
        (out/'esportazione.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        return result
    finally:
        bpy.context.window.scene=scene
