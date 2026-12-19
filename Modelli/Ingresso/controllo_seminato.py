"""101 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Superfici, fondi, bordi e distanze rispetto agli arredi alle quote di VoxFoyer.
"""
import bpy
import bmesh
import json
import runpy
import numpy as np
from pathlib import Path
from math import sin,tau

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/101'
SET=runpy.run_path(str(HERE/'controllo_setto.py'))
POSE=runpy.run_path(str(HERE/'portale_quinte.py'))
EPS=.00015


def fixture(groups,footprints):
    """Le suole devono essere interamente sulle superfici a quota zero.
    Verifiche per componenti separate, inclusi i triangoli che passano sotto i 2 mm.
    """
    s=bpy.data.scenes[json.loads((OUT.parent/'100/bivio.json').read_text())['scena']]
    low=np.array([p.min(0) for p in groups.values()])
    high=np.array([p.max(0) for p in groups.values()])
    def distance(a,b):
        return np.maximum(low-b,a-high).max(1)
    report={}
    for ob in s.objects:
        key=ob.get('piece')
        if not key:
            continue
        p=POSE['points'](ob.data,ob.matrix_world)*100
        if p[:,2].min()>.201:
            report[key]=dict(sopra_mm=round(float(p[:,2].min()-.18)*10,3))
            continue
        ob.data.calc_loop_triangles()
        faces=np.empty(3*len(ob.data.loop_triangles),np.int32)
        ob.data.loop_triangles.foreach_get('vertices',faces)
        triangles=p[faces.reshape(-1,3)]
        near=triangles[triangles[:,:,2].min(1)<.201]
        a,b=near.min(1),near.max(1)
        # Le due spalle dell'imbotte sono disgiunte alla base. Escludere il vuoto
        # fra i piedi anche per il banco e la seduta.
        margin=float(min(np.maximum(lo-b,a-hi).max(1).min() for lo,hi in zip(low,high)))
        if margin<=0:
            # La prima curva di lana passa davanti al piedritto. Controllare
            # individualmente anche i triangoli del percorso a S.
            margins=[]
            for lo,hi,(start,stop) in zip(low,high,footprints):
                sep=np.maximum(lo-b,a-hi).max(1)
                if sep.min()>0:
                    margins.append(sep.min())
                    continue
                group=footprints[start,stop]
                c,d=group.min(1),group.max(1)
                margins.append(np.maximum(c-b.max(0),a.min(0)-d).max(1).min())
                if margins[-1]<=0:
                    # Separare i due lati fisici dell'imbotte prima del calcolo.
                    margins.pop()
                    for side in (-1,1):
                        keep=(near[:,:,1].mean(1)*side)>0
                        if keep.any():
                            margins.append(np.maximum(c-b[keep].max(0),a[keep].min(0)-d).max(1).min())
            margin=float(min(margins))
        assert margin>0,(key,margin)
        report[key]=dict(separazione_mm=round(margin*10,3))
    assert len(report)==19
    assert high[0,0]<364 and low[0,0]>-342.45
    for sgn in (-1,1):
        p=groups[f'path.{sgn}']
        assert p[:,0].min()>=368-EPS and p[:,0].max()<729
        edge=p[np.abs(p[:,0]-368)<EPS]
        assert len(edge)==70 and abs(edge[:,1].mean()-sgn*132)<EPS
        assert abs(np.ptp(edge[:,1])-22)<EPS and edge[:,2].max()<.2
        # I profili delle ali iniziano solo dopo il termine del terzo punto.
        assert max(p[:,0].max() for p in groups.values())<777
    return report


