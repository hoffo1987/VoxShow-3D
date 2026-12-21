"""100 · Prima inventario numerato e totali. Una voce per sessione, fotografie e
brief prima di modellare. Sempre Blender via MCP, anche per le varianti. Ogni parte
da primo piano. Prove UE e in gioco solo a foyer finito e a richiesta esplicita.
Verifica delle due strutture e fotografie di posa con gli altri modelli del foyer.
"""
import bpy
import json
import runpy
import numpy as np
from math import pi
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
SAVED=HERE.parents[1]/'Saved'
OUT=SAVED/'108'
ROOM=runpy.run_path(str(HERE/'controllo_quinte.py'))
SET=runpy.run_path(str(HERE/'portone_blender.py'))
STUDIO=SET['STUDIO']['STUDIO']
VIEWS={
    '19-portale': ((-3.21,0,1.56),(3.66,0,1.49),31,1584,1040),
    '20-rientro': ((7.54,.02,1.60),(3.66,0,1.41),21,1584,1024),
    '21-salotto': ((-.81,-1.614,1.44),(.545,2.52,1.574),24,1488,1096),
    '22-banco': ((-1.345,1.562,1.48),(.505,-2.598,1.516),24,1488,1096),
    '23-spalla': ((6.787,1.605,1.653),(3.73,3.271,1.631),22,1456,1096),
    '24-incontro': ((3.044,-2.415,2.273),(3.541,-2.63,2.495),51,1224,1368),
}


def reference(number,name,index=1):
    names=json.loads((SAVED/number/'set.json').read_text(encoding='utf-8'))
    return next(ob for ob in bpy.data.scenes[names[index]].objects if ob.name.startswith('SM_'+name))


def points(mesh,matrix):
    vertices=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',vertices)
    transform=np.asarray(matrix)
    return vertices.reshape(-1,3)@transform[:3,:3].T+transform[:3,3]


