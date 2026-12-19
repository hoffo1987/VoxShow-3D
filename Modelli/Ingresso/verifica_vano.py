"""096 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Verifica in più sul vano. Coordinate Blender in centimetri rispetto alla soglia.
"""
from pathlib import Path
import math
import json
import numpy as np


OUT=Path(__file__).resolve().parents[2]/'Saved/096'


def coords(obj):
    return np.array([v.co[:] for v in obj.data.vertices],dtype=np.float64)*100.


def envelope(leaf):
    """Massimo analitico della proiezione verso il centro, per qualunque apertura fra 0 e 90°."""
    x,y,z=coords(leaf).T
    t=np.arctan2(-y,x)
    interior=(t>=0)&(t<=math.pi*.5)
    peak=np.where(interior,np.hypot(x,y),np.maximum(x,-y))
    index=peak.argmax()
    clear=2*(102.18-peak[index])
    angle=math.degrees(t[index]) if interior[index] else (0 if x[index]>-y[index] else 90)
    assert clear>0
    return dict(mezzeria_minima_mm=round(clear*10,5),angolo_gradi=round(angle,6),
                luce_90_cm=round(2*(102.18+min(y)),5),
                quota_minima_cm=round(min(z),5),quota_massima_cm=round(max(z),5))


def fit(obj,leaf):
    """Foyer, allineamento al grezzo e ai rivestimenti del vestibolo di VoxFoyer.cpp."""
    readings=envelope(leaf)
    xyz=coords(obj)
    x,y,z=xyz.T
    # Due spalle grezze, architrave, legno di rivestimento, listelli, pedana e cielo opalino.
    bodies=[('architrave',(-211,4.55,222),(211,24.55,320)),
            ('rivestimento',(-210.5,24.05,222),(210.5,27.05,308)),
            ('filetto',(-210.5,26.85,224.8),(210.5,28.25,227.2)),
            ('fascia',(-210.5,26.85,232.35),(210.5,28.25,233.65)),
            ('pedana',(-121,50.05,.005),(121,207.05,.235)),
            ('diffusore',(-139,52.55,307.5),(139,208.55,310.5))]
    for s in (-1,1):
        for label,x1,x2,y1,y2 in [('spalla',104,211,4.55,24.55),
                    ('pannello',104,210,24.05,27.05),('listello',107.8,110.2,26.85,28.25)]:
            p,q=sorted((x1*s,x2*s))
            bodies.append((label+str(s),(p,y1,0),(q,y2,222)))
    # Separazione per le scatole di ogni pezzo. Un contatto di piano è ammesso.
    start=0
    collisions=[]
    touches={}
    for name,end,_ in json.loads((OUT/'parti.json').read_text(encoding="utf-8")):
        v=xyz[start:end]
        start=end
        lo=v.min(axis=0)
        hi=v.max(axis=0)
        for label,a,b in bodies:
            depth=min(np.minimum(hi,b)-np.maximum(lo,a))
            if depth>.0001:
                collisions.append((name,label,round(float(depth*10),5)))
            elif abs(depth)<=.0001:
                touches.setdefault(label,[]).append(name)
    assert len(x)==start
    # Da Back+4,55 verso Entry, la pedana comincia a Y 50,05 e la prima costa a 55,30.
    threshold=xyz[(np.abs(x)<102.456)&(z<.5)]
    readings.update(pedana_mm=round(10*(50.05-threshold[:,1].max()),4),
        primo_listello_mm=round(10*(55.3-threshold[:,1].max()),4),
        soglia_mm=round(10*(readings['quota_minima_cm']-threshold[:,2].max()),4),
        distanza_da_pedana_mm=round(10*(readings['quota_minima_cm']-.38),4),
        contatti_riferimenti=touches,da_esaminare=collisions)
    return readings


def inlays(source,fbx):
    import runpy
    check=runpy.run_path(str(Path(__file__).with_name('controllo_caffe.py')))['check_outline']
    spans=json.loads((OUT/'parti.json').read_text(encoding="utf-8"))
    def accepts(key,parent):
        return (parent.endswith(('.locket.enamel','.fan')) or
                (key.startswith('logo.') and key.endswith('.face')) or key=='logo.jewel')
    values=[]
    for ob,label in ((source,'sorgente'),(fbx,'ritorno')):
        ob.data.calc_loop_triangles()
        values.append(check(ob.data,spans,label+'-inserti',accepts,OUT,scale=1.0))
    assert values[0]==values[1]
    return values[0]

def verify(source,fbx,leaf):
    data=[fit(ob,leaf) for ob in (source,fbx)]
    assert data[0]==data[1]
    result=data[1]
    margins=inlays(source,fbx)
    assert len(margins)==102 and min(margins.values())>0
    result.update(inserti=len(margins),margine_inserti_mm=min(margins.values()))
    (OUT/'vano.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    assert not result['da_esaminare'],result['da_esaminare']
    assert min(result[k] for k in ('pedana_mm','soglia_mm','distanza_da_pedana_mm'))>0
    return result
