"""085 · Inventario e totali, una sola voce, foto vere e brief prima del modello.
Solo Blender tramite MCP, anche per varianti e verifiche in macro.
UE e gioco solo a foyer finito e su richiesta esplicita.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import runpy
import bpy
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Saved/085'
NAME='SM_Salotto'
checks=runpy.run_path(str(HERE/'Ingresso/controllo_banco.py'))
labels=checks['labels']


def dimensions(mesh,tags):
    points=[v.co*100 for v in mesh.vertices]
    groups=defaultdict(list)
    faces=defaultdict(list)
    for p,tag in zip(points,tags):
        groups[tag].append(p)
    for tri in mesh.loop_triangles:
        faces[tags[tri.vertices[0]]].append(tuple(tri.vertices))
    trees={}
    def surface(tag):
        if tag not in trees:
            trees[tag]=BVHTree.FromPolygons(points,faces[tag],all_triangles=True)
        return trees[tag]
    def rim(tag,z):
        pts=[p for p in groups[tag] if abs(p.z-z)<.0002]
        assert pts,(tag,z)
        return pts
    gaps={}
    def bearing(tag,z,support):
        tree=surface(support)
        pts=rim(tag,z)
        def distance(p):
            # Sui triangoli lunghi delle traverse il punto più vicino è mal condizionato.
            # Intersecare la faccia perpendicolarmente, verificando a parte i bordi a filo.
            h=tree.ray_cast((p.x,p.y,p.z+.05),(0,0,-1),.101)[0]
            if h is not None and abs(h.z-p.z)<.0002:
                return abs(h.z-p.z)
            return tree.find_nearest(p)[3]
        gaps[f"{tag}/{support}"]=round(max(map(distance,pts))*10,6)
    def max_abs(tag,axis):
        return max(abs(p[axis]) for p in groups[tag])
    floors=[]
    plates=[]
    for j in range(3):
        for side in (-1,1):
            t=f'{j}_{side}'
            floors.extend(rim('felt'+t,0))
            bearing('felt'+t,.29,'shoe'+t)
            bearing('wood'+t,4,'shoe'+t)
            bearing('wood'+t,12.48,'socket'+t)
            bearing('socket'+t,13.37,'plate'+t)
            bearing('plate'+t,14,'frame')
            plates.extend(rim('plate'+t,14))
        for kind in ('seat','back'):
            bearing(kind+str(j),25.1,'deck')
        bearing(f'lining{j}',14,'frame')
    for post in [tag for tag in groups if tag.startswith(('post','slat'))]:
        bearing(post,26.8,'lower')
        bearing(post,73.75,'upper')
    for i in (-1,1):
        bearing(f'arm{i}',20.85,'frame')
        bearing(f'pad{i}',60.4,f'arm{i}')
        bearing(f'beam{i*32.8}',14,'frame')
    bearing('support',20.85,'frame')
    bearing('deck',21.97,'support')
    bearing('lower',20.85,'frame')
    bearing('signature',13.55,'lining1')
    # Distanze sul tratto piano, al netto dei raggi di raccordo.
    arms=[p for side in (-1,1) for p in rim(f'arm{side}',20.85)]
    frame=min(7.05-(max(0,abs(p.x)-103.9)**2+max(0,abs(p.y)-28.7)**2)**.5 for p in arms)
    edge={}
    for tag in groups:
        if tag.startswith('boss'):
            y=float(tag.split('_')[1])
            edge[tag]=1.15-max(abs(p.y-y) for p in groups[tag])
        elif tag.startswith('bolts'):
            ring=rim('plate'+tag[5:],13.37)
            x,y=[sum(p[i] for p in ring)/len(ring) for i in (0,1)]
            rr=[((p.x-x)**2+(p.y-y)**2)**.5 for p in groups[tag]]
            edge[tag]=min(min(rr)-3.26,4.59-max(rr))
    margins=dict(piastre=35.1-max(abs(p.y) for p in plates),braccioli=frame,
                 rosette_e_viti=min(edge.values()),
                 selle=5.95-max(abs(abs(p.x)-104.65) for side in (-1,1) for p in groups[f'pad{side}']),
                 sedute_contro_braccioli=98.7-max(max_abs(f'seat{j}',0) for j in range(3)),
                 parete=45-max(p.y for p in points),battiscopa=41-max(p.y for p in points if p.z<13.999),
                 trittico=126-max(p.z for p in points))
    soft={}
    for i in (0,2):
        pts=groups[f'pillow{i}']
        for tag,base,d,axis,sign in ((f'seat{i}',(0,0,51),(0,0,-1),2,-1),
                                    (f'back{i}',(0,-10,0),(0,1,0),1,1)):
            tree=surface(tag)
            samples=[]
            for p in pts:
                q=p.copy()
                q[axis]=base[axis]
                h=tree.ray_cast(q,d)[0]
                if h is not None:
                    samples.append((p[axis]-h[axis])*sign)
            soft[tag]=round(max(samples)*10,4)
    bounds=[tuple(round(v,5) for v in op) for op in (map(min,zip(*points)),map(max,zip(*points)))]
    return dict(estremi_cm=bounds,vertici_a_terra=len(floors),
                scarto_terra_mm=max(abs(p.z) for p in floors)*10,
                distacchi_mm=gaps,margini_mm={k:round(v*10,4) for k,v in margins.items()},
                compressione_guanciali_mm=soft)


def audit(obj,tags,label):
    checks['audit'].__globals__['OUT']=OUT
    stats=checks['audit'](obj,tags,label)
    target=OUT/(label+'.json')
    parts=json.loads(target.read_text(encoding="utf-8"))['parti']
    def family(i):
        return re.sub('[^a-z]','',parts[i]['gruppo'])
    pairs=Counter(' '.join(sorted((family(i),family(j)))) for i,j in stats.pop('interferenze'))
    # Bottone rivestito e collarino possono entrambi prendere la piega del dorso.
    expected={'arm frame':2,'back deck':3,'back post':2,'back slat':15,'back upper':3,
              'beam frame':2,'binding pillow':195,'bolts plate':24,'arm boss':8,
              'back button':pairs['back button'],'cap lower':4,'cap upper':4,'deck support':1,
              'fans pillow':120,'knot pillow':2,'frame lining':3,'frame lower':1,
              'arm pad':2,'back pillow':2,'pillow seat':2,'frame plate':6,'plate socket':6,
              'lower post':4,'post upper':4,'railinlay upper':1,'seam seat':564,'deck seat':3,
              'felt shoe':6,'lining signature':1,'lower slat':15,'slat upper':15,
              'socket wood':6,'frame support':1,'shoe wood':6}
    buttons={parts[i]['gruppo'] for i,p in enumerate(parts)
             if family(i)=='button' and any(family(j)=='back' for j in p['contatti'])}
    stats.update(contatti=pairs,bottoni=len(buttons),**dimensions(obj.data,tags))
    target.write_text(json.dumps(dict(riepilogo=stats,parti=parts),indent=1),encoding='utf-8')
    assert not any(stats[k] for k in ('isolati','invertiti','ripiegati','bordi_errati','degeneri'))
    assert pairs==expected and len(buttons)==12,(pairs-Counter(expected),Counter(expected)-pairs)
    assert stats['pattini']==6 and stats['vertici_a_terra']==240
    assert min(stats['margini_mm'].values())>0
    assert max(stats['distacchi_mm'].values())<.002
    assert all(0<depth<2 for depth in stats['compressione_guanciali_mm'].values())
    return {k:v for k,v in stats.items() if k not in ('gruppi','distacchi_mm')}


def export(s,obj):
    # Istanza privata dell'esportatore di Blender. I nomi locali del set fotografico
    # vengono tradotti nei nomi di contratto solo sull'FBX, senza rinominare materiali.
    import importlib.util
    from io_scene_fbx import export_fbx_bin as source
    spec = importlib.util.spec_from_file_location('io_scene_fbx.sofa085',source.__file__)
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
    assert len(colliders)==4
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
    check=bpy.data.scenes.new("085 · Ritorno FBX")
    try:
        bpy.context.window.scene=check
        assert 'FINISHED' in bpy.ops.wm.fbx_import(filepath=str(OUT/(NAME+'.fbx')))
        bpy.context.view_layer.update()
        assert len(check.objects)==5
        model, = [ob for ob in check.objects if ob.name.startswith(NAME)]
        actual=sorted([ob for ob in check.objects if ob.name.startswith('UCX_')],key=lambda ob:ob.name)
        assert [x.name.split('.')[0] for x in actual]==[f'UCX_{NAME}_{i:02}' for i in range(4)]
        assert len(model.data.uv_layers)==1
        slots=[m.name.split('.')[0] for m in model.data.materials]
        assert slots==[m.name.split(' · ')[-1].split('.')[0] for m in obj.data.materials], slots
        err=[compare(a,b) for a,b in zip([obj]+colliders,[model]+actual)]
        assert max(err)<.001,err
        stats=audit(model,labels(obj),'ritorno')
        return dict(scarti_mm=err,slot=slots,esito=stats,scena=check.name)
    finally:
        bpy.context.window.scene=s


def verify(name):
    old=bpy.context.window.scene
    try:
        s=bpy.data.scenes[name]
        bpy.context.window.scene=s
        obj=next(o for o in s.objects if o.name.startswith(NAME))
        source=audit(obj,labels(obj),'sorgente')
        fbx=roundtrip(s,obj)
        fbx['sorgente']=source
        (OUT/'esportazione.json').write_text(json.dumps(fbx,indent=2),encoding='utf-8')
        return fbx
    finally:
        bpy.context.window.scene=old