def triangles(mesh,xyz):
    mesh.calc_loop_triangles()
    array=np.empty(3*len(mesh.loop_triangles),dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',array)
    return BVHTree.FromPolygons(xyz.tolist(),array.reshape(-1,3).tolist(),all_triangles=True)


def verify(arch,joinery,props,index):
    # Le scatole disgiunte bastano a escludere l'interferenza.
    # Per quelle che si sovrappongono guardare tutti i triangoli in posa.
    checks={}
    bounds={}
    bvh={}
    meshes={}
    for ob in [arch,joinery,*props]:
        name=ob['piece']
        mesh=ob.data
        version={'Portone':'108','Quinte':'100','Imbotte':'107'}.get(name)
        if version:
            mesh=reference(version,name,index).data
        xyz=points(mesh,ob.matrix_world)
        meshes[name]=(mesh,xyz)
        bounds[name]=(xyz.min(0),xyz.max(0))
    def tree(name):
        if name not in bvh:
            bvh[name]=triangles(*meshes[name])
        return bvh[name]
    for master,targets in (('Imbotte',[joinery,*props]),('Quinte',props)):
        a,b=bounds[master]
        for target in targets:
            key=target['piece']
            c,d=bounds[key]
            gap=float(np.maximum(a-d,c-b).max())
            pair=master+'/'+key
            if gap>1e-5:
                checks[pair]=dict(separazione_minima_mm=round(gap*1000,3))
            else:
                hits=tree(master).overlap(tree(key))
                checks[pair]=dict(intersezioni=len(hits))
                assert not hits,(pair,hits[:5])
    assert len(checks)==35 and 'intersezioni' in checks['Imbotte/Quinte']
    return checks


def motion():
    """Inviluppi conservativi della coppia di ante rispetto alle nuove superfici.
    Un margine per il passo angolare copre anche gli intervalli fra due campioni.
    """
    report={}
    for index,name in enumerate(('sorgente','ritorno')):
        door=points(reference('097','AntaIngresso',index).data,Matrix.Identity(4))*100
        x,y,z=door.T
        radius=float(np.hypot(x,y).max())
        allowance=2*radius*np.sin(np.deg2rad(.5)/4)
        checks={}
        for number,model,transform in (
            ('100','Quinte',Matrix.Identity(4)),
            ('107','Imbotte',Matrix.Translation((3.66,0,0))@Matrix.Rotation(-pi/2,4,'Z'))):
            entries=json.loads((SAVED/number/'parti.json').read_text(encoding='utf-8'))
            pos=points(reference(number,model,index).data,transform)*100
            start=0
            bounds=[]
            for key,stop,_ in entries:
                p=pos[start:stop]
                bounds.append((p.min(0),p.max(0)))
                start=stop
            assert start==len(pos)
            lo,hi=np.array(bounds).transpose(1,0,2)
            for sign in (-1,1):
                minimum=float('inf')
                for i in range(181):
                    t=np.deg2rad(i*.5)
                    c,s=np.cos(t),np.sin(t)
                    ax=-357.55-x*s-y*c
                    ay=sign*(x*c-y*s-102.18)
                    a=(ax.min(),ay.min(),z.min())
                    b=(ax.max(),ay.max(),z.max())
                    gaps=np.maximum(lo-b,a-hi).max(1)
                    if gaps.min()<minimum:
                        minimum=gaps.min()
                        nearest=entries[int(gaps.argmin())][0]
                        angle=i*.5
                assert minimum>allowance
                checks[model+str(sign)]=dict(gruppo=nearest,gradi=angle,
                    margine_minimo_cm=round(float(minimum-allowance),4))
        report[name]=dict(pose_per_anta=181,passo_gradi=.5,
                          riserva_cm=round(allowance,4),limiti=checks)
    assert report['sorgente']==report['ritorno']
    (OUT/'ante-quinte.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report['ritorno']


def architecture():
    # Campioni dei muri e dei rivestimenti già in mappa. Il piano neutro,
    # la copertura e le luci dello studio non entrano negli FBX.
    m=STUDIO['private_model']()()
    m.box('MI_Ceramica',(90,0,-1),(1470,1360,2))
    m.box('MI_Ottone',(366,0,.1),(4,496,.2))
    m.box('Sfondo',(580,0,322),(408,1280,4))
    m.box('Sfondo',(-366,0,271),(20,208,98))
    m.box('Sfondo',(794,0,160),(20,520,320))
    m.box('Sfondo',(-616,0,155),(20,422,310))
    for sign in (-1,1):
        m.box('Sfondo',(580,650*sign,160),(408,20,320))
    for name,pos,size in ROOM['obstacles']():
        key=name.rsplit(' ',1)[0] if name.endswith((' 1',' -1')) else name
        if key in ('nuvola','imbotte','quadrato','traversa sala','traversa bivio'):
            continue
        slot='Sfondo'
        if key in ('cornice','appoggio','testata','noce','zoccolo','setto','testa setto','piede','rientro','fianco','fronte'):
            slot='MI_Noce'
        if key in ('bordo','bordo alto','bordo rientro','filetto','profilo','ottone','oro','lama',
                   'incasso','filo fianco','angolo','fascia','luce setto'):
            slot='MI_Ottone'
        if key in ('lampada','luce','taglio','tubo setto','passaggio','latte','opalino'):
            slot='MI_Opale'
        if key in ('cielo','nero','insegna','pedana') or key.startswith('giunto'):
            slot='MI_Schermo'
        if key=='rovere':
            slot='MI_Legno'
        if key in ('feltro setto','velluto'):
            slot='MI_Petrolio'
        m.box(slot,pos,size)
    ob=m.finish('100 · Campioni della mappa',4000)
    for mat in ob.data.materials:
        mat.name=mat.name.replace('083 · ','100 · Campione · ')
        key=mat.name.split(' · ')[-1].split('.')[0]
        if key in ('MI_Opale','MI_Petrolio','MI_Legno'):
            SET['finish'](mat)
            bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            if key=='MI_Opale':
                bs.inputs['Base Color'].default_value=(1,.76,.44,1)
                bs.inputs['Emission Color'].default_value=(1,.612,.314,1)
                bs.inputs['Emission Strength'].default_value=2.2
        else:
            STUDIO['finish'](mat,key)
    return ob


def backdrop(stage):
    """Tratto di riferimento di ciascun corridoio e fondale fotografico arretrato."""
    m=STUDIO['private_model']()()
    for sign in (-1,1):
        m.box('MI_Noce',(1077.5,460*sign,-1),(505,360,2))
        m.box('Sfondo',(1057,650*sign,160),(546,20,320))
        m.box('Sfondo',(1067,270*sign,160),(526,20,320))
        m.box('Sfondo',(1057,460*sign,322),(546,360,4))
        m.box('Sfondo',(1332,460*sign,160),(4,360,320))
        light=bpy.data.lights.new('100 · Luce di fondo','AREA')
        light.energy=325
        light.size=3.12
        light.color=(.73,.849,1)
        ob=bpy.data.objects.new('100 · Luce di fondo',light)
        stage.collection.objects.link(ob)
        ob.location=(9.374,sign*4.6,2.83)
        STUDIO['aim'](ob,Vector((11.67,sign*4.6,1.1)))
    model=m.finish('100 · Fondale',200)
    for mat in model.data.materials:
        mat.name=mat.name.replace('083 · ','100 · Fondale · ')
        STUDIO['finish'](mat,mat.name.split(' · ')[-1].split('.')[0])
    stage.view_settings.exposure=-.79
    for ob in stage.objects:
        if ob.type=='LIGHT' and ('Rientro' in ob.name or 'Varco' in ob.name):
            ob.data.energy*=1.14
    for key in VIEWS:
        if not any(o.get('view')==key for o in stage.objects):
            data=bpy.data.cameras.new('100 · '+key)
            data.sensor_fit='HORIZONTAL'
            data.clip_start=.016
            cam=bpy.data.objects.new('100 · '+key,data)
            stage.collection.objects.link(cam)
            cam['view']=key


def balance(sc):
    """I due pannelli luminosi devono restare lontani dalle doghe anche in controluce."""
    for ob in sc.objects:
        if ob.type!='LIGHT':
            continue
        if ob.name.startswith(('100 · Salotto','100 · Accoglienza')):
            side=1 if ob.location.y>0 else -1
            ob.location=(.76,side*.82,2.37)
            STUDIO['aim'](ob,Vector((.76,side*3.08,1.49)))
            ob.data.size=3.19
            ob.data.size_y=.82
            ob.data.energy=219
        if ob.name.startswith('100 · Luce di fondo'):
            ob.location.x=8.33
            ob.location.z=2.46
            STUDIO['aim'](ob,Vector((11.67,ob.location.y,2.27)))
            ob.data.size_y=1.18
            ob.data.shape='RECTANGLE'
            ob.data.energy=243
    sc['studio_lights']=2


def setup(stage):
    stage.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        stage.cycles.device='GPU'
    stage.cycles.use_denoising=True
    stage.cycles.max_bounces=5
    stage.cycles.adaptive_threshold=.016
    stage.render.image_settings.file_format='PNG'
    stage.render.image_settings.color_mode='RGB'
    stage.view_settings.view_transform='AgX'
    stage.view_settings.look='AgX - Medium High Contrast'
    stage.view_settings.exposure=-.56
    stage.world=bpy.data.worlds.new('100 · Ambiente')
    stage.world.color=(.145,.192,.212)
    def link(label,data,pos,target):
        o=bpy.data.objects.new('100 · '+label,data)
        stage.collection.objects.link(o)
        o.location=pos
        STUDIO['aim'](o,Vector(target))
        return o
    warm=(1,.777,.53)
    day=(.84,.927,1)
    def light(label,pos,target,energy,w,h,color):
        data=bpy.data.lights.new('100 · '+label,'AREA')
        data.shape='RECTANGLE'
        data.energy=energy
        data.color=color
        data.size=w
        data.size_y=h
        o=link(label,data,pos,target)
        o.visible_glossy=False
    for side in (-1,1):
        light('Sala',(side*1.52,0,2.91),(side*1.56,0,.01),345,3.34,2.54,day)
        light('Salotto' if side>0 else 'Accoglienza',(1.18,side*1.60,2.74),(1.17,side*3.1,1.39),187,2.9,.92,warm)
        light('Rientro',(5.24,side*4.27,2.48),(3.75,side*4.54,1.42),181,2.3,1.2,warm)
        light('Varco',(3.61+side*1.41,0,2.27),(3.66,0,1.58),169,4.72,1.32,warm)
        light('Isole',(.21,side*.77,1.21),(0,side*2.15,3.1),62,4.14,.9,warm)
    light('Marchio',(6.34,0,2.68),(7.81,0,1.61),284,3.9,1.2,warm)
    light('Bivio',(5.68,0,2.86),(5.68,0,.12),387,3.29,3.48,day)
    light('Portone',(-2.31,0,2.39),(-3.53,0,1.45),139,2.51,1.23,warm)
    for key,(pos,target,mm,_,_) in VIEWS.items():
        data=bpy.data.cameras.new('100 · '+key)
        data.lens=mm
        data.sensor_fit='HORIZONTAL'
        data.clip_start=.016
        link(key,data,pos,target)['view']=key


def render(sc,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=sc
        for num in [*shots,None]:
            label=next(key for key in VIEWS if not num or key.startswith(f'{num}-'))
            pos,target,lens,w,h=VIEWS[label]
            cam=next(o for o in sc.objects if o.get('view')==label)
            cam.location=pos
            cam.data.lens=lens
            STUDIO['aim'](cam,Vector(target))
            sc.camera=cam
            sc.render.resolution_x,sc.render.resolution_y=w,h
            sc.render.resolution_percentage=33 if num and quick else 100
            sc.cycles.samples=4 if num and quick else 10
            sc.render.filepath=str(OUT/(('prova-' if num and quick else '')+label+'.png'))
            if num:
                bpy.ops.render.render(write_still=True,scene=sc.name)
    finally:
        bpy.context.window.scene=old


def save(sc):
    render(sc,[])
    bpy.data.libraries.write(str(OUT/'Bivio.blend'),{sc},fake_user=True,compress=True)


def make():
    old=bpy.context.window.scene
    try:
        sc=bpy.data.scenes.new('108 · La sala e il bivio')
        bpy.context.window.scene=sc
        def put(original,key=None,pos=(0,0,0),yaw=0,scale=(1,1,1)):
            ob=original.copy()
            sc.collection.objects.link(ob)
            ob.animation_data_clear()
            ob['piece']=key or original.name.split('.')[0][3:]
            ob.location=pos
            ob.rotation_euler=(0,0,yaw)
            ob.scale=scale
            ob.hide_render=False
            return ob
        arch=put(reference('107','Imbotte'),pos=(3.66,0,0),yaw=-pi/2)
        joinery=put(reference('100','Quinte'))
        props=[put(reference('092','Solchi'))]
        # Le scene di confronto dei primi nove modelli hanno i propri assi
        # al piede del salotto e del banco.
        for group,x,y,yaw in (
            ('089 · Sul divano.001',1.07,2.65,0),
            ('091 · Partitura e accoglienza',1.32,-1.97,pi)):
            frame=Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z')
            for original in bpy.data.scenes[group].objects:
                if original.name.startswith('SM_'):
                    ob=put(original)
                    ob.matrix_world=frame@original.matrix_world
                    props.append(ob)
        for tag,name,x,y,z,k in (
            ('093','VoxShow',7.818,0,1.65,1.03),('094','Caffe',7.8181,1.69,1.66,.571),
            ('095','Pellicola',7.8181,-1.69,1.66,.571)):
            props.append(put(reference(tag,name),pos=(x,y,z),yaw=-pi/2,scale=(k,k,k)))
        props.append(put(reference('108','Portone'),pos=(-3.5145,0,0),yaw=pi/2))
        props.append(put(reference('098','Bussola'),pos=(-6.059,0,0),yaw=pi/2))
        for side in (-1,1):
            props.append(put(reference('097','AntaIngresso'),'Anta'+str(side),
                             (-3.5755,-side*1.0218,0),pi/2,(side,1,1)))
        bpy.context.view_layer.update()
        assert len(props)==17
        result=dict(scena=sc.name)
        for index,label in enumerate(('sorgente','ritorno')):
            result[label]=verify(arch,joinery,props,index)
        assert result['sorgente']==result['ritorno']
        motion()
        architecture()
        setup(sc)
        backdrop(sc)
        balance(sc)
        render(sc,[])
        (OUT/'bivio.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        return sc
    finally:
        bpy.context.window.scene=old
