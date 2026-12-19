"""103 · Inventario e totali prima della costruzione. Una voce per sessione, fotografie e
brief prima di modellare. Sempre Blender MCP, anche per varianti, appoggi ed esportazione.
Qualità da primo piano per tutte le parti. UE e gioco a foyer finito e su richiesta esplicita.
Posa delle due istanze di SM_Plafone nella sala con i venti modelli precedenti.
"""
import bpy
import bmesh
import json
import runpy
import numpy as np
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
SAVED=HERE.parents[1]/'Saved'
OUT=SAVED/'103'
QA=runpy.run_path(str(HERE/'controllo_plafone.py'))
POSE=QA['POSE']
STUDIO=POSE['STUDIO']
VIEWS={
    '15-due-ali': ((2.65,0,1.51),(6.78,0,1.927),12,1680,1008),
    '16-ristoro': ((5.00,1.00,1.59),(7.31,3.08,2.52),20,1392,1096),
    '17-cinema': ((5.00,-1.00,1.59),(7.31,-3.08,2.52),20,1392,1096),
    '18-ritorno-ristoro': ((8.55,4.76,1.641),(5.23,4.33,2.709),19,1376,1064),
    '19-ritorno-cinema': ((8.55,-4.76,1.641),(5.23,-4.33,2.709),19,1376,1064),
    '20-montaggio-ristoro': ((6.019,4.218,3.083),(6.292,4.336,3.156),37,1240,1040),
    '21-montaggio-cinema': ((7.231,-4.981,3.098),(6.991,-4.826,3.151),37,1240,1040),
    '22-sala': ((-3.301,0,1.573),(3.36,0,1.48),18,1552,1080),
    '23-asola-ristoro': ((6.262,4.280,3.196),(6.321,4.317,3.1967),63,1296,960),
    '24-asola-cinema': ((7.013,-4.412,3.1976),(6.960,-4.362,3.1969),63,1296,960),
}


def replace_ceiling(ob):
    # Modificare solo il campione della copia. Il cielo del bivio in mappa
    # ha spessore 10, parte da X 366 e chiude a X 784 nel riferimento locale.
    ob.data=ob.data.copy()
    bm=bmesh.new()
    try:
        bm.from_mesh(ob.data)
        vertices=[v for v in bm.verts if abs(abs(v.co.y)-6.4)<1e-5
                  and min(abs(v.co.x-x) for x in (3.76,7.84))<1e-5
                  and min(abs(v.co.z-z) for z in (3.20,3.24))<1e-5]
        caps=[f for f in bm.faces if all(v in vertices for v in f.verts)
              and all(abs(v.co.z-3.24)<1e-5 for v in f.verts)]
        # Distingue i vertici coincidenti con le sommità delle pareti.
        assert caps
        selected=set(v for face in caps for v in face.verts)
        for v in list(selected):
            selected.update(e.other_vert(v) for e in v.link_edges)
        assert len(selected)==8
        for v in selected:
            if v.co.x<4:
                v.co.x=3.66
            if v.co.z>3.22:
                v.co.z=3.30
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()
    return ob


