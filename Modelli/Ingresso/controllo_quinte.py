"""100 · Prima inventario numerato e totali. Una voce per sessione. Fotografie e brief
prima di modellare. Sempre Blender tramite MCP, anche per le varianti. Ogni parte
da primo piano. Unreal e partita soltanto a foyer finito e su richiesta esplicita.
Verifica sulla mesh di lavoro e sui triangoli rientrati dall’FBX.
"""
import bpy
import json
import runpy
import numpy as np
from pathlib import Path
from math import sin,cos,radians

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/100'
CHECK=runpy.run_path(str(HERE/'controllo_telaio.py'))
CHECK['audit'].__globals__['OUT']=OUT
distance=runpy.run_path(str(HERE/'controllo_imbotte.py'))['distance']
EPS=.00023


def dump(name,body):
    (OUT/(name+'.json')).write_text(json.dumps(body,indent=1),encoding='utf-8')


def mount(key):
    """Asse, quota e limiti dei piani di attacco. Y in Blender è opposto a Y in mappa."""
    kind=key.split('.')[0]
    s=int(key.split('.')[1]) if kind!='rose' else 1
    return {
        'foyer':(1,310*s,(-356,356),(0,320)),
        'portal':(1,310*s,(-356,356),(0,320)),
        'lamp':(1,310,(-356,356),(0,320)),
        'glass':(1,211*s,(-606,-376),(0,320)),
        'door':(0,-356,tuple(sorted((104*s,310*s))),(0,320)),
        'sign':(0,376,tuple(sorted((260*s,640*s))),(0,320)),
        # Le due barre restano sul setto nudo. La doga terminale copre anche la testa
        # dei primi 20 cm di muro del corridoio e si ferma prima del profilo angolare.
        'mark':(0,784,(-260,260),(0,320)),
        'raft':(2,316.1,(-356,356),(-310,310)),
        'rose':(2,320,(376,784),(-640,640)),
    }[kind]


def seats(mesh,spans,label):
    xyz=np.array([v.co[:] for v in mesh.vertices])*100
    tri=np.array([t.vertices[:] for t in mesh.loop_triangles])
    starts=np.array([end for _,end,_ in spans])
    group=np.searchsorted(starts,tri[:,0],side='right')
    order=np.argsort(group)
    ends=np.searchsorted(group[order],np.arange(len(spans)+1))
    parts={}
    start=0
    for i,(name,end,_) in enumerate(spans):
        v=xyz[start:end]
        parts[name]=(xyz[tri[order[ends[i]:ends[i+1]]]],v.min(0),v.max(0))
        start=end
    def layer(key,axis,coord):
        t=parts[key][0]
        f=t[(np.abs(t[:,:,axis]-coord)<EPS).all(axis=1)]
        assert len(f),(key,axis,coord)
        pts=np.unique(f.reshape(-1,3),axis=0)
        return pts,f
    contacts=[]
    roots={}
    for key,_,parents in spans:
        _,a,b=parts[key]
        if '.wall.' in key or '.ceiling' in key and not parents:
            axis,plane,w,h=mount(key)
            pts,f=layer(key,axis,plane)
            x,z=[j for j in range(3) if j!=axis]
            assert min(a[x]-w[0],w[1]-b[x],a[z]-h[0],h[1]-b[z])>=-EPS,key
            area=np.linalg.norm(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]),axis=1).sum()*.5
            assert area>1,key
            roots[key]=round(float(area),4)
        for other in parents:
            _,c,d=parts[other]
            sep=np.minimum(b,d)-np.maximum(a,c)
            axis=int(np.argmin(sep))
            assert abs(sep[axis])<EPS,(key,other,sep)
            plane=min(b[axis],d[axis])
            foot,f=layer(key,axis,plane)
            rim,g=layer(other,axis,plane)
            def extent(verts):
                return np.prod(np.delete(np.ptp(verts,axis=0),axis))
            reverse=extent(foot)>extent(rim)
            points,faces=(rim,f) if reverse else (foot,g)
            error=distance(points,faces,axis)
            contacts.append(dict(appoggio=other if reverse else key,sede=key if reverse else other,
                                 vertici=len(points),errore_mm=round(error*10,5)))
    dump(label+'-impronte',dict(appoggi_cm2=roots,contatti=contacts))
    missing=[c for c in contacts if c['errore_mm']>.003]
    return roots,contacts,missing


