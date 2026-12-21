"""103 · Inventario e totali prima della costruzione. Una voce per sessione, fotografie e
brief prima di modellare. Sempre Blender MCP, anche per varianti, appoggi ed esportazione.
Qualità da primo piano per tutte le parti. UE e gioco a foyer finito e su richiesta esplicita.
Controlli sull’intera mesh e sull’FBX nelle due posizioni di VoxWings.
"""
import bpy
import json
import runpy
import numpy as np
from pathlib import Path

HERE=Path(__file__).resolve().parent
SAVED=HERE.parents[1]/'Saved'
OUT=SAVED/'103'
ROOM=runpy.run_path(str(HERE/'controllo_quinte.py'))
CHECK=ROOM['CHECK']
CHECK['audit'].__globals__['OUT']=OUT
POSE=runpy.run_path(str(HERE/'portale_quinte.py'))
PLACES={'ristoro':(664,460,320),'cinema':(664,-460,320)}
EPS=.00023


def mount(key):
    return 2,0,(-40,40),(-40,40)


def geometry(ob,spans):
    vertices=POSE['points'](ob.data,np.eye(4))*100
    parts={}
    start=0
    for name,end,_ in spans:
        parts[name]=vertices[start:end]
        start=end
    return vertices,parts


def joints(ob,spans):
    vertices,parts=geometry(ob,spans)
    assert np.isfinite(vertices).all()
    assert np.abs(vertices.min(0)-(-40,-40,-13)).max()<EPS
    assert np.abs(vertices.max(0)-(40,40,0)).max()<EPS
    # In assi locali la sagoma del coperchio è un quadrato a raggio 4,4.
    # L'apotema dei 16 intervalli per quadrante delimita il poligono reale.
    def inside(p,half,r,n):
        delta=np.maximum(0,np.abs(p)-(half-r))
        return r*np.cos(np.pi/(4*n))-np.linalg.norm(delta,axis=1).max()
    clear=[]
    washers=[]
    ribs=[]
    margins=[]
    for k in range(4):
        axis=1-k%2
        for j in (-1,0,1):
            key=f'port.{k}.{j}'
            border=parts[key+'.rim']
            limit=np.abs(border[:,axis]).max()
            assert abs(limit-39.82)<EPS
            clear.append(40-limit)
            glass=parts[key+'.lens']
            for side in (-1,1):
                base=parts[key+'.bolt.'+str(side)+'.washer']
                washers.append(35-np.abs(base[:,1-axis]).max())
            for i in range(-8,9):
                p=parts[key+'.flute.'+str(i)]
                ribs.append(limit-np.abs(p[:,axis]).max())
                foot=p[np.abs(np.abs(p[:,axis])-39.41)<EPS]
                assert len(foot)>0
                uv=foot[:,[1-axis,2]]-glass[:,[1-axis,2]].mean(0)
                margins.append(inside(uv,np.array((8.02,1.54))-.117,1.5-.117,12))
    assert min(clear)>.179 and min(washers)>.08 and min(ribs)>.145 and min(margins)>0
    for key,p in parts.items():
        if key not in ('cover','skirt'):
            assert inside(p[:,:2],40,4.4,16)>0,key
    return dict(oblo=len(clear),coste=len(ribs),rondelle=len(washers),
                ghiera_dal_bordo_mm=round(float(min(clear))*10,4),
                costa_sotto_ghiera_mm=round(float(min(ribs))*10,4),
                appoggio_costa_mm=round(float(min(margins))*10,4),
                rondella_dalla_curva_mm=round(float(min(washers))*10,4))


