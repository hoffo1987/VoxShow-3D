"""099 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Impronte e ingombri dell'imbotte. Riferimenti esterni in cm da VoxFoyer.cpp.
"""
import json
from pathlib import Path
import runpy
import numpy as np


HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/107'
QA=runpy.run_path(str(HERE/'controllo_telaio.py'))
QA['audit'].__globals__['OUT']=OUT
EPS=.00023


def fixture(p,tri):
    """I triangoli e i corpi fissi sono separati da almeno un piano su X, Y o Z."""
    boxes=[('architrave',(-260,-10,266),(260,10,320)),
           ('controsoffitto',(-310,-722,316.1),(310,-10,319.9)),
           ('cielo',(-640,-722,320),(640,418,330)),
           ('soglia',(-248,-2,0),(248,2,.2))]
    for s in (-1,1):
        for label,x1,x2,y1,y2,b,t in (
            ('spalla',260,640,-10,10,0,320),('rovere',268.5,310,-12.5,-10,0,273),
            ('bordo',283.9,286.1,-13.75,-12.5,12.5,273),
            ('ritorno',295.2,298.8,-15.25,-12.5,12.5,273),
            ('insegna',331.5,578.5,10,13,84.5,237.5),
            ('parete',310,330,-722,-10,0,320),
            ('cornice',294,310,-722,-14.9,302,316),
            ('luce',292.9,294,-722,-16,303.32,304.68),
            ('modanatura',292.2,295.8,-722,-16,297,299),
            ('sostegno',294,295.8,-722,-14.9,299,302),
            ('zoccolo',268.5,640,10,12.8,0,12),
            ('filetto',268.5,640,12.8,13.5,10.7,11.7),
            ('doghe',303,310,-105,-17,15,301),
            ('isola',143,275,-360,-50,297.7,316.1),
            ('retro',281.4,330.6,10,17,13.5,300.5)):
            lo,hi=sorted((x1*s,x2*s))
            boxes.append((f'{label}.{s}',(lo,y1,b),(hi,y2,t)))
    pts=p[tri]
    low,high=pts.min(1),pts.max(1)
    for tag,a,b in boxes:
        hits=((low<np.array(b)-EPS)&(high>np.array(a)+EPS)).all(1)
        assert not hits.any(),(tag,np.flatnonzero(hits)[:5].tolist())
    left=p[(p[:,0]<0)&(p[:,2]<215)]
    right=p[(p[:,0]>0)&(p[:,2]<215)]
    clear=right[:,0].min()-left[:,0].max()
    head=p[abs(p[:,0])<=211.001,2].min()
    assert abs(clear-498)<EPS and abs(head-253)<EPS
    assert np.abs(p[:,1]).max()<16+EPS and abs(p[:,2].max()-320)<EPS
    assert abs(p[p[:,1]<0,2].max()-316.1)<EPS
    assert abs(np.abs(p[:,0]).max()-310)<EPS
    jamb=np.abs(p[p[:,2]<273-EPS,0]).max()
    assert abs(jamb-268.37)<EPS
    assert abs(p[:,2].min())<EPS
    return dict(vano_cm=round(clear,3),altezza_cm=round(head,3),
                pannelli_mm=round(10*(268.5-jamb),3),
                soglia_mm=round(10*(right[:,0].min()-248),3),
                esterni=len(boxes))


def distance(foot,faces,axis):
    """Distanza in doppia precisione dai triangoli complanari, anche lunghi quattro metri."""
    axes=[k for k in range(3) if k!=axis]
    t=faces[:,:,axes]
    ab=np.roll(t,-1,axis=1)-t
    size=(ab*ab).sum(2)
    assert np.min(size)>0
    worst=0.
    for start in range(0,len(foot),60):
        p=foot[start:start+60,axes][:,None,None,:]-t
        cross=ab[:,:,0]*p[:,:,:,1]-ab[:,:,1]*p[:,:,:,0]
        inside=((cross>=0).all(2)|(cross<=0).all(2)).any(1)
        if inside.all():
            continue
        p=p[~inside]
        k=np.clip((p*ab).sum(3)/size,0,1)
        nearest=np.linalg.norm(p-k[:,:,:,None]*ab,axis=3).min((1,2))
        worst=max(worst,nearest.max())
    return float(worst)