def audit(obj,spans,label):
    stats=CHECK['audit'](obj,spans,label)
    details=json.loads((OUT/(label+'.json')).read_text())
    parts=details['parti']
    roots,contacts,errors=seats(obj.data,spans,label)
    connected={i for i,p in enumerate(parts) if p['gruppo'] in roots}
    pending=list(connected)
    while pending:
        for i in parts[pending.pop()]['contatti']:
            if i not in connected:
                connected.add(i)
                pending.append(i)
    stats.update(appoggi_cm2=roots,ancoraggi=len(roots),collegati=len(connected),
                 isolati=[p['gruppo'] for i,p in enumerate(parts) if i not in connected],
                 appoggi_verificati=len(contacts),sporgenze=errors,
                 errore_impronte_mm=max(c['errore_mm'] for c in contacts))
    stats['posa']=fixtures(parts,label)
    dump(label,dict(riepilogo=stats,parti=parts))
    return stats


def verify(stats):
    for k in ('isolati','invertiti','ripiegati','mancanti','inattesi','incastri',
              'bordi_errati','degeneri','sporgenze'):
        assert not stats[k],(k,stats[k][:10])
    assert stats['ancoraggi']==49 and stats['contatti']==stats['appoggi_verificati']
    assert not stats['posa']['interferenze'],stats['posa']


def roundtrip(scene):
    return CHECK['QA']['roundtrip'](scene,'SM_Quinte',OUT,audit,verify)


def obstacles():
    boxes=[
        ('testata',(366,0,293),(20,520,54)),('cielo',(0,0,318),(712,620,3.8)),
        ('traversa sala',(353,0,294.55),(6,620,43.1)),
        ('traversa bivio',(379,0,296.5),(6,560,47)),
        ('nuvola',(38,0,305.75),(340,245,18.5)),('imbotte',(366,0,136.5),(32,537,273)),
        ('setto',(782.4,0,6),(3.2,520,12)),('luce setto',(780.7,0,11.2),(.55,520,1)),
        ('testa setto',(782,0,311),(4,520,18)),('tubo setto',(781,0,300),(3,465,1.3)),
        ('feltro setto',(783,0,159),(2,446,282)),
        ('cielo bussola',(-481,0,315),(250,422,10)),('latte',(-482,0,309),(156,278,3)),
        ('fronte',(-377,0,265),(3,421,86)),('fascia',(-379,0,226),(1.4,421,2.4)),
        ('opalino',(-379,0,233),(1.4,421,1.3)),('pedana',(-480,0,.19),(157,242,.38)),
    ]
    for s in (-1,1):
        for i in range(1,9):
            boxes.append((f'giunto {i} {s}',(-356+i*712/9,309.8*s,158),(.48,.46,288)))
        for key,x,y,z,w,d,h in (
            ('parete',0,320,160,712,20,320),('spalla',366,450,160,20,380,320),
            ('porta',-366,207,160,20,206,320),('bussola',-491,221,160,230,20,320),
            ('zoccolo',-1.25,308,7,709.5,4,14),('filetto',-1.25,305.675,12,709.5,.65,1.24),
            ('cornice',-2.45,302,309,707.1,16,14),('taglio',-3,293.45,304,706,1.1,1.36),
            ('appoggio',-2.45,294.9,300.5,707.1,1.8,3),
            ('nero',-3,294,298,706,3.6,2),('rovere',354.75,289.25,136.5,2.5,41.5,273),
            ('profilo',352.875,285,142.75,1.25,2.2,260.5),('noce',352.125,297,142.75,2.75,3.6,260.5),
            ('ottone',780,232,153,7,2.2,276),('luce',779,226,159,5,1.26,212),
            ('oro',780.9,108,160,3,1,118),('insegna',377.5,455,161,3,247,153),
            ('lama',-348.1,233,161,2.4,5.3,159),('lampada',-346.3,233,161,2.3,2.4,144),
            ('velluto',-377,157,111,3,106,222),('incasso',-379,109,111,1.4,2.4,222),
            ('piede',-485,206,8,232,7,16),('rientro',377.4,454.25,6,2.8,371.5,12),
            ('bordo rientro',379.15,454.25,11.2,.7,371.5,1),('fianco',575,638.65,6,418,2.7,12),
            ('filo fianco',575,637.15,11.2,418,.7,1),('angolo',783.26,279,162,1.5,2,301),
            ('passaggio',787,280.3,162,6,.64,301),('quadrato',664,460,313.5,80,80,13)):
            boxes.append((key+' '+str(s),(x,s*y,z),(w,d,h)))
    return boxes


