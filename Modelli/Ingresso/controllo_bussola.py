"""098 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Misure in centimetri, salvo indicazione diversa.
"""
import json
import runpy
from pathlib import Path
from collections import defaultdict
from mathutils.bvhtree import BVHTree
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/098'
CHECK=runpy.run_path(str(HERE/'controllo_telaio.py'))
CHECK['audit'].__globals__['OUT']=OUT


def audit(obj,spans,label):
    stats=CHECK['audit'](obj,spans,label)
    mesh=obj.data
    path=OUT/(label+'.json')
    details=json.loads(path.read_text())
    coords=np.array([v.co[:] for v in mesh.vertices])*100
    triangles=np.array([t.vertices[:] for t in mesh.loop_triangles])
    corners=coords[triangles]
    lo,hi=corners.min(axis=1),corners.max(axis=1)
    # Piani di posa del vestibolo, D = -Y verso la porta. Anche le fughe sono
    # limiti inferiori conservativi, misurati sull'intero ingombro.
    limits=stats['estremi_cm']
    assert np.allclose(limits,[[-200,-14.54,0],[200,.1,302]],atol=.0002)
    raw=np.cross(corners[:,1]-corners[:,0],corners[:,2]-corners[:,0])*.5
    rear=(abs(corners[:,:,1]-.1)<.0002).all(axis=1)
    stats['muro_cm2']=round(float(raw[rear,1].sum()),3)
    assert stats['muro_cm2']>8400
    width=max(-limits[0][0],limits[1][0])
    stats['fughe_cm']=dict(pareti=211-width,zoccoli=202.5-width,
                           pedana=round(47.5-.1+limits[0][1],4),
                           righe=round(52.75-.1+limits[0][1],4),
                           cielo=310-limits[1][2],plafoniera=307.5-limits[1][2])
    assert min(stats['fughe_cm'].values())>0

    # Le due superfici non devono mai ripiegarsi o cambiare verso.
    panel=((lo[:,0]>=-185.0002)&(hi[:,0]<=185.0002)&
           (lo[:,2]>=14.9998)&(hi[:,2]<=287.0002))
    names=[m.name.split(' · ')[-1].split('.')[0] for m in mesh.materials]
    materials=np.array([names[t.material_index] for t in mesh.loop_triangles])
    surfaces={}
    for s,side in ((1,'fronte'),(-1,'dorso')):
        take=panel&((corners[:,:,1].mean(axis=1)+9.60)*s<0)
        areas=-s*raw[take,1]
        assert min(areas)>0,(side,min(areas))
        assert abs(areas.sum()-370*272)<.1
        # Componenti per continuità del vetro, staccate le ali di piombo.
        parent={}
        def root(v):
            while parent[v]!=v:
                parent[v]=parent[parent[v]]
                v=parent[v]
            return v
        glass=take&(materials!='MI_Metallo')
        for a,b,c in triangles[glass]:
            for v in (a,b,c):
                parent.setdefault(v,v)
            parent[root(b)]=root(a)
            parent[root(c)]=root(a)
        panes=defaultdict(float)
        for t,area in zip(triangles[glass],-s*raw[glass,1]):
            panes[root(t[0])]+=area
        assert len(panes)==650,len(panes)
        surfaces[side]=dict(tessere=len(panes),vetro_cm2=round(sum(panes.values()),3),
                            piombo_cm2=round(areas.sum()-sum(panes.values()),3),
                            minima_cm2=round(min(panes.values()),4))
    stats['vetrata']=surfaces

    # L'impronta di ogni vite e di ogni anello si proietta sulla parte piana del supporto.
    parts={p['gruppo']:p['estremi'] for p in details['parti']}
    tags=[]
    for name,n,_ in spans:
        tags.extend([name]*(n-len(tags)))
    keys=np.array(tags)[triangles[:,0]]
    supports=defaultdict(list)
    for k,tri in enumerate(triangles):
        if abs(hi[k,1]-lo[k,1])<.0002 and abs(lo[k,1]-parts[keys[k]][0][1])<.0002:
            supports[keys[k]].append(tri.tolist())
    trees={}
    measured={}
    first=0
    for name,n,links in spans:
        for host in links:
            if host not in trees:
                all_faces=supports[host]
                subset=sorted({i for face in all_faces for i in face})
                local={v:j for j,v in enumerate(subset)}
                trees[host]=BVHTree.FromPolygons(coords[subset].tolist(),
                              [[local[j] for j in face] for face in all_faces],all_triangles=True)
            foot=coords[first:n]
            contact=foot[abs(foot[:,1]-parts[name][1][1])<.0002]
            error=max(trees[host].find_nearest(pt)[3] for pt in contact)
            assert error<.0004,(name,host,error)
            measured[name]=dict(supporto=host,vertici=len(contact),scarto_mm=round(error*10,6))
        first=n
    assert len(measured)==stats['contatti']
    stats['scarto_appoggi_mm']=max(k['scarto_mm'] for k in measured.values())
    details.update(riepilogo=stats,appoggi=measured)
    path.write_text(json.dumps(details,indent=1),encoding='utf-8')
    return stats


def verify(stats):
    for k in ('isolati','invertiti','ripiegati','mancanti','inattesi','incastri','bordi_errati','degeneri'):
        assert not stats[k],(k,stats[k])
    assert stats['appoggi_cm2']['frame']>4400


def roundtrip(scene):
    return CHECK['QA']['roundtrip'](scene,'SM_Bussola',OUT,audit,verify)
