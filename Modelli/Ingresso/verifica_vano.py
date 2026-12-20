"""096 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Verifica in più sul vano. Coordinate Blender in centimetri rispetto alla soglia.
"""
from pathlib import Path
import math
import json
import numpy as np


OUT=Path(__file__).resolve().parents[2]/'Saved/108'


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
            ('soffitto',(-310,-707.45,316.1),(310,4.55,319.9)),
            ('cielo',(-211,24.55,310),(211,254.55,320)),
            ('pedana',(-121,50.05,.005),(121,207.05,.235)),
            ('diffusore',(-139,52.55,307.5),(139,208.55,310))]
    for s in (-1,1):
        for label,x1,x2,y1,y2,z1,z2 in (
                ('parete',310,330,-707.45,4.55,0,320),('spalla alta',211,310,4.55,24.55,222,320),
                ('doghe',177,303,-1.64,4.55,15,296),('risvolto',303.06,310,-105.95,-2.95,15,301),
                ('isola',143,275,-343.45,-33.45,297.7,316.1),('fianco',204.07,211,30.55,240.55,16.6,308.6),
                ('luce',292.9,294,-701.45,-12.45,303.32,304.68),
                ('noce',294,310,-702.55,-11.35,302,316),
                ('gola',292.2,295.8,-701.45,-12.45,297,299),
                ('supporto',294,295.8,-702.55,-11.35,299,302)):
            p,q=sorted((x1*s,x2*s))
            bodies.append((label+str(s),(p,y1,z1),(q,y2,z2)))
        for label,x1,x2,y1,y2 in [('spalla',104,310,4.55,24.55),
                    ('pannello',104,211,24.55,27.05),('listello',107.8,110.2,27.05,28.25)]:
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

def fittings(obj):
    """Sedi superiori, contatti col muro e coincidenza dei profili di sala."""
    import runpy
    distance=runpy.run_path(str(Path(__file__).with_name('controllo_imbotte.py')))['distance']
    spans=json.loads((OUT/'parti.json').read_text(encoding='utf-8'))
    xyz=coords(obj)
    mesh=obj.data
    mesh.calc_loop_triangles()
    faces=np.array([t.vertices[:] for t in mesh.loop_triangles])
    eps=.00023
    parts={}
    start=0
    for name,end,_ in spans:
        parts[name]=slice(start,end)
        start=end
    seats={}
    def contact(child,parent,axis,sign):
        part=xyz[parts[child]]
        plane=(part[:,axis]*sign).max()
        footprint=part[abs(part[:,axis]*sign-plane)<eps]
        ref=parts[parent]
        patch=xyz[faces[(faces[:,0]>=ref.start)&(faces[:,0]<ref.stop)]]
        flat=patch[(abs(patch[:,:,axis]*sign-plane)<eps).all(axis=1)]
        assert len(flat)>0,(child,parent,plane)
        err=distance(footprint,flat,axis)
        assert err<eps,(child,parent,err)
        seats[child+'/'+parent]=round(10*err,6)
    for name,_,parents in spans:
        if not name.startswith(('inside.','crown.')):
            continue
        if name=='crown.beam':
            contact('head.cornice.cap',name,2,1)
        elif name.startswith('crown.seat.'):
            contact(name,'crown.beam',2,1)
        elif name.startswith('crown.step.'):
            contact(name,'crown.beam',2,1)
            contact(name,parents[1],1,1)
        elif name=='inside.board':
            contact('inside.return',name,2,1)
        else:
            parent,=parents
            contact(name,parent,1,-1 if name.startswith('inside.') else 1)
    for part,wall,ceiling,w in (('crown.beam',4.55,316.1,310),('inside.board',24.55,310,211)):
        pts=xyz[parts[part]]
        assert sum(abs(pts[:,1]-wall)<eps)==4
        assert sum(abs(pts[:,2]-ceiling)<eps)==4
        assert abs(pts[:,0].min()+w)<eps and abs(pts[:,0].max()-w)<eps
    for s in (-1,1):
        for part,x,lo,hi in (('crown.opal',294,303.32,304.68),('crown.lip.'+str(s),295.8,297,299)):
            p=xyz[parts[part]]
            edge=p[(abs(p[:,0]-s*x)<eps)&(abs(p[:,1]+12.45)<eps)]
            assert len(edge)==2 and np.allclose(sorted(edge[:,2]),[lo,hi],atol=eps,rtol=0)
    return seats


def verify(source,fbx,leaf):
    seats=[fittings(ob) for ob in (source,fbx)]
    assert seats[0]==seats[1]
    (OUT/'sedi.json').write_text(json.dumps(seats[0],indent=2),encoding='utf-8')
    data=[fit(ob,leaf) for ob in (source,fbx)]
    assert data[0]==data[1]
    result=data[1]
    margins=inlays(source,fbx)
    assert len(margins)==102 and min(margins.values())>0
    result.update(inserti=len(margins),margine_inserti_mm=min(margins.values()))
    (OUT/'vano.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    assert not result['da_esaminare'],result['da_esaminare']
    touches=result['contatti_riferimenti']
    assert touches['soffitto']==['crown.beam'] and touches['cielo']==['inside.board']
    for side in ('-1','1'):
        assert 'crown.beam' in touches['noce'+side]
        assert 'crown.step.'+side in touches['supporto'+side]
        assert touches['gola'+side]==['crown.lip.'+side]
        assert touches['luce'+side]==['crown.opal']
    assert min(result[k] for k in ('pedana_mm','soglia_mm','distanza_da_pedana_mm'))>0
    return result
