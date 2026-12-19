"""087 · Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita."""
from collections import Counter,defaultdict
from pathlib import Path
import math
import json
import runpy
import re
import bpy
from mathutils import Matrix

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Saved/087'
NAME='SM_Felce'
checks=runpy.run_path(str(HERE/'Ingresso/controllo_banco.py'))
labels=checks['labels']


def parent_of(tag):
    special={'felt':'','base':'felt','plate':'base','column':'base','vase':'column','earth':'vase'}
    if tag in special:
        return special[tag]
    group=re.match('[a-z]+',tag)[0]
    number=tag[len(group):].split('_')[0]
    return dict(inlay='vase',sign='plate',screw='plate',cut='screw'+number,
                hair='bud'+number,scale='rachis'+number,bud='earth',fold='bud'+number,rachis='earth',blade='rachis'+number,grit='earth')[group]


def distances(mesh,tags):
    pts=[v.co*100 for v in mesh.vertices]
    group=defaultdict(list)
    for p,label in zip(pts,tags):
        group[label].append(p)
    def ring(tag,z):
        rr=[p.xy.length for p in group[tag] if abs(p.z-z)<.0002]
        assert rr,(tag,z)
        return rr
    def support(child,parent,z,n):
        a,b=ring(child,z),ring(parent,z)
        return round(10*(max(b)*math.cos(math.pi/n)-max(a)),4)
    floor=ring('felt',0)
    fit=dict(feltro=support('felt','base',.28,192),piastra=support('plate','base',.28,192),
             fusto=support('column','base',4.43,192),ceramica=support('vase','column',37,192),
             vaso_terra=support('earth','vase',39.4,288))
    fit['viti']=round(10*(9.57*math.cos(math.pi/128)-max(p.xy.length for k in group
                    if k.startswith('screw') for p in group[k])),4)
    fit['filetti']=round(10*min(min(62.67-p.z,p.z-61.17) for k in group
                    if k.startswith('inlay') for p in group[k]),4)
    fit['granuli']=round(10*(19.05*math.cos(math.pi/288)-max(p.xy.length for k in group
                    if k.startswith('grit') for p in group[k])),4)
    # Posa di VoxFoyer, assi Blender. Inviluppo prudenziale delle doghe con filetto.
    rot=Matrix.Rotation(math.radians(35),3,'Z')
    xyz=[rot@p for p in pts]
    lo=list(map(min,zip(*xyz)))
    hi=list(map(max,zip(*xyz)))
    margins={'doghe':309-5.15-.245-261-hi[1],'divano':178-111.4+lo[0],
             'applique':54-22+min(p.x for p in xyz if p.z>=100),
             'imbotte':81-11-hi[0],'seminato':261+lo[1]-149.08}
    # L'applique si trova anche dietro la pianta. Usare l'asse migliore per la separazione.
    margins['applique']=max(margins['applique'],298.875-261-max(p.y for p in xyz if p.z>=100))
    # Sostituzione dell'estremo dell'applique con il piano diagonale fra i due ingombri.
    margins['applique']=max(margins['applique'],
            (32+37.875-max(p.y-p.x for p in xyz))/math.sqrt(2))
    return dict(vertici_a_terra=len(floor),quota_cm=lo[2],
            altezza_cm=round(hi[2],4),margini_mm=fit,
            ambiente_cm={k:round(v,4) for k,v in margins.items()})


def audit(obj,tags,label):
    checks['audit'].__globals__['OUT']=OUT
    stats=checks['audit'](obj,tags,label)
    target=OUT/(label+'.json')
    parts=json.loads(target.read_text(encoding="utf-8"))['parti']
    actual={tuple(sorted((parts[a]['gruppo'],parts[b]['gruppo']))) for a,b in stats.pop('interferenze')}
    expected={tuple(sorted((k,parent_of(k)))) for k in stats['gruppi'] if parent_of(k)}
    assert all(n==1 for n in stats['gruppi'].values())
    stats.update(mancanti=sorted(expected-actual),inattesi=sorted(actual-expected),
        contatti=len(actual),conteggi=Counter(re.match('[a-z]+',tag)[0] for tag in stats.pop('gruppi')),
        **distances(obj.data,tags))
    target.write_text(json.dumps(dict(riepilogo=stats,parti=parts),indent=1),encoding='utf-8')
    assert not any(stats[k] for k in ('isolati','invertiti','ripiegati','bordi_errati','degeneri',
                                     'mancanti','inattesi')),str(stats)[:1100]
    assert stats['pattini']==1 and stats['vertici_a_terra']==288 and stats['quota_cm']==0
    assert min(stats['margini_mm'].values())>0 and min(stats['ambiente_cm'].values())>0, stats
    return stats