def verify(sc,ceiling,placed,index):
    # Controllo dell'intradosso sulla geometria triangolata del campione.
    mesh=ceiling.data
    xyz=POSE['points'](mesh,ceiling.matrix_world)*100
    mesh.calc_loop_triangles()
    face=np.array([p.vertices[:] for p in mesh.loop_triangles])
    tri=xyz[face]
    mask=((abs(tri[:,:,2]-320)<.00025).all(1)&
          (abs(tri[:,:,1])>639.99).all(1)&(tri[:,:,0]>365.99).all(1)&
          (tri[:,:,0]<784.01).all(1)&(np.ptp(tri[:,:,0],axis=1)>417.99))
    underside=tri[mask]
    assert len(underside)==2
    assert np.abs(np.cross(underside[:,1]-underside[:,0],underside[:,2]-underside[:,0])[:,2]).sum()/2>535039
    spans=json.loads((OUT/'parti.json').read_text())
    reference=POSE['reference']('103','Plafone',index)
    bounds={}
    for o in sc.objects:
        key=o.get('piece')
        if not key:
            continue
        coords=POSE['points'](o.data,o.matrix_world)*100
        bounds[key]=(o.data,coords,coords.min(0),coords.max(0))
    assert len(bounds)==23
    reports={}
    for key,obj in placed.items():
        p=POSE['points'](reference.data,obj.matrix_world)*100
        assert np.allclose(p,bounds[key][1],rtol=0,atol=.0002)
        assert np.max(p[:,2])<=320.0002 and np.min(p[:,2])>=306.9998
        a,b=p.min(0),p.max(0)
        pairs={}
        bvh=None
        for name,(other,q,c,d) in bounds.items():
            if name==key:
                continue
            margin=float(np.maximum(a-d,c-b).max())
            if margin>.0002:
                pairs[name]=dict(margine_cm=round(margin,4))
                continue
            if bvh is None:
                bvh=POSE['triangles'](reference.data,p)
            hits=bvh.overlap(POSE['triangles'](other,q))
            assert not hits,(name,key,hits[:2])
            pairs[name]=dict(intersezioni=0)
        assert len(pairs)==22
        contacts={}
        clearance={}
        start=0
        for part,end,_ in spans:
            region=p[start:end]
            top=region[np.abs(region[:,2]-320)<.0002]
            if part.endswith('.ceiling'):
                err=QA['ROOM']['distance'](top,underside,2)
                assert len(top) and err<.0002
                contacts[part]=dict(vertici=len(top),scarto_mm=round(float(err)*10,5))
            else:
                assert not len(top) and region[:,2].max()<319.9998
                clearance[part]=(320-region[:,2].max())*10
            start=end
        assert len(contacts)==5
        # Fra i pezzi senza battuta controllare anche quello più vicino al cielo.
        assert start==len(p) and len(clearance)==len(spans)-5
        assert min(clearance,key=clearance.get)=='grommet'
        assert min(clearance.values())>=1.898
        assert min(v for k,v in clearance.items() if k.startswith('fin.'))>=2.348
        assert min(v for k,v in clearance.items() if k.startswith(('rear.','socket.')))>=2.733
        reports[key]=dict(appoggi=contacts,altre_istanze=pairs)
    return reports


