"""102 · Prima inventario numerato e totali. Una voce per sessione, fotografie e brief
prima di modellare. Sempre Blender via MCP, anche per le varianti. Ogni parte da
primo piano. UE e partita solo a foyer finito e su richiesta esplicita.
Verifica su sorgente e FBX delle impronte, delle asole nel vetro e della posa.
"""
import bpy
import runpy
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/102'
ROOM=runpy.run_path(str(HERE/'controllo_quinte.py'))
CHECK=ROOM['CHECK']
CHECK['audit'].__globals__['OUT']=OUT
EPS=.00023


def mount(key):
    # Il pannello è spostato di 38 cm lungo l'asse della sala.
    return (2,1.1,(-394,318),(-310,310))


def fixtures(ob,label):
    """Le scatole per ciascuna parte delle quinte sono ricavate dalla mesh corrispondente."""
    model=ob.data
    xyz=np.array([v.co[:] for v in model.vertices])*100
    xyz+=np.array((38.,0.,315.))
    lo,hi=xyz.min(0),xyz.max(0)
    assert np.abs(hi-np.array((208,122.5,316.1))).max()<EPS
    assert np.abs(lo[:2]-np.array((-132,-122.5))).max()<EPS and lo[2]>=296.5
    def gap(a,b):
        return round(float(np.maximum(a-hi,lo-b).max()),4)
    clear={}
    for key,c,w in ROOM['obstacles']():
        if key=='nuvola':
            continue
        a=np.array(c)-np.array(w)/2
        b=np.array(c)+np.array(w)/2
        dist=gap(a,b)
        assert dist>EPS or key=='cielo' and abs(dist)<EPS,(key,dist)
        clear[key]=dist
    group=OUT.parent/'100'
    names=json.loads((group/'set.json').read_text(encoding='utf-8'))
    sc=bpy.data.scenes[names[int(label=='ritorno')]]
    wall=next(o for o in sc.objects if o.name.startswith('SM_Quinte'))
    points=np.array([v.co[:] for v in wall.data.vertices])*100
    start=0
    limits={}
    for key,n,_ in json.loads((group/'parti.json').read_text(encoding='utf-8')):
        verts=points[start:n]
        g=gap(verts.min(0),verts.max(0))
        assert g>EPS,(key,g)
        limits[key]=g
        start=n
    assert len(points)==start
    islands={f'raft.{s}.{i}':min(v for k,v in limits.items() if k.startswith(f'raft.{s}.{i}.'))
             for s in (-1,1) for i in range(2)}
    assert len(islands)==4 and min(islands.values())>=20.5-EPS
    (OUT/(label+'-sala.json')).write_text(json.dumps(dict(mappa_cm=clear,quinte_cm=limits),indent=1))
    return dict(ingombri=len(clear),quinte=len(limits),isole_cm=islands,
                altezza_cm=round(float(lo[2]),4),soffitto_cm=round(float(hi[2]),4))


def joints(ob,spans):
    """La traversa entra nell'asola senza sfiorarne le pareti o il bisello."""
    points=np.array([v.co[:] for v in ob.data.vertices])*100
    parts={}
    start=0
    for key,n,_ in spans:
        parts[key]=points[start:n]
        start=n
    glass=parts['diffuser']
    # Le due asole sono rettangoli a raggi costanti. Il centro dei raggi della
    # traversa resta appena entro il rettangolo dei centri del taglio.
    margin=[]
    clearance=[]
    for s in (-1,1):
        rail=parts['rail.'+str(s)]
        near=glass[np.abs(glass[:,1]+26*s)<3.2]
        assert len(near)==6*4*9
        # Distanza dal rettangolo dei centri delle curve dell'asola.
        def radius(points):
            d=np.abs(points[:,:2]-[0,-26*s])-[117.12,.59]
            return np.linalg.norm(np.maximum(d,0.),axis=1)
        # Apotema del raccordo a 8 intervalli per quadrante.
        r=radius(near).min()*np.cos(np.pi/32)
        margin.append(r-radius(rail).max())
        for i in range(-9,10):
            pad=parts[f'bar.{i}.pad.{s}']
            screw=parts[f'bar.{i}.screw.{s}.base']
            bar=parts[f'bar.{i}']
            assert np.max(np.abs(pad[:,:2].mean(0)-screw[:,:2].mean(0)))<EPS
            clearance.append(glass[:,2].min()-bar[:,2].max())
    assert min(margin)>.18 and min(clearance)>.58
    # Un solo UV per vertice di doga. La vena deve proseguire anche
    # nei punti in cui la normale passa dalla faccia al bordo corto.
    uv=ob.data.uv_layers.active.data
    indices=set()
    start=0
    bars=0
    for key,n,_ in spans:
        if key.startswith('bar.') and key.count('.')==1:
            bars+=1
            indices.update(range(start,n))
        start=n
    coords={}
    for loop in ob.data.loops:
        i=loop.vertex_index
        if i not in indices:
            continue
        pair=tuple(uv[loop.index].uv)
        assert coords.setdefault(i,pair)==pair,(i,pair)
    assert bars==19 and indices==set(coords)
    return dict(doghe_continue=bars,vertici_doghe=len(coords),
                gioco_asola_mm=round(float(min(margin))*10,4),
                doghe_vetro_mm=round(float(min(clearance))*10,4),boccole=len(clearance))


def audit(ob,spans,label):
    stats=CHECK['audit'](ob,spans,label)
    target=OUT/(label+'.json')
    details=json.loads(target.read_text(encoding='utf-8'))
    parts=details['parti']
    inspect=ROOM['seats']
    inspect.__globals__.update(OUT=OUT,mount=mount)
    roots,contacts,errors=inspect(ob.data,spans,label)
    connected={i for i,p in enumerate(parts) if p['gruppo'] in roots}
    todo=list(connected)
    while todo:
        for index in parts[todo.pop()]['contatti']:
            if index not in connected:
                connected.add(index)
                todo.append(index)
    stats.update(appoggi_cm2=roots,ancoraggi=len(roots),collegati=len(connected),
                 isolati=[p['gruppo'] for i,p in enumerate(parts) if i not in connected],
                 appoggi_verificati=len(contacts),sporgenze=errors,
                 errore_impronte_mm=max(c['errore_mm'] for c in contacts))
    stats['posa']=fixtures(ob,label)
    stats['innesti']=joints(ob,spans)
    details['riepilogo']=stats
    target.write_text(json.dumps(details,indent=1),encoding='utf-8')
    return stats


def verify(stats):
    for k in ('isolati','invertiti','ripiegati','mancanti','inattesi','incastri',
              'bordi_errati','degeneri','sporgenze'):
        assert not stats[k],(k,stats[k])
    assert stats['ancoraggi']==9 and stats['contatti']==stats['appoggi_verificati']


def roundtrip(scene):
    return CHECK['QA']['roundtrip'](scene,'SM_NuvolaIngresso',OUT,audit,verify)
