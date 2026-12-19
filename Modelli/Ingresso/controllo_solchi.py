"""092 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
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
OUT = HERE.parents[1] / 'Saved/092'
NAME = 'SM_Solchi'
CHECKS = runpy.run_path(str(HERE/'controllo_banco.py'))


def audit(obj, spans, label):
    """Tre gruppi disgiunti, appoggi sui piani Y 310 e X 379."""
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
    # Trasformazioni inverse ricavate dalle quote di posa in VoxFoyer.cpp.
    # Per tutte le parti, y è la distanza all'indietro dal dorso del legno.
    local={}
    def coords(group,p):
        x,y,z=p
        if group=='lp':
            return x+153,y-308,z-174
        return y-(455 if group=='four' else -455),381-x,z-161
    margins=defaultdict(list)
    projections=defaultdict(float)
    wrong=[]
    sections=defaultdict(list)
    # Intersecare le sezioni reali delle staffe piegate con le viti e con
    # la staffa complementare. Le sole scatole d'ingombro qui si sovrappongono.
    clip=runpy.run_path(str(HERE.parent/'tramonto_blender.py'))['clipped_area']
    def seat(tri):
        (u,v),(x,y),(w,h)=tri
        return tri if (x-u)*(h-v)<(w-u)*(y-v) else tri[::-1]
    for tri in mesh.loop_triangles:
        key=tags[tri.vertices[0]]
        group,family=key.split('.',1)
        if family.startswith(('rail.','clip.')) and family.count('.')==1:
            points=[coords(group,mesh.vertices[k].co*100) for k in tri.vertices]
            if max(p[0] for p in points)-min(p[0] for p in points)<.0001:
                sections[key].append(seat([(p[1],p[2]) for p in points]))
    def pierced(u,v):
        return sum(abs(clip(p,q)) for p in u for q in v)>.0005
    rim=[]
    ledge=[]
    bottom=[]
    for v,tag in zip(mesh.vertices,tags):
        if tag in ('lp.vinyl','lp.label'):
            u,y,z=coords('lp',v.co*100)
            r=(u*u+z*z)**.5
            if tag=='lp.label':
                rim.append(r)
                bottom.append(-y)
            elif r<15 and abs(5.46+y)<.0001:
                ledge.append(r)
    for i,item in enumerate(parts):
        key=item['gruppo']
        group,family=key.split('.',1)
        p,q=map(lambda v:coords(group,v),item['estremi'])
        a,b=[tuple(map(fn,zip(p,q))) for fn in (min,max)]
        local[key]=(a,b)
        assert b[1]<=2.0002,(key,b)
        projections[group]=max(projections[group],2-a[1])
        if abs(b[1]-2)<.0002:
            reached.add(i)
        if group=='lp':
            for k in range(1,9):
                x=-203+712*k/9
                dx=max(0,x-.24-b[0],a[0]-x-.24)
                dy=max(0,1.57-b[1])
                margins['giunti'].append((dx**2+dy**2)**.5)
            # X assoluto del disco -937. A sinistra la boiserie termina
            # a -1028,5. A destra l'applique inizia a -835, il lago a -781.
            margins['doghe'].append(a[0]+91.5)
            margins['applique'].append(102-b[0])
            margins['trittico'].append(156-b[0])
            margins['cornice alta'].append(297-174-b[2])
        else:
            width=max(abs(a[0]),abs(b[0]))
            margins[group+' piastra'].extend((123.5-width,76.5-max(abs(a[2]),abs(b[2]))))
            margins[group+' quinte'].append(124-width)
            margins[group+' imbotte'].append(455-width-269.5)
            margins[group+' varco'].append(455-width-249)
        for j in item['contatti']:
            other=parts[j]['gruppo']
            actual.add(tuple(sorted((key,other))))
            if j<i:
                c,d=local[other]
                # Ogni coppia ordinaria condivide un solo piano di battuta.
                overlap=min(min(q,t)-max(p,r) for p,q,r,t in zip(a,b,c,d))
                if overlap<=.0002:
                    continue
                if key in sections and other in sections:
                    if not pierced(sections[key],sections[other]):
                        continue
                if '.screw.' in key and other in sections:
                    u,v,w,h=a[1],a[2],b[1],b[2]
                    rect=[[(u,v),(u,h),(w,h)],[(u,v),(w,h),(w,v)]]
                    if not pierced(rect,sections[other]):
                        continue
                if {key,other}=={'lp.vinyl','lp.label'}:
                    # Misurare il pianetto tra il foro e il bordino rialzato
                    # sulla faccia del disco. Correzione per la corda del poligono.
                    from math import cos,pi
                    if (min(ledge)<min(rim)*cos(pi/140) and max(ledge)*cos(pi/168)>max(rim)
                            and abs(min(bottom)-5.46)<.0001):
                        continue
                wrong.append([key,other,round(overlap,4)])
    wall=sorted(parts[i]['gruppo'] for i in reached)
    bearing=defaultdict(float)
    ledges=defaultdict(lambda:defaultdict(list))
    for tri in mesh.loop_triangles:
        ix=tri.vertices
        key=tags[ix[0]]
        group,family=key.split('.',1)
        if key in wall:
            if all(abs(coords(group,mesh.vertices[k].co*100)[1]-2)<.0001 for k in ix):
                bearing[key]+=tri.area*1e4
        if family.startswith(('rail.','clip.')) and family.count('.')==1 and abs(tri.normal.z)>.9999:
            for z in (29,30.72):
                offset=174 if group=='lp' else 181
                if all(abs(mesh.vertices[k].co.z*100-z-offset)<.0001 for k in ix):
                    ledges[f'{group}.{family.split(".")[1]} @ {z:g}'][key].append(tri)
    seats={}
    for key,pair in ledges.items():
        spans_xy=[]
        for triangles in pair.values():
            points=[mesh.vertices[v].co*100 for tri in triangles for v in tri.vertices]
            x,y,_=zip(*points)
            assert abs(sum(t.area*1e4 for t in triangles)-(max(x)-min(x))*(max(y)-min(y)))<.003
            spans_xy.append((min(x),max(x),min(y),max(y)))
        assert len(spans_xy)==2
        x0,x1,y0,y1=zip(*spans_xy)
        seats[key]=round((min(x1)-max(x0))*(min(y1)-max(y0)),4)
    grooves=[]
    tips=defaultdict(list)
    for v,tag in zip(mesh.vertices,tags):
        group,key=tag.split('.',1)
        x,y,z=coords(group,v.co*100)
        if group=='lp':
            r=(x*x+z*z)**.5
            if key=='vinyl':
                margins['foro perno'].append(r-1.396)
                margins['ghiera'].append(42.22-r)
                if abs(y+5.432)<.0001:
                    grooves.append(r)
            if key.split('.')[0] in ('socket','vinyl','label','fan','dot','inner','piping'):
                margins['tessuto disco'].append(48.55-r)
        else:
            if key=='arrow':
                tips[group].append((abs(v.co.y*100),z))
            if key.split('.')[0] in ('tick','end','rule','shield','arrow'):
                u,w=abs(x)-99,abs(z)-53
                margins[group+' tessuto'].append(16-(max(0,u)**2+max(0,w)**2)**.5-min(max(u,w),0))
            if key.startswith(('leaf.','stud.','collar.')):
                u=x-(28 if group=='four' else -28)
                margins[group+' medaglione'].append(47.32-(u*u+z*z)**.5)
    grooves.sort()
    rings=1+sum(b-a>.001 for a,b in zip(grooves,grooves[1:]))
    assert rings%2==0 and len(grooves)==168*rings
    counts=[]
    for group in ('four','six'):
        counts.append(sum(k.startswith(group+'.tick.') and k.endswith('.enamel') for k in local))
        arrow=min(tips[group])
        assert abs(arrow[0]-352.19)<.001 and abs(arrow[1])<.001
    pending=list(reached)
    while pending:
        for i in parts[pending.pop()]['contatti']:
            if i not in reached:
                reached.add(i)
                pending.append(i)
    summary=dict(volumi=len(parts),collegati=len(reached),muro=wall,
                 isolati=[p['gruppo'] for i,p in enumerate(parts) if i not in reached],
                 invertiti=[parts[i]['gruppo'] for i in stats['invertiti']],
                 ripiegati=[parts[i]['gruppo'] for i in stats['ripiegati']],
                 contatti=len(actual),mancanti=sorted(expected-actual),compenetrazioni=wrong,
                 superficie_muro_cm2={k:round(v,4) for k,v in bearing.items()},
                 battute_cm2=seats,margini_mm={k:round(min(v)*10,3) for k,v in margins.items()},
                 sporgenze_cm={k:round(v,4) for k,v in projections.items()},
                 solchi=rings//2,tacche=counts,
                 inattesi=sorted(actual-expected),bordi_errati=bad,
                 degeneri=sum(t.area<1e-12 for t in mesh.loop_triangles),
                 vertici=len(tags),triangoli=len(mesh.loop_triangles),estremi_cm=[lo,hi])
    (OUT/(label+'.json')).write_text(json.dumps(dict(riepilogo=summary,parti=parts),indent=1),
                                     encoding='utf-8')
    return summary


def export(scene, obj):
    """FBX statico senza collisione. Solo la mesh scelta, nessuna luce o camera del set."""
    from io_scene_fbx import export_fbx_bin as source
    spec = importlib.util.spec_from_file_location('io_scene_fbx.solchi092',source.__file__)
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
    assert len(stats['muro'])==12
    assert len(stats['superficie_muro_cm2'])==12 and min(stats['superficie_muro_cm2'].values())>2
    assert len(stats['battute_cm2'])==12 and min(stats['battute_cm2'].values())>3
    assert min(stats['margini_mm'].values())>0
    assert stats['sporgenze_cm']['lp']<=10.1 and max(stats['sporgenze_cm'][k] for k in ('four','six'))<=8.46
    assert stats['solchi']==80 and stats['tacche']==[4,6]
    for k in ('isolati','compenetrazioni','invertiti','ripiegati','mancanti','inattesi','bordi_errati','degeneri'):
        assert not stats[k], (k,stats[k])


def roundtrip(scene):
    obj, = [o for o in scene.objects if o.name.startswith(NAME)]
    spans = json.loads(scene['parts'])
    before = audit(obj,spans,'sorgente')
    verify(before)
    export(scene,obj)
    check=bpy.data.scenes.new("092 · Ritorno FBX")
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
