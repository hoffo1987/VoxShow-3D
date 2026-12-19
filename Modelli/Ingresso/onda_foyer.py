"""102 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Controllo congiunto della sala arredata. Pose locali in metri rispetto al seminato.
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
OUT=SAVED/'102'
ROOM=runpy.run_path(str(HERE/'portale_quinte.py'))
FLOOR=runpy.run_path(str(HERE/'seminato_blender.py'))
STUDIO=ROOM['STUDIO']
VIEWS={
    '16-sala': ((-3.265,0,1.52),(.75,0,1.51),19,1536,1072),
    '17-rientro': ((4.72,.1,1.45),(.1,0,1.44),22,1424,1032),
    '18-appoggio': ((1.75,.71,.24),(1.43,1.50,.055),46,1216,1028),
    '19-soffitto': ((.38,-.24,.32),(.38,0,3.07),16,1360,968),
    '20-bivio': ((4.33,.12,2.14),(6.59,3.24,.48),22,1296,1016),
    '21-attacco': ((-1.784,1.58,2.669),(-.83,1.308,3.032),38,1224,1008),
}


def fitted(sc,index):
    """Separare i volumi disgiunti per asse e controllare gli altri faccia per faccia."""
    meshes={}
    for o in sc.objects:
        key=o.get('piece')
        if not key:
            continue
        tag={'Seminato':'101','NuvolaIngresso':'102'}.get(key)
        mesh=ROOM['reference'](tag,key,index).data if tag else o.data
        xyz=ROOM['points'](mesh,o.matrix_world)
        meshes[key]=(mesh,xyz,xyz.min(0),xyz.max(0))
    assert len(meshes)==21
    trees={}
    def surface(k):
        if k not in trees:
            trees[k]=ROOM['triangles'](*meshes[k][:2])
        return trees[k]
    pairs={}
    for key in ('NuvolaIngresso','Seminato'):
        a,b=meshes[key][2:]
        for other,(_,_,c,d) in meshes.items():
            if other==key or other=='NuvolaIngresso':
                continue
            gap=float(np.maximum(a-d,c-b).max())
            if gap>1e-5:
                pairs[key+'/'+other]=dict(separazione_mm=round(gap*1000,3))
            else:
                hit=surface(key).overlap(surface(other))
                assert not hit,(key,other,hit[:4])
                pairs[key+'/'+other]=dict(intersezioni=len(hit))
    assert len(pairs)==39
    bottom,top=meshes['NuvolaIngresso'][2:]
    floor,edge=meshes['Seminato'][2:]
    assert abs(top[2]-3.161)<1e-6 and abs(floor[2])<1e-6
    slab=meshes['Seminato'][1]
    slab=slab[slab[:,0]<3.5]
    assert np.all(bottom[:2]>slab.min(0)[:2]) and np.all(top[:2]<slab.max(0)[:2])
    return dict(confronti=pairs,soffitto_cm=round(float(top[2])*100,4),
                luce_verticale_cm=round(float(bottom[2]-slab[:,2].max())*100,4))


def samples(source,sc):
    for original in source.objects:
        if original.type=='CAMERA':
            continue
        obj=original.copy()
        sc.collection.objects.link(obj)
        if original.type=='LIGHT':
            obj.data=original.data.copy()
        if original.name.startswith('100 · Campioni della mappa'):
            # Solo nella copia di posa, sostituire il piano neutro con i tre pavimenti.
            obj.data=original.data.copy()
            bm=bmesh.new()
            try:
                bm.from_mesh(obj.data)
                hit=[v for v in bm.verts if abs(abs(v.co.y)-6.8)<1e-5 and abs(v.co.x-.9)>7.34]
                assert len(hit)==8,len(hit)
                bmesh.ops.delete(bm,geom=hit,context='VERTS')
                bm.to_mesh(obj.data)
            finally:
                bm.free()
    FLOOR['plane'](-356,366,-310,310,0,'Graniglia')
    FLOOR['plane'](366,825,-640,640,0,'Moquette')
    FLOOR['plane'](-606,-356,-211,211,0,'Moquette')
    for tag,name,xyz in [('101','Seminato',(0,0,0)),('102','NuvolaIngresso',(.38,0,3.15))]:
        ob=ROOM['reference'](tag,name).copy()
        sc.collection.objects.link(ob)
        ob['piece']=name
        ob.location=xyz
        ob.rotation_euler=(0,0,0)
        ob.scale=(1,1,1)
        ob.hide_render=False


def make():
    old=bpy.context.window.scene
    try:
        sc=bpy.data.scenes.new('102 · Onda nella sala')
        bpy.context.window.scene=sc
        room=json.loads((SAVED/'100/bivio.json').read_text(encoding='utf-8'))
        prev=bpy.data.scenes[room['scena']]
        samples(prev,sc)
        bpy.context.view_layer.update()
        report=dict(scena=sc.name,sorgente=fitted(sc,0),ritorno=fitted(sc,1))
        assert report['sorgente']==report['ritorno']
        report['nuvola']=ROOM['reference']('102','NuvolaIngresso').name
        report['modelli']=[json.loads((SAVED/tag/'set.json').read_text())[1] for tag in ('101','102')]
        sc.world=prev.world.copy()
        sc.render.engine='CYCLES'
        sc.cycles.device=prev.cycles.device
        sc.cycles.use_denoising=True
        sc.cycles.max_bounces=5
        sc.cycles.adaptive_threshold=.016
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGB'
        sc.view_settings.view_transform='AgX'
        sc.view_settings.look='AgX - Medium High Contrast'
        sc.view_settings.exposure=-1.05
        for key,(pos,target,mm,_,_) in VIEWS.items():
            data=bpy.data.cameras.new('102 · '+key)
            data.sensor_fit='HORIZONTAL'
            data.clip_start=.01
            cam=bpy.data.objects.new('102 · '+key,data)
            sc.collection.objects.link(cam)
            cam['view']=key
            cam.location=pos
            cam.data.lens=mm
            STUDIO['aim'](cam,Vector(target))
        render(sc,[])
        (OUT/'onda.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        return sc
    finally:
        bpy.context.window.scene=old


def render(sc,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=sc
        # Due luci fotografiche alle uscite, accese per la sola ripresa dei percorsi.
        if not any(o.get('exit_light') for o in sc.objects):
            for side in (-1,1):
                data=bpy.data.lights.new('102 · Taglio sui terminali','AREA')
                data.energy=324
                data.color=(1,.882,.732)
                data.shape='RECTANGLE'
                data.size=3.31
                data.size_y=2.15
                lamp=bpy.data.objects.new(data.name,data)
                sc.collection.objects.link(lamp)
                lamp['exit_light']=True
                lamp.location=(7.60,side*4.52,2.74)
                STUDIO['aim'](lamp,Vector((6.95,side*4.39,0)))
                lamp.visible_glossy=False
        for num in [*shots,None]:
            for lamp in sc.objects:
                if lamp.get('exit_light'):
                    lamp.hide_render=num!=20
            sc.view_settings.exposure={19:-.61,20:-.73,21:-.49}.get(num,-1.05)
            label=next(key for key in VIEWS if not num or key.startswith(f'{num}-'))
            pos,target,lens,w,h=VIEWS[label]
            cam=next(o for o in sc.objects if o.get('view')==label)
            cam.location=pos
            cam.data.lens=lens
            STUDIO['aim'](cam,Vector(target))
            sc.camera=cam
            sc.render.resolution_x,sc.render.resolution_y=w,h
            sc.render.resolution_percentage=33 if num and quick else 100
            sc.cycles.samples=4 if num and quick else 7
            sc.render.filepath=str(OUT/(('prova-' if num and quick else '')+label+'.png'))
            if num:
                bpy.ops.render.render(write_still=True,scene=sc.name)
    finally:
        bpy.context.window.scene=old


def save(sc):
    render(sc,[])
    bpy.data.libraries.write(str(OUT/'Onda.blend'),{sc},fake_user=True,compress=True)


def run(shots=()):
    sc=make()
    save(sc)
    render(sc,shots)
    return sc
