"""097 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Verifica del battente. Le radici del grafo sono le tre boccole, distanti dal pavimento.
"""
import json
from pathlib import Path
import runpy
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/097'
NAME='SM_AntaIngresso'
QA=runpy.run_path(str(HERE/'controllo_telaio.py'))
QA['audit'].__globals__['OUT']=OUT
CORNERS=runpy.run_path(str(HERE/'controllo_partitura.py'))['corners']


def audit(ob,spans,label):
    stats=QA['audit'](ob,spans,label)
    path=OUT/(label+'.json')
    pieces=json.loads(path.read_text(encoding='utf-8'))['parti']
    seeds={i for i,p in enumerate(pieces) if p['gruppo'].endswith('.barrel.2')}
    assert len(seeds)==3
    for start in seeds:
        seen={start}
        todo=[start]
        while todo:
            for i in pieces[todo.pop()]['contatti']:
                if i not in seen:
                    todo.append(i)
                    seen.add(i)
        assert len(seen)==len(pieces)
    stats.update(collegati=len(seen),isolati=[],cardini=len(seeds))
    path.write_text(json.dumps(dict(riepilogo=stats,parti=pieces),indent=1),encoding='utf-8')
    for k in ('invertiti','ripiegati','mancanti','inattesi','incastri','bordi_errati','degeneri','appoggi_cm2'):
        assert not stats[k],(k,stats[k])
    return stats


def export(s,obj):
    # Istanza privata dell'esportatore di Blender. I nomi locali del set fotografico
    # vengono tradotti nei nomi di contratto solo sull'FBX, senza rinominare materiali.
    import importlib.util
    from io_scene_fbx import export_fbx_bin as source
    spec = importlib.util.spec_from_file_location('io_scene_fbx.leaf097',source.__file__)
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
    assert len(colliders)==1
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


