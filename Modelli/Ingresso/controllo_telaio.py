"""096 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
"""
import json
from pathlib import Path
import runpy
import bmesh
from math import sin, cos, radians
from mathutils.bvhtree import BVHTree
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/108'
QA=runpy.run_path(str(HERE/'controllo_setto.py'))


def planar_fit(mesh,tags,k,l,bounds):
    """Asse comune, triangoli d'appoggio proiettati. SAT anche per due filetti incrociati."""
    a,b=bounds[k]
    c,d=bounds[l]
    sep=[min(f,h)-max(e,g) for e,f,g,h in zip(a,b,c,d)]
    axis=int(np.argmin(sep))
    if abs(sep[axis])>.0002:
        return False
    plane=min(b[axis],d[axis])
    axes=[i for i in range(3) if i!=axis]
    faces={k:[],l:[]}
    for t in mesh.loop_triangles:
        name=tags[t.vertices[0]]
        if name not in faces:
            continue
        v=[mesh.vertices[i].co*100 for i in t.vertices]
        if all(abs(p[axis]-plane)<.0002 for p in v):
            faces[name].append([(p[axes[0]],p[axes[1]]) for p in v])
    for tri in faces[k]:
        for other in faces[l]:
            ok=True
            for p in (tri,other):
                for i,(x,y) in enumerate(p):
                    u,v=p[i-1]
                    aa=[(u-x)*(g-y)-(v-y)*(f-x) for f,g in tri]
                    bb=[(u-x)*(g-y)-(v-y)*(f-x) for f,g in other]
                    if min(max(aa),max(bb))<=max(min(aa),min(bb)):
                        ok=False
                        break
                if not ok:
                    break
            if ok:
                return True
    return False


def audit(obj,spans,label):
    mesh=obj.data
    mesh.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bad=sum(not edge.is_contiguous for edge in bm.edges)
    bm.free()
    tags=[]
    expected=set()
    for key,n,links in spans:
        tags.extend([key]*(n-len(tags)))
        expected.update(tuple(sorted((key,p))) for p in links)
    stats,parts=QA['CHECKS']['contacts'](mesh,tags)
    assert len(spans)==len(parts)==len(set(tags))
    actual=set()
    crossings=[]
    for i,part in enumerate(parts):
        key=part['gruppo']
        lo,hi=part['estremi']
        for j in part['contatti']:
            if j<i:
                continue
            other=parts[j]['gruppo']
            actual.add(tuple(sorted((key,other))))
            a,b=parts[j]['estremi']
            if min(min(e,f)-max(g,h) for e,f,g,h in zip(hi,b,lo,a))>.0002:
                crossings.append((key,other))
    # Il BVH può non segnalare due facce lunghe e sottili che giacciono sullo stesso piano.
    bounds={p['gruppo']:p['estremi'] for p in parts}
    index={p['gruppo']:i for i,p in enumerate(parts)}
    # La battuta ha due sedi piane. Al loro incrocio il BVH può contare
    # anche il solo spigolo comune al pannello e al vecchio architrave.
    if 'inside.return' in bounds:
        seam=('inside.board','lintel')
        top,base=(bounds[k] for k in seam)
        assert np.allclose(top[0][1:],base[1][1:],atol=.0002,rtol=0)
        assert top[0][0]<base[0][0]<base[1][0]<top[1][0]
        # Le due pareti sono parallelepipedi. Richiedere i due segmenti
        # effettivi allo stesso Y,Z, anche se il BVH non vede il contatto.
        for key,(a,b) in zip(seam,(top,base)):
            xs=sorted(v.co.x*100 for v in mesh.vertices if tags[v.index]==key
                      and abs(v.co.y*100-top[0][1])<.0002 and abs(v.co.z*100-top[0][2])<.0002)
            assert len(xs)==2 and np.allclose(xs,[a[0],b[0]],atol=.0002,rtol=0)
        expected.add(seam)
        actual.add(seam)
    for k,l in expected-actual:
        if planar_fit(mesh,tags,k,l,bounds):
            actual.add((k,l))
            for u,v in ((k,l),(l,k)):
                parts[index[u]]['contatti'].append(index[v])
    connected={i for i,p in enumerate(parts) if p['estremi'][0][2]<.0002}
    pending=list(connected)
    while pending:
        for i in parts[pending.pop()]['contatti']:
            if i not in connected:
                connected.add(i)
                pending.append(i)
    stats['isolati']=sorted(set(range(len(parts)))-connected)
    stats['collegati']=len(connected)
    limits=[[round(func(v.co[i]*100 for v in mesh.vertices),5) for i in range(3)] for func in (min,max)]
    def names(group):
        return [parts[i]['gruppo'] for i in stats[group]]
    floor={}
    for tri in mesh.loop_triangles:
        if all(abs(mesh.vertices[k].co.z)<.000001 for k in tri.vertices):
            k=tags[tri.vertices[0]]
            floor[k]=floor.get(k,0)+tri.area*1e4
    summary=dict(volumi=len(parts),collegati=stats['collegati'],isolati=names('isolati'),
                 invertiti=names('invertiti'),ripiegati=names('ripiegati'),contatti=len(actual),
                 mancanti=sorted(expected-actual),inattesi=sorted(actual-expected),incastri=sorted(crossings),
                 bordi_errati=bad,degeneri=sum(t.area<1e-12 for t in mesh.loop_triangles),
                 vertici=len(tags),triangoli=len(mesh.loop_triangles),estremi_cm=limits,
                 appoggi_cm2={k:round(v,3) for k,v in floor.items()})
    (OUT/(label+'.json')).write_text(json.dumps(dict(riepilogo=summary,parti=parts),indent=1),encoding='utf-8')
    return summary