def verify(name):
    old=bpy.context.window.scene
    try:
        s=bpy.data.scenes[name]
        bpy.context.window.scene=s
        obj=next(o for o in s.objects if o.name.startswith(NAME))
        source=audit(obj,labels(obj),'sorgente')
        # Il banco usa lo stesso contratto con due UCX. Isolare i nomi del nostro FBX.
        trip=runpy.run_path(str(HERE/'Ingresso/controllo_banco.py'))['roundtrip']
        trip.__globals__.update(OUT=OUT,NAME=NAME,audit=audit)
        result=trip(s,obj)
        check=bpy.data.scenes[result['scena']]
        check.name='087 · Ritorno FBX'
        result.update(scena=check.name,sorgente=source)
        assert result['esito']==source
        (OUT/'esportazione.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        return result
    finally:
        bpy.context.window.scene=old


def verify_uv(name):
    """Confronta tutti gli abbinamenti fra vertici, materiali e UV senza duplicati."""
    import numpy as np
    def corners(scene):
        obj=next(o for o in bpy.data.scenes[scene].objects if o.name.startswith(NAME))
        mesh=obj.data
        count=len(mesh.loops)
        coords=np.empty(2*count,dtype=np.float32)
        indices=np.empty(count,dtype=np.int32)
        slots=np.empty(len(mesh.polygons),dtype=np.int32)
        sizes=np.empty_like(slots)
        mesh.loops.foreach_get("vertex_index",indices)
        mesh.uv_layers.active.data.foreach_get("uv",coords)
        mesh.polygons.foreach_get("material_index",slots)
        mesh.polygons.foreach_get("loop_total",sizes)
        assert np.all(np.isfinite(coords))
        raw=np.column_stack((indices,np.repeat(slots,sizes),coords.view(np.int32).reshape(-1,2)))
        return np.unique(raw,axis=0)
    check=json.loads((OUT/'esportazione.json').read_text(encoding="utf-8"))
    a,b=corners(name),corners(check['scena'])
    assert np.array_equal(a,b),(len(a),len(b))
    result=dict(abbinamenti=len(a),differenti=0)
    (OUT/'uv.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def seating(mesh,tags):
    """Profondità lato interno e rilievo lato esterno ai vertici di ogni innesto."""
    from mathutils.bvhtree import BVHTree
    points=defaultdict(list)
    indices={}
    for v,tag in zip(mesh.vertices,tags):
        indices[v.index]=len(points[tag])
        points[tag].append(v.co*1000)
    families=('blade','fold','scale','hair','grit','inlay','rachis','bud')
    parent_tags={parent_of(k) for k in points if k.startswith(families)}
    polygons=defaultdict(list)
    for t in mesh.loop_triangles:
        a,b,c=t.vertices
        tag=tags[a]
        if tag in parent_tags:
            polygons[tag].append((indices[a],indices[b],indices[c]))
    trees={key:BVHTree.FromPolygons(points[key],polygons[key],all_triangles=True) for key in parent_tags}
    def signed(tree,p):
        q,n,i,d=tree.find_nearest(p)
        return d if (p-q).dot(n)>0 else -d
    minima=defaultdict(list)
    for name,vertices in points.items():
        if not name.startswith(families):
            continue
        tree=trees[parent_of(name)]
        sampled=[signed(tree,p) for p in vertices]
        minima[re.match('[a-z]+',name)[0]].append((-min(sampled),max(sampled),name))
    return {k:dict(n=len(v),presa_min_mm=round(min(x for x,y,z in v),4),
                   rilievo_min_mm=round(min(y for x,y,z in v),4),
                   presa_min_id=min(v)[2]) for k,v in sorted(minima.items())}


def verify_seats(name):
    old=bpy.context.window.scene
    try:
        summary=json.loads((OUT/'esportazione.json').read_text(encoding="utf-8"))
        def mesh(scene):
            bpy.context.window.scene=bpy.data.scenes[scene]
            return next(o for o in bpy.context.window.scene.objects if o.name.startswith(NAME))
        src=mesh(name)
        tags=labels(src)
        source=seating(src.data,tags)
        copied=seating(mesh(summary['scena']).data,tags)
        record=dict(sorgente=source,ritorno=copied)
        (OUT/'prese.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
        # Il ritorno triangola anche i quad non piani. Confrontare le profondità
        # entro i due micron del controllo di contatto, inclusi i minimi a pari merito.
        assert source.keys()==copied.keys()
        for family,src in source.items():
            dst=copied[family]
            assert src['n']==dst['n']
            for field in ('presa_min_mm','rilievo_min_mm'):
                assert min(src[field],dst[field])>.25,(family,field,src,dst)
                assert abs(src[field]-dst[field])<=.002,(family,field,src,dst)
        return copied
    finally:
        bpy.context.window.scene=old