def make():
    old=bpy.context.window.scene
    try:
        prior=bpy.data.scenes[json.loads((SAVED/'102/onda.json').read_text())['scena']]
        sc=bpy.data.scenes.new('103 · Entrambe le ali')
        bpy.context.window.scene=sc
        for o in prior.objects:
            if o.type=='CAMERA':
                continue
            obj=o.copy()
            sc.collection.objects.link(obj)
            if o.type=='LIGHT':
                obj.data=o.data.copy()
                if obj.get('exit_light'):
                    obj.hide_render=False
                    obj.data.energy=102
            if o.name.startswith('100 · Campioni della mappa'):
                ceiling=replace_ceiling(obj)
        placed={}
        for name,(x,y,z) in QA['PLACES'].items():
            ob=POSE['reference']('103','Plafone').copy()
            ob['piece']=name
            ob.name='103 · Plafone · '+name
            sc.collection.objects.link(ob)
            ob.location=(x/100,y/100,z/100)
            ob.rotation_euler=(0,0,0)
            ob.scale=(1,1,1)
            placed[name]=ob
            data=bpy.data.lights.new('103 · Rimbalzo · '+name,'POINT')
            data.energy=29
            data.shadow_soft_size=.51
            data.color=(1,.846,.689)
            lamp=bpy.data.objects.new(data.name,data)
            lamp.visible_glossy=False
            sc.collection.objects.link(lamp)
            lamp.location=((x+7)/100,y/100,2.44)
        assert placed['ristoro'].data==placed['cinema'].data
        bpy.context.view_layer.update()
        report=dict(scena=sc.name,soffitto=ceiling.name,
                    sorgente=verify(sc,ceiling,placed,0),ritorno=verify(sc,ceiling,placed,1))
        assert report['sorgente']==report['ritorno']
        sc.world=prior.world.copy()
        sc.render.engine='CYCLES'
        sc.cycles.device=prior.cycles.device
        sc.cycles.use_denoising=True
        sc.cycles.max_bounces=5
        sc.cycles.adaptive_threshold=.015
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGB'
        sc.view_settings.view_transform='AgX'
        sc.view_settings.look='AgX - Medium High Contrast'
        render(sc,[])
        (OUT/'bivio.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        return sc
    finally:
        bpy.context.window.scene=old


def fill(sc):
    """Luci di studio separate dalle sorgenti di mappa."""
    if not any(o.get('close_light') for o in sc.objects):
        for s in (-1,1):
            data=bpy.data.lights.new('103 · Rilievo sul soffitto','AREA')
            data.shape='RECTANGLE'
            data.color=(1,.842,.658)
            data.energy=47
            data.size=1.6
            data.size_y=1.1
            o=bpy.data.objects.new(data.name,data)
            sc.collection.objects.link(o)
            o['skylight']=True
            o.location=(6.64-.73*s,4.03*s,2.59)
            STUDIO['aim'](o,Vector((6.64,s*4.60,3.20)))
            data=bpy.data.lights.new('103 · Fessura di montaggio','POINT')
            data.color=(1,.917,.789)
            o=bpy.data.objects.new(data.name,data)
            sc.collection.objects.link(o)
            o['close_light']=True
            o.location.y=s
    for k,(pos,target,mm,_,_) in VIEWS.items():
        cam=next((o for o in sc.objects if o.get('view')==k),None)
        if not cam:
            data=bpy.data.cameras.new('103 · '+k)
            data.sensor_fit='HORIZONTAL'
            data.clip_start=.0008
            cam=bpy.data.objects.new(data.name,data)
            sc.collection.objects.link(cam)
            cam['view']=k
        cam.data.clip_start=.0008 if k[:2] in ("23","24") else .004
        cam.location=pos
        cam.data.lens=mm
        STUDIO['aim'](cam,Vector(target))


def render(sc,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=sc
        fill(sc)
        for i in [*shots,None]:
            for lamp in sc.objects:
                if lamp.get('close_light'):
                    s=1 if lamp.location.y>0 else -1
                    lamp.location=(6.64-.34*s,4.306 if s>0 else -4.374,3.1967)
                    lamp.data.energy=.36
                    lamp.data.shadow_soft_size=.009
                    lamp.hide_render=i not in (23,24)
                if lamp.get('skylight'):
                    lamp.hide_render=i in (23,24,22)
                    lamp.data.energy=11 if i in (20,21) else 47
            label=next(k for k in VIEWS if not i or k.startswith(f'{i}-'))
            pos,target,lens,w,h=VIEWS[label]
            cam=next(o for o in sc.objects if o.get('view')==label)
            cam.location=pos
            cam.data.lens=lens
            STUDIO['aim'](cam,Vector(target))
            sc.camera=cam
            sc.render.resolution_x,sc.render.resolution_y=w,h
            sc.render.resolution_percentage=33 if i and quick else 100
            sc.cycles.samples=4 if i and quick else (18 if i in (23,24) else 7)
            sc.view_settings.exposure=-.40 if i in (20,21) else (-1.45 if i in (23,24) else -.95)
            sc.render.filepath=str(OUT/(('prova-' if i and quick else '')+label+'.png'))
            if i:
                bpy.ops.render.render(write_still=True,scene=sc.name)
    finally:
        bpy.context.window.scene=old


def save(sc):
    render(sc,[])
    bpy.data.libraries.write(str(OUT/'Foyer.blend'),{sc},fake_user=True,compress=True)


def run(shots=()):
    sc=make()
    save(sc)
    render(sc,shots)
    return sc