def installation(ob,spans,label):
    vertices,parts=geometry(ob,spans)
    # Piani fisici del bivio, cambio alla galleria e volta. Nessun segnaposto
    # "quadrato" nel gruppo di confronto perché sono le stesse due plafoniere.
    obstacles=[q for q in ROOM['obstacles']() if not q[0].startswith('quadrato ')]
    for s in (-1,1):
        obstacles.extend([(f'parete esterna {s}',(575,650*s,160),(418,20,320)),
                          (f'raccordo {s}',(809,460*s,318.8),(49.93,360,2.4)),
                          (f'inizio volta {s}',(835,460*s,310),(2,360,20))])
    data=json.loads((SAVED/'102/onda.json').read_text())
    scene=bpy.data.scenes[data['scena']]
    q=POSE['reference']('100','Quinte',int(label=='ritorno'))
    points=POSE['points'](q.data,np.eye(4))*100
    wall=[]
    start=0
    for name,end,_ in json.loads((SAVED/'100/parti.json').read_text()):
        p=points[start:end]
        wall.append((name,p.min(0),p.max(0)))
        start=end
    assert start==len(points)
    props={}
    for o in scene.objects:
        name=o.get('piece')
        if not name or name=='Quinte':
            continue
        p=POSE['points'](o.data,o.matrix_world)*100
        props[name]=(p.min(0),p.max(0))
    assert len(props)==20
    results={}
    boxes=[]
    for key,offset in PLACES.items():
        xyz=vertices+offset
        lo,hi=xyz.min(0),xyz.max(0)
        boxes.append((lo,hi))
        assert lo[2]>=307-EPS and abs(hi[2]-320)<EPS
        def gap(a,b):
            return round(float(np.maximum(a-hi,lo-b).max()),4)
        checks={}
        for name,center,size in obstacles:
            delta=np.array(size)*.5
            checks[name]=gap(center-delta,center+delta)
        distances={name:gap(a,b) for name,a,b in wall}
        others={name:gap(a,b) for name,(a,b) in props.items()}
        others['Quinte']=min(distances.values())
        assert len(others)==21 and min(others.values())>0 and min(checks.values())>0
        # Intradosso reale del blocco Cielo Bivio, centrato sul setto.
        limits=[lo[0]-366,784-hi[0],640-max(abs(lo[1]),abs(hi[1]))]
        assert np.allclose(limits,(258.,80.,140.),atol=EPS)
        seats={}
        for name,p in parts.items():
            pos=p+offset
            if name.endswith('.ceiling'):
                bearing=pos[np.abs(pos[:,2]-320)<EPS]
                assert len(bearing)>3 and np.ptp(bearing[:,2])<EPS
                reserve=np.min((bearing[:,0].min()-366,784-bearing[:,0].max(),
                                640-np.abs(bearing[:,1]).max()))
                assert reserve>0
                seats[name]=dict(quota_cm=round(float(bearing[0,2]),4),
                                 riserva_cm=round(float(reserve),4),vertici=len(bearing))
            else:
                assert pos[:,2].max()<320-EPS
        assert len(seats)==5
        results[key]=dict(centro_cm=offset,appoggi=seats,margini_cm=np.round(limits,4).tolist(),
                          mappa_cm=checks,istanze_cm=others,quinte_cm=distances)
    space=round(float(boxes[0][0][1]-boxes[1][1][1]),4)
    assert space==840
    (OUT/(label+'-pose.json')).write_text(json.dumps(results,indent=1),encoding='utf-8')
    return {k:dict(appoggi=len(v['appoggi']),margini_cm=v['margini_cm'],
                   mappa=len(v['mappa_cm']),istanze=len(v['istanze_cm']),
                   quinte_cm=v['istanze_cm']['Quinte'],copie_cm=space,
                   raccordo_cm=v['mappa_cm']['raccordo '+('1' if k=='ristoro' else '-1')])
            for k,v in results.items()}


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
    stats['posa']=installation(ob,spans,label)
    stats['innesti']=joints(ob,spans)
    details['riepilogo']=stats
    target.write_text(json.dumps(details,indent=1),encoding='utf-8')
    return stats


def verify(stats):
    for k in ('isolati','invertiti','ripiegati','mancanti','inattesi','incastri',
              'bordi_errati','degeneri','sporgenze'):
        assert not stats[k],(k,stats[k])
    assert stats['ancoraggi']==5 and stats['contatti']==stats['appoggi_verificati']


def roundtrip(scene):
    return CHECK['QA']['roundtrip'](scene,'SM_Plafone',OUT,audit,verify)