def supports(mesh,spans,label):
    """Verificare il piede di ogni pezzo, anche sui risvolti e nei raccordi."""
    xyz=np.asarray([v.co[:] for v in mesh.vertices])*100
    tri=np.asarray([t.vertices[:] for t in mesh.loop_triangles])
    report=fixture(xyz,tri)
    parts={}
    start=0
    for name,end,_ in spans:
        parts[name]=xyz[start:end]
        start=end
    starts=np.array([end for _,end,_ in spans])
    group=np.searchsorted(starts,tri[:,0],side='right')
    order=np.argsort(group)
    ends=np.searchsorted(group[order],np.arange(len(spans)+1))
    indexes={key:i for i,(key,_,_) in enumerate(spans)}
    def faces(key):
        k=indexes[key]
        return tri[order[ends[k]:ends[k+1]]]
    # Nella scanalatura la faccia centrale è arretrata di 8,5 mm rispetto al passaggio.
    # Il resto del profilo si trova fuori dal rettangolo che contiene la piastra.
    core=xyz[faces('core')]
    margins=[]
    for side in (-1,1):
        key=f'cheek.{side}'
        plate=np.concatenate([v for k,v in parts.items() if k.startswith(key)])
        cx=core[:,:,0]*side
        mask=(cx.max(1)>0)&(core[:,:,2].min(1)<20)&(core[:,:,2].max(1)>.25)&(core[:,:,1].min(1)<6.8)&(core[:,:,1].max(1)>-6.8)
        assert cx[mask].min()>249.85-EPS
        assert np.max(abs(plate[:,1]))<6.8 and np.max(plate[:,2])<20
        assert abs(np.max(plate[:,0]*side)-249.85)<EPS
        margins.append(np.min(plate[:,0]*side)-249.)
    assert min(margins)>0
    report['incasso_mm']=round(min(margins)*10,4)
    for name,x,lo,hi in (('light',294,303.32,304.68),('shadow',295.8,297,299)):
        pts=parts['hall.lintel.'+name]
        for s in (-1,1):
            edge=pts[(abs(pts[:,0]-s*x)<EPS)&(abs(pts[:,1]+16)<EPS)]
            assert len(edge)==2 and np.allclose(sorted(edge[:,2]),[lo,hi],atol=EPS,rtol=0)
    report['ritorni_laterali']=4
    trees={}
    measured={}
    for key,_,parents in spans:
        if not parents:
            continue
        # I due coprifili scavalcano il muro, con appoggio su anima e due risvolti.
        if key in ('hall','fork') or '.return.' in key:
            continue
        if key.endswith(('.lintel.seat','.lintel.wall')):
            # La battuta sta sul muro, anche nelle zone senza coprifilo.
            hall=key.startswith('hall')
            seat=key.endswith('.seat')
            pts=parts[key]
            depth=pts[:,1]*(-1 if hall else 1)
            back=pts[abs(depth-10)<EPS]
            assert len(back)==4 and depth.min()>10-EPS
            top=316.1 if hall else 320
            assert np.max(abs(back[:,0]))<=(310 if hall else 280)+EPS
            assert abs(back[:,2].min()-(266 if seat else 273))<EPS
            assert abs(back[:,2].max()-(273 if seat else top))<EPS
            if seat:
                # L'impronta piana sopra il grezzo copre anche il tratto in curva.
                frame=parts[parents[1]]
                flat=frame[(abs(abs(frame[:,1])-10.25)<EPS)&(frame[:,2]>=266)]
                assert len(flat)>0 and max(abs(flat[:,0]))<268.37 and max(flat[:,2])<273
            measured[key]=dict(parent='muro',n=4,errore_mm=round(max(abs(abs(back[:,1])-10))*10,6))
            continue
        if len(parents)==2 and '.leg.' in parents[0]:
            sign=1 if key.startswith('hall') else -1
            underside=sign*parts[key][:,1]
            layer=underside.max()
            f=faces(key)
            flat=xyz[f[(np.abs(xyz[f,1]*sign-layer)<EPS).all(axis=1)]]
            for parent in parents:
                point=parts[parent]
                hits=point[abs(point[:,1]*sign-layer)<EPS]
                assert len(hits)>0
                measured[parent+'.top']=dict(parent=key,n=len(hits),errore_mm=round(distance(hits,flat,1)*10,6))
            continue
        if len(parents)==2:
            assert '.corner.' in key
            sign=1 if key.startswith('hall') else -1
            f=np.vstack([faces(parent) for parent in parents])
            patch=xyz[f[(np.abs(xyz[f,1]*sign+10.25)<EPS).all(axis=1)]]
            hits=parts[key][abs(parts[key][:,1]*sign+10.25)<EPS]
            measured[key]=dict(parent=parents,n=len(hits),errore_mm=round(distance(hits,patch,1)*10,6))
            continue
        parent,=parents
        axis=0 if key.startswith('cheek.') else 1
        sign=int(key.split('.')[1]) if axis==0 else (1 if key.startswith('hall') else -1)
        child=parts[key]
        plane=(child[:,axis]*sign).max()
        footprint=child[np.abs(child[:,axis]*sign-plane)<EPS]
        if (parent,axis,sign) not in trees:
            f=faces(parent)
            layer=(np.abs(xyz[f,axis]*sign-plane)<EPS).all(axis=1)
            assert layer.any(),(key,parent,plane)
            tree=xyz[f[layer]]
            trees[parent,axis,sign]=(plane,tree)
        coordinate,tree=trees[parent,axis,sign]
        assert abs(coordinate-plane)<EPS
        error=distance(footprint,tree,axis)
        measured[key]=dict(parent=parent,n=len(footprint),errore_mm=round(error*10,6))
    (OUT/(label+'-sedi.json')).write_text(json.dumps(measured,indent=1),encoding='utf-8')
    report['sedi']=len(measured)
    report['errori']={k:v['errore_mm'] for k,v in measured.items() if v['errore_mm']>.003}
    report['scarto_mm']=max(v['errore_mm'] for v in measured.values())
    (OUT/(label+'-vano.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


def audit(ob,spans,label):
    stats=QA['audit'](ob,spans,label)
    report=supports(ob.data,spans,label)
    assert not report['errori'],report['errori']
    # Le scatole globali dell’anima a U comprendono le due sedi verificate sopra.
    assert sorted(stats['incastri'])==[('core','cheek.-1'),('core','cheek.1')]
    stats['incastri']=[]
    stats['posa']=report
    file=OUT/(label+'.json')
    details=json.loads(file.read_text(encoding='utf-8'))
    details['riepilogo']=stats
    file.write_text(json.dumps(details,indent=1),encoding='utf-8')
    return stats


def verify(stats):
    for key in ('isolati','invertiti','ripiegati','mancanti','inattesi','incastri','bordi_errati','degeneri'):
        assert not stats[key],(key,stats[key])
    assert len(stats['appoggi_cm2'])==11 and stats['posa']['sedi']==stats['volumi']-7+28


def roundtrip(scene):
    return QA['QA']['roundtrip'](scene,'SM_Imbotte',OUT,audit,verify)

def bridges(source,returned):
    """Gioco reale del vetro sui tratti rettilinei che corrono sotto i fermagli."""
    spans=json.loads(source['parts'])
    def test(ob):
        xyz=np.abs(np.array([v.co[:] for v in ob.data.vertices]))*100
        parts={}
        start=0
        for key,end,_ in spans:
            parts[key]=xyz[start:end]
            start=end
        results={}
        for key,end,parents in spans:
            if len(parents)!=2 or '.leg.' not in parents[0]:
                continue
            head='.head.' in key
            axis=2 if head else 0
            along=2-axis
            base=key.rsplit('.',2)[0]
            panel=parts[base+'.opal']
            # Sezione del diffusore al termine della curva, sul rettilineo.
            limit=211 if head else 215
            section=panel[np.abs(panel[:,along]-limit)<EPS]
            assert len(section)==10
            low,high=section[:,axis].min(),section[:,axis].max()
            clip=parts[key]
            assert clip[:,along].max()<limit and clip[:,along].min()>(48.24 if head else 25.3)
            space=clip[:,1].min()-section[:,1].max()
            assert space>.13-EPS
            sides=[]
            for leg in parents:
                support=parts[leg]
                gap=max(support[:,axis].min()-high,low-support[:,axis].max())
                assert gap>.188-EPS,(leg,gap)
                sides.append(round(gap*10,3))
            results[key]=dict(sopra_mm=round(space*10,3),lati_mm=sorted(sides))
        assert len(results)==28
        return results
    before=test(next(o for o in source.objects if o.name.startswith('SM_Imbotte')))
    after=test(next(o for o in returned.objects if o.name.startswith('SM_Imbotte')))
    assert before==after
    (OUT/'ponticelli.json').write_text(json.dumps(after,indent=2),encoding='utf-8')
    return dict(fermagli=len(after),sopra_mm=min(x['sopra_mm'] for x in after.values()),
                lato_mm=min(min(x['lati_mm']) for x in after.values()))