def reference_scene(name):
    """Riprende le scene conservate o la stessa scena dalla libreria salvata nel compito."""
    if name in bpy.data.scenes:
        return bpy.data.scenes[name]
    number=name[:3]
    stem={'089':'Tramonto','091':'Partitura','092':'Solchi','095':'Pellicola',
          '096':'Portone','097':'Anta','098':'Bussola'}[number]
    path=OUT.parent/number/(stem+'.blend')
    with bpy.data.libraries.load(str(path),link=False) as (source,target):
        assert name in source.scenes,(path,name)
        target.scenes=[name]
    return target.scenes[0]


def references():
    """Le mesh delle scene di confronto restano inalterate. Rotazioni in Blender."""
    for scene,models in [
        ('089 · Sul divano.001',[('Tramonto',101,308,176,0),('Salotto',107,265,0,0),
            ('TavoloLettura',142,171,0,12),('Felce',285,261,0,35)]),
        ('091 · Partitura e accoglienza',[('Partitura',-58,-308,176,180),('Accordo',136,-309,191,180),
            ('BancoIngresso',132,-197,0,180),('LampadaIngresso',193,-197,104,180),
            ('Ficus',-178,-244,0,-148)]),
        ('092 · Ritorno FBX',[('Solchi',0,0,0,0)]),
        ('095 · Bivio',[('VoxShow',781.8,0,165,-90,1.03),('Caffe',781.81,169,166,-90,.571),
            ('Pellicola',781.81,-169,166,-90,.571)]),
        ('096 · Ritorno FBX.001',[('Portone',-351.45,0,0,90)]),
        ('097 · Ritorno FBX.002',[('AntaIngresso',-357.55,-102.18,0,90),
                                   ('AntaIngresso',-357.55,102.18,0,90,(-1,1,1))]),
        ('098 · Ritorno FBX',[('Bussola',-605.9,0,0,90)])]:
        for name,x,y,z,angle,*scale in models:
            obj=next(o for o in reference_scene(scene).objects if o.name.split('.')[0]=='SM_'+name)
            vertices=np.empty(len(obj.data.vertices)*3,dtype=np.float32)
            obj.data.vertices.foreach_get('co',vertices)
            v=vertices.astype('float64').reshape(-1,3)*100*(scale[0] if scale else 1)
            c,s=cos(radians(angle)),sin(radians(angle))
            p=v@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+[x,y,z]
            key=name if name!='AntaIngresso' else name+str(y)
            yield key,p,obj.data


def fixtures(parts,label):
    obstacles_list=obstacles()
    report={}
    hits={}
    bounds=np.array([p['estremi'] for p in parts])
    def delta(a,b):
        return np.maximum(a-bounds[:,1],bounds[:,0]-b).max(axis=1)
    for k,c,dim in obstacles_list:
        a=np.array(c)-np.array(dim)*.5
        b=np.array(c)+np.array(dim)*.5
        gaps=delta(a,b)
        if gaps.min()<-EPS:
            hits[k]=[parts[i]['gruppo'] for i in np.flatnonzero(gaps<-EPS)]
        report[k]=round(float(gaps.min()),5)
    models={}
    for k,p,m in references():
        gaps=delta(p.min(0),p.max(0))
        closest=float(gaps.min())
        if closest<=EPS:
            # Qui l'inviluppo dell'oggetto non basta. Riscontro triangolo per triangolo.
            m.calc_loop_triangles()
            tris=np.empty(len(m.loop_triangles)*3,dtype=np.int32)
            m.loop_triangles.foreach_get('vertices',tris)
            points=p[tris.reshape(-1,3)]
            lo,hi=points.min(axis=1),points.max(axis=1)
            closest=np.inf
            for i in np.flatnonzero(gaps<=EPS):
                a,b=bounds[i]
                subgap=float(np.maximum(lo-b,a-hi).max(axis=1).min())
                closest=min(closest,subgap)
                if subgap<=EPS:
                    hits.setdefault(k,[]).append(parts[i]['gruppo'])
            closest=min([closest,*gaps[gaps>EPS]])
        models[k]=round(closest,5)
    dump(label+'-ingombri',dict(blocchi_cm=report,modelli_cm=models,interferenze=hits))
    return dict(blocchi=len(report),modelli=len(models),interferenze=hits)