def roundtrip(scene,ob):
    bpy.context.window.scene=scene
    spans=json.loads(scene['parts'])
    before=audit(ob,spans,'sorgente')
    box,=export(scene,ob)
    check=bpy.data.scenes.new('097 · Ritorno FBX')
    try:
        bpy.context.window.scene=check
        assert 'FINISHED' in bpy.ops.wm.fbx_import(filepath=str(OUT/(NAME+'.fbx')))
        bpy.context.view_layer.update()
        assert len(check.objects)==2
        model,=[o for o in check.objects if o.name.split('.')[0]==NAME]
        ucx,=[o for o in check.objects if o.name.split('.')[0]=='UCX_'+NAME+'_00']
        slots=[m.name.split('.')[0] for m in model.data.materials]
        assert slots==[m.name.split(' · ')[-1].split('.')[0] for m in ob.data.materials],slots
        err=compare(ob,model)
        col=compare(box,ucx)
        assert max(err,col)<.001
        assert model.matrix_world.translation.length<1e-6
        points=np.asarray([(ucx.matrix_world@v.co)[:] for v in ucx.data.vertices])*100
        assert len(points)==8
        limits=[points.min(0),points.max(0)]
        assert np.allclose(limits,[[0,-8.9,.65],[101.63,-3.3,221.15]],atol=.0002,rtol=0)
        after=audit(model,spans,'ritorno')
        assert before==after
        footprints=seats(ob,'sorgente')
        assert footprints==seats(model,'ritorno')
        assert min(footprints.values())>0
        a,b=CORNERS(ob.data),CORNERS(model.data)
        assert np.array_equal(a,b)
        report=dict(scarto_mm=err,ucx_mm=col,ucx_cm=np.round(limits,4).tolist(),
                    slot=slots,esito=after,scena=check.name,coppie_uv=len(a))
        (OUT/'esportazione.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        return check,model
    finally:
        bpy.context.window.scene=scene


def motion(frame,leaf,label):
    report=QA['swing'](frame,leaf,label,.5)
    assert not report['collisioni'] and report['centro_mm']>1.9
    fit=runpy.run_path(str(HERE/'verifica_vano.py'))['fit'](frame,leaf)
    assert not fit['da_esaminare'] and fit['mezzeria_minima_mm']>2.0
    assert fit['luce_90_cm']>=162.69
    def groups(ob,folder):
        start=0
        points=np.asarray([v.co[:] for v in ob.data.vertices])*100
        for tag,end,_ in json.loads((folder/'parti.json').read_text(encoding='utf-8')):
            yield tag,points[start:end]
            start=end
        assert start==len(points)
    fixed=dict(groups(frame,OUT.parent/'096'))
    moving=dict(groups(leaf,OUT))
    tests=[]
    for z in (29.,111.,193.):
        sleeve=np.concatenate([moving[f'hinge.{z}.barrel.{i}'] for i in range(5)])
        # Apotema del foro, raggio circoscritto del perno. Vale per tutta la corsa.
        bore=np.linalg.norm(sleeve[:,:2],axis=1).min()*np.cos(np.pi/48)
        for side in (-1,1):
            pin=next(k for k in fixed if k.endswith('.spindle') and
                     abs(fixed[k][:,2].mean()-z)<.1 and np.sign(fixed[k][0,0])==side)
            stem=pin.rsplit('.',1)[0]
            rad=np.linalg.norm(fixed[pin][:,:2]-[side*102.18,6.1],axis=1).max()
            below=sleeve[:,2].min()-fixed[stem+'.outer.-1'][:,2].max()
            above=fixed[stem+'.outer.1'][:,2].min()-sleeve[:,2].max()
            assert min(above,below)>.129 and bore-rad>.05
            tests.append(dict(lato=side,quota=z,radiale_mm=round((bore-rad)*10,4),
                              alto_mm=round(above*10,4),basso_mm=round(below*10,4)))
    fit['giochi']=tests
    (OUT/(label+'-vano.json')).write_text(json.dumps(fit,indent=2),encoding='utf-8')
    return report

def seats(ob,label):
    """Impronte sul supporto. Confronto di tutta la suola a contatto, inclusi i bordi dei fori."""
    spans=json.loads((OUT/'parti.json').read_text(encoding='utf-8'))
    tags=[]
    for j,(_,n,_) in enumerate(spans):
        tags.extend([j]*(n-len(tags)))
    mesh=ob.data
    mesh.calc_loop_triangles()
    xyz=np.asarray([v.co[:] for v in mesh.vertices])*100
    tris=np.asarray([t.vertices[:] for t in mesh.loop_triangles])
    groups=np.asarray(tags)[tris[:,0]]
    lookup={name:i for i,(name,_,_) in enumerate(spans)}
    order=np.argsort(groups)
    limits=np.searchsorted(groups[order],np.arange(len(spans)+1))
    def part(i):
        return tris[order[limits[i]:limits[i+1]]]
    limits3=np.array([[p.min(0),p.max(0)] for p in (xyz[part(i).ravel()] for i in range(len(spans)))])
    margins={}
    for i,(key,_,parents) in enumerate(spans):
        # Controllo dell'appoggio completo delle viti, delle stelle, degli inserti,
        # delle piastre, delle rosette e delle mensole sulle due facce.
        if len(parents)==2 and key.endswith('.cap.3'):
            parent=parents[1]
        elif len(parents)==1:
            parent=parents[0]
        else:
            continue
        if not (key.endswith(('.base','.wing','.plate','.kick','.arm.0','.ring','.bridge'))
                or '.rivet.' in key or '.star.' in key or parent.endswith(('.enamel','.plinth'))
                or (key.endswith('.cap.3') and '.pull.' in key)):
            continue
        j=lookup[parent]
        # La testa della mensola poggia sulla spianatura del pomo.
        if key.endswith('.cap.3'):
            i,j=j,i
            key=parent
        lo,hi=limits3[i]
        low,high=limits3[j]
        gap=np.minimum(hi,high)-np.maximum(lo,low)
        axis=int(gap.argmin())
        assert abs(gap[axis])<.0002,(key,gap)
        plane=min(hi[axis],high[axis])
        axes=[k for k in range(3) if k!=axis]
        def contact(j):
            t=part(j)
            return t[(abs(xyz[t,axis]-plane)<.0002).all(1)]
        edges=set()
        for u,v,w in contact(j):
            edges.symmetric_difference_update(tuple(sorted(pair)) for pair in ((u,v),(v,w),(w,u)))
        v,w=xyz[np.array(list(edges))][:,:,axes].transpose((1,0,2))
        d=w-v
        h=(d*d).sum(1)
        assert np.min(h)>0
        points=xyz[np.unique(contact(i))][:,axes]
        distance=1e6
        for start in range(0,len(points),80):
            pos=points[start:start+80,None,:]-v
            t=np.clip((pos*d).sum(2)/h,0,1)
            dist=np.min(np.linalg.norm(pos-t[:,:,None]*d,axis=2),axis=1)
            x,y=pos.transpose(2,0,1)
            cross=(y>=0)!=(y>=d[:,1])
            right=(x*d[:,1]-y*d[:,0])*d[:,1]<0
            inside=np.sum(cross & right,axis=1)%2
            distance=min(distance,np.min(dist*(2*inside-1)))
        assert len(points)
        margins[key]=round(float(distance)*10,4)
    (OUT/(label+'-sedi.json')).write_text(json.dumps(margins,indent=2),encoding='utf-8')
    return margins