def audit(ob,spans,label):
    mesh=ob.data
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.normal_update()
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
        assert all(v.is_manifold for v in bm.verts)
        assert len(bm.verts)-len(bm.edges)+len(bm.faces)==18
        volume=bm.calc_volume(signed=True)
        assert volume>0
    finally:
        bm.free()
    slots=[m.name.split(' · ')[-1].split('.')[0] for m in mesh.materials]
    assert set(slots)=={'MI_Ottone','MI_Petrolio','MI_Argilla','MI_Ocra','MI_Avorio','MI_Tela','MI_InOnda'}
    mesh.calc_loop_triangles()
    v=np.array([p.co[:] for p in mesh.vertices])*100
    f=np.array([p.vertices[:] for p in mesh.loop_triangles])
    mats=np.array([p.material_index for p in mesh.loop_triangles])
    pts=v[f]
    cp=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    assert np.min(np.linalg.norm(cp,axis=1))>1.e-6
    top=pts[:,:,2].min(1)>EPS
    back=pts[:,:,2].max(1)<EPS
    vertical=~(top|back)
    assert (cp[top,2]>0).all() and (cp[back,2]<0).all()
    assert np.abs(cp[vertical,2]).max()<EPS
    assert v[:,2].min()>=0 and v[:,2].max()<.181
    # Tutti i cunei dell'ottone devono tornare a quota pietra.
    stone=top & (pts[:,0,0]<350)
    levels=pts[stone,:,2]
    metal=mats[stone]==slots.index('MI_Ottone')
    assert np.all((abs(levels-.09)<EPS)|((abs(levels-.114)<EPS)&metal[:,None]))
    # Unicamente le superfici superiori sono visibili una volta montate.
    uv=np.empty(len(mesh.loops)*2,np.float32)
    mesh.uv_layers.active.data.foreach_get('uv',uv)
    uv=uv.reshape(-1,3,2).astype(float)
    uvarea=np.linalg.det(uv[:,1:,:]-uv[:,:1,:])
    assert np.all(np.isfinite(uv)) and np.min(abs(uvarea))>1e-14
    groups={}
    areas={}
    triangles={}
    start=0
    for tag,end,_ in spans:
        ids=(f[:,0]>=start)&(f[:,0]<end)
        assert f[ids].min()==start and f[ids].max()==end-1
        above=float(cp[ids&top,2].sum()/2)
        below=float(-cp[ids&back,2].sum()/2)
        assert abs(above-below)<.0001,(tag,above,below)
        groups[tag]=v[start:end]
        triangles[start,end]=pts[ids]
        areas[tag]=round(above/10000,7)
        start=end
    assert start==len(v) and len(areas)==9
    radius=.5408
    target=5.54*1.9+2*radius*(5.54+1.9)+48*radius**2*sin(tau/96)
    assert abs(areas['stone']-target)<.00005
    # Tutte le impronte sul piano sono separate, direttamente per asse.
    for i,(tag,a) in enumerate(groups.items()):
        for other,b in list(groups.items())[i+1:]:
            gap=np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0))
            assert gap.max()>0,(tag,other)
    fit=fixture(groups,triangles)
    report=dict(vertici=len(v),triangoli=len(f),corpi=len(areas),proiezioni_m2=areas,
                area_m2=round(sum(areas.values()),6),volume_l=round(float(volume)*1000,5),
                superfici=int(top.sum()),fondi=int(back.sum()),fianchi=int(vertical.sum()),
                ripiegamenti=0,appoggi=len(groups),soglie_mm=[220,220],posa=fit)
    (OUT/(label+'.json')).write_text(json.dumps(dict(riepilogo=report),indent=2),encoding='utf-8')
    return report


def verify(report):
    assert report['corpi']==report['appoggi']==9 and len(report['posa'])==19


def roundtrip(scene):
    return SET['roundtrip'](scene,'SM_Seminato',OUT,audit,verify)


def inlay_and_doors():
    """Ripetere il controllo di raccolta con i nomi di slot dell’FBX.
    La rotazione delle ante attorno all’asse verticale conserva tutte le quote.
    """
    from types import SimpleNamespace
    check=runpy.run_path(str(HERE/'raccolta.py'))['check_inlay']
    audit={}
    for i,stage in enumerate(('sorgente','ritorno')):
        ob=POSE['reference']('101','Seminato',i)
        slots=[m.name.split(' · ')[-1].split('.')[0] for m in ob.data.materials]
        # Il controllo di raccolta richiede una Mesh reale per BMesh e i nomi
        # privi di prefissi per l'ottone. Tenere separati i materiali delle scene.
        mesh=ob.data.copy()
        try:
            staged=[]
            for j,slot in enumerate(slots):
                mat=bpy.data.materials.get(slot)
                if mat is None:
                    mat=bpy.data.materials.new(slot)
                    staged.append(mat)
                mesh.materials[j]=mat
            area=check(SimpleNamespace(data=mesh))
        finally:
            bpy.data.meshes.remove(mesh)
            for mat in staged:
                if mat.users==0:
                    bpy.data.materials.remove(mat)
        door=POSE['reference']('097','AntaIngresso',i)
        height=min(v.co.z for v in door.data.vertices)
        top=max(v.co.z for v in ob.data.vertices if v.co.x<3.5)
        margin=round((height-top)*1000,4)
        assert margin>5.35 and area==19.49125
        audit[stage]=dict(area_raccolta_m2=area,anta_su_pietra_e_metallo_mm=margin)
    assert audit['sorgente']==audit['ritorno']
    (OUT/'ante.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    return audit['ritorno']
