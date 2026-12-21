"""094 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
"""
from pathlib import Path
from collections import defaultdict
import runpy
import json
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/094'
QA=runpy.run_path(str(HERE/'controllo_setto.py'))


def check_outline(mesh,spans,label,accepted=None,folder=OUT,scale=.571):
    """I bordi esterni e i bordi dei fori contano allo stesso modo.
    Per ogni applicazione proiettare tutti i vertici e le mezzerie degli spigoli.
    """
    lookup={}
    tags=[]
    links={}
    if accepted is None:
        def accepted(key,parent):
            return (parent in ('cup.face','saucer.face','belly','espresso')
                    or key.endswith('.enamel'))
    for key,end,parents in spans:
        lookup[key]=(len(tags),end)
        tags.extend([key]*(end-len(tags)))
        if len(parents)==1 and accepted(key,parents[0]):
            links[key]=parents[0]
    borders=defaultdict(set)
    edges=defaultdict(set)
    for tri in mesh.loop_triangles:
        i,j,k=tri.vertices
        key=tags[i]
        pairs={tuple(sorted(pair)) for pair in ((i,j),(j,k),(k,i))}
        if key in links:
            edges[key].update(pairs)
        if key in links.values() and tri.normal.y<-.999999:
            borders[key].symmetric_difference_update(pairs)
    verts=np.asarray([v.co[:] for v in mesh.vertices])[:,[0,2]]*100
    def measure(points,path):
        v,w=verts[np.asarray(list(path))].transpose((1,0,2))
        d=w-v
        h=np.sum(d*d,axis=1)
        assert np.all(h>0)
        low=1e6
        for start in range(0,len(points),120):
            pos=points[start:start+120,None,:]-v
            t=np.clip(np.sum(pos*d,axis=2)/h,0,1)
            dist=np.min(np.linalg.norm(pos-t[:,:,None]*d,axis=2),axis=1)
            # Test di parità, compreso il foro interno del manico.
            x,y=pos.transpose(2,0,1)
            cross=(y>=0)!=(y>=d[:,1])
            right=(x*d[:,1]-y*d[:,0])*d[:,1]<0
            inside=np.sum(cross & right,axis=1)%2
            low=min(low,np.min(dist*(2*inside-1)))
        return round(float(low)*(10*scale),4)
    margins={}
    for key,parent in links.items():
        first,end=lookup[key]
        mid=verts[np.asarray(list(edges[key]))].mean(axis=1)
        margins[key]=measure(np.concatenate((verts[first:end],mid)),borders[parent])
    (folder/(label+'-bordi.json')).write_text(json.dumps(margins,indent=2),encoding='utf-8')
    return margins


def audit(obj,spans,label):
    result=QA['inspect'](obj,spans,label,OUT,.571,.19/.571,-169,166)
    margins=check_outline(obj.data,spans,label)
    result['riporti']=len(margins)
    result['margine_riporti_mm']=min(margins.values())
    result['sporgenze']=[key for key,v in margins.items() if v<=0]
    limits=result['limiti_setto_cm']
    assert limits[0]<-221 and limits[1]<-116
    i=next(i for i,row in enumerate(spans) if row[0]=='arrow.brass')
    tip=min((mesh_v.co.x,mesh_v.co.z) for mesh_v in
            list(obj.data.vertices)[spans[i-1][1]:spans[i][1]])
    assert abs(tip[0]+.92)<.00001 and abs(tip[1])<.00001,tip
    path=OUT/(label+'.json')
    data=json.loads(path.read_text(encoding="utf-8"))
    data['riepilogo']=result
    path.write_text(json.dumps(data,indent=1),encoding='utf-8')
    return result


def verify(stats):
    QA['verify'](stats)
    assert stats['sporgenza_cm']<=3.5
    assert stats['attacchi']==15
    assert not stats['sporgenze'],stats['sporgenze']


def roundtrip(scene):
    return QA['roundtrip'](scene,'SM_Caffe',OUT,audit,verify)