def fixture(mesh,tags,label):
    """Verifica di spalle, architrave, pedana e risvolti del vestibolo."""
    blocks=[]
    for sign in (-1,1):
        for x,y,z,w,depth,h in ((104,4.55,0,206,20,320),(104,24.55,0,107,2.5,222),
                                (107.8,27.05,0,2.4,1.2,222)):
            left,right=sorted((sign*x,sign*(x+w)))
            blocks.append(((left,y,z),(right,y+depth,z+h)))
    blocks.extend([((-104,4.55,222),(104,24.55,320)),
                   ((-211,24.55,310),(211,254.55,320)),
                   ((-121,50.05,0),(121,207.05,.38))])
    pts=np.asarray([v.co[:] for v in mesh.vertices])*100
    tris=np.asarray([t.vertices[:] for t in mesh.loop_triangles])
    corners=pts[tris]
    lo,hi=corners.min(axis=1),corners.max(axis=1)
    # Anche il parallelepipedo di ogni triangolo deve rimanere fuori.
    for a,b in blocks:
        bad=np.flatnonzero(((lo<np.array(b)-.0002)&(hi>np.array(a)+.0002)).all(axis=1))
        assert not len(bad),(a,b,{tags[tris[k][0]] for k in bad})
    # Area del dorso sul piano del muro.
    areas={}
    def clip(poly,axis,sign,value):
        keep=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            v=sign*p[axis]-value
            w=sign*q[axis]-value
            if v>=0:
                keep.append(p)
            if (v>=0)!=(w>=0):
                keep.append(p-v*(q-p)/(w-v))
        return keep
    for i,t in enumerate(mesh.loop_triangles):
        if not np.all(np.abs(corners[i,:,1]-4.55)<.0002):
            continue
        key=tags[tris[i][0]]
        if key in ('jamb.-1','jamb.1','head') and t.normal.y>.999:
            poly=list(corners[i])
            clipped=clip(poly,2,1,222) if key=='head' else clip(poly,0,int(key.split('.')[1]),104)
            if clipped:
                areas[key]=areas.get(key,0)+abs(sum(p[0]*q[2]-q[0]*p[2]
                                      for p,q in zip(clipped,clipped[1:]+clipped[:1])))*.5
    assert len(areas)==3
    return {k:round(v,3) for k,v in areas.items()}


def swing(frame,leaf,label,inc=.5):
    """I triangoli di entrambe le ante ruotano intorno ai due assi.
    Si riduce il BVH solo dopo aver verificato i limiti in Z e il raggio di azione.
    """
    def data(ob):
        m=ob.data
        m.calc_loop_triangles()
        return (np.array([v.co[:] for v in m.vertices])*100,
                np.array([t.vertices[:] for t in m.loop_triangles]))
    fixed,faces=data(frame)
    mobile,tris=data(leaf)
    foot,head=mobile[:,2].min(),mobile[:,2].max()
    # La pedana arriva a 0,38 nel vestibolo. Se ne controlla anche la quota.
    threshold=fixed[np.abs(fixed[:,0])<102.455,2][fixed[np.abs(fixed[:,0])<102.455,2]<1].max()
    assert foot>max(threshold,.38)+.20 and head<221.6-.32
    block=fixed[faces]
    near=(block[:,:,2].max(1)>=foot)&(block[:,:,2].min(1)<=head)
    inside=faces[near]
    zone=fixed[inside]
    assert np.abs(zone[:,:,0]).min()>100
    trees=[BVHTree.FromPolygons(fixed,inside,all_triangles=True)]
    # La muratura e i tre rivestimenti del vestibolo sono solidi separati.
    def box(lo,hi):
        points=[(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
        trees.append(BVHTree.FromPolygons(points,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]))
    for sign in (-1,1):
        for x,y,w,d in ((104,4.55,107,20),(104,24.55,107,2.5),(107.8,27.05,2.4,1.2)):
            ends=sorted((sign*x,sign*(x+w)))
            box((ends[0],y,0),(ends[1],y+d,222))
    # Massimo raggio nel cilindro dei cardini fino al fondo dell'imbotte.
    # A 90° l'ingombro verticale e la mezzeria sono comunque misurati su tutti i vertici.
    gap=1e6
    collision=[]
    passage=None
    for j in range(round(90/inc)+1):
        angle=j*inc
        c,s=cos(radians(angle)),sin(radians(angle))
        points=mobile@np.array([[c,s,0],[-s,c,0],[0,0,1.]])
        points[:,0]-=102.18
        points[:,1]+=6.1
        gap=min(gap,-2*points[:,0].max())
        if angle==90:
            passage=-2*points[:,0].max()
        # Scarto dei soli triangoli che restano interamente fuori dai due semispazi.
        a=points[tris]
        keep=(a[:,:,0].min(axis=1)<=-100)&(a[:,:,1].min(axis=1)<=28.25)
        indexes=tris[keep]
        mapped,rev=np.unique(indexes,return_inverse=True)
        for side in (-1,1):
            subset=points[mapped]*[side,1,1]
            tree=BVHTree.FromPolygons(subset,rev.reshape(-1,3),all_triangles=True)
            for i,barrier in enumerate(trees):
                hits=barrier.overlap(tree)
                if hits:
                    p=subset[rev.reshape(-1,3)[hits[0][1]][0]]
                    collision.append([side,angle,i,len(hits),p.tolist()])
    report=dict(pose_per_anta=1+int(90/inc),passo_gradi=inc,centro_mm=round(float(gap)*10,4),
                luce_aperta_cm=round(float(passage),3),traverso_mm=round((221.6-head)*10,4),
                soglia_mm=round((foot-threshold)*10,4),pedana_mm=round((foot-.38)*10,4),
                collisioni=collision)
    (OUT/(label+'-corsa.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


def verify(stats):
    for k in ('isolati','invertiti','ripiegati','mancanti','inattesi','incastri','bordi_errati','degeneri'):
        assert not stats[k],(k,stats[k])
    assert len(stats['appoggi_cm2'])==15


def roundtrip(scene):
    return QA['roundtrip'](scene,'SM_Portone',OUT,audit,verify)
