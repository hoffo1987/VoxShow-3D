"""087 · Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.
Controlli di ingombro delle due piante in posa, ciascuna dalla parte del foyer che le compete.
"""
import json
from pathlib import Path
import runpy
from math import radians
import bpy
from mathutils import Matrix

HERE=Path(__file__).resolve().parent
SAVED=HERE.parent/'Saved'
SET=runpy.run_path(str(HERE/'felce_blender.py'))
VIEWS={
    87:[('15-lettura',(2.30,-4.76,1.97),(.55,-.14,.536),46,2016,1136),
        ('16-pianta',(.564,-.355,5.63),(.564,-.35,.55),45,1952,1184)],
    88:[('17-accoglienza',(2.81,-6.321,2.52),(1.274,.175,.84),44,2112,1144),
        ('18-pianta',(1.254,.105,7.36),(1.254,.11,.73),43,1952,1120)]}


def copy_group(s,origin,mat):
    items=[]
    for o in origin.objects:
        if not o.name.startswith(('SM_','UCX_')):
            continue
        dup=o.copy()
        dup.data=o.data.copy()
        s.collection.objects.link(dup)
        dup.matrix_world=mat@o.matrix_world
        items.append(dup)
    return items


def assemble(number):
    old=bpy.context.window.scene
    out=SAVED/f'{number:03d}'
    try:
        # Blender guarda la facciata dell'arredo principale, con +Y sul retro.
        if number==87:
            record=json.loads((out/'esportazione.json').read_text(encoding="utf-8"))
            plant=bpy.data.scenes[record['scena']]
            pair=bpy.data.scenes[(SAVED/'085/coppia.txt').read_text(encoding="utf-8")]
            pose=(1.78,-.04,0)
            angle=35
            counts=(7,2)
            title='087 · Felce e salotto'
        else:
            assert number==88
            record=json.loads((out/'misure.json').read_text(encoding="utf-8"))
            plant=bpy.data.scenes[record['scena_fbx']]
            pair=bpy.data.scenes['083 + 084 · Foyer']
            pose=(3.10,.47,0)
            angle=180-148
            counts=(2,1)
            title='088 · Ficus e accoglienza'
        s=bpy.data.scenes.new(title)
        bpy.context.window.scene=s
        a=copy_group(s,pair,Matrix.Identity(4))
        b=copy_group(s,plant,Matrix.Translation(pose)@Matrix.Rotation(radians(angle),4,'Z'))
        bpy.context.view_layer.update()
        def physical(group,hull):
            return [ob for ob in group if ob.name.startswith('UCX_')==hull]
        assert tuple(len(physical(t,True)) for t in (a,b))==counts
        assert len(physical(a,False))==2
        main,=physical(b,False)
        if number==87:
            src=bpy.data.scenes[(out/'studio.txt').read_text(encoding="utf-8")]
            fern,=[ob for ob in src.objects if ob.name.startswith('SM_Felce')]
            for i,material in enumerate(fern.data.materials):
                main.data.materials[i]=material
        # Un piano normale ad X separa interamente i triangoli, comprese le collisioni.
        def interval(ob):
            vertices=[ob.matrix_world@v.co for v in ob.data.vertices]
            return min(p.x for p in vertices),max(p.x for p in vertices),min(p.z for p in vertices)
        bounds={o:interval(o) for o in a+b}
        def gap(lhs,rhs):
            return round(100*(min(bounds[o][0] for o in rhs)-max(bounds[o][1] for o in lhs)),4)
        offsets={o.name.split('.')[0]:round(bounds[o][2]*100,4) for o in physical(a+b,False)}
        clear={o.name.split('.')[0]:gap([o],[main]) for o in physical(a,False)}
        clear['convessi']=gap(physical(a,True),physical(b,True))
        clear['tutti']=gap(a,b)
        assert min(clear.values())>0
        assert all(abs(z-(104 if 'Lampada' in k else 0))<.001 for k,z in offsets.items())
        data=dict(scena=s.name,quote_cm=offsets,margini_x_cm=clear,convessi=counts)
        SET['setup'](s,main,False)
        for ob in s.objects:
            if ob.get("underside"):
                ob.hide_render=True
            if ob.type=='LIGHT' and 'Lama' in ob.name:
                ob.location.x+=.85 if number==87 else 1.94
                ob.data.energy=109
                SET['base']['aim'](ob,(pose[0],pose[1],1.))
        extra=bpy.data.lights.new('Luce di lettura','AREA')
        extra.energy=117 if number==87 else 178
        extra.size=2.27
        lamp=bpy.data.objects.new('Luce di lettura',extra)
        s.collection.objects.link(lamp)
        lamp.location=(pose[0]-.21,-1.62,2.92)
        SET['base']['aim'](lamp,(pose[0],pose[1],1.))
        for key,origin,target,lens,w,h in VIEWS[number]:
            data_cam=bpy.data.cameras.new(key)
            cam=bpy.data.objects.new(key,data_cam)
            cam['set_view']=key
            s.collection.objects.link(cam)
        (out/'insieme.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
        return data
    finally:
        bpy.context.window.scene=old


def shoot(number,quick=True):
    old=bpy.context.window.scene
    out=SAVED/f'{number:03d}'
    try:
        name=json.loads((out/'insieme.json').read_text(encoding='utf-8'))['scena']
        s=bpy.data.scenes[name]
        bpy.context.window.scene=s
        s.view_settings.exposure=-.52 if number==87 else -.39
        for key,origin,target,lens,w,h in reversed(VIEWS[number]):
            cam=next(o for o in s.objects if o.get('set_view')==key)
            cam.location=origin
            cam.data.lens=lens
            cam.data.sensor_fit='HORIZONTAL'
            SET['base']['aim'](cam,target)
            if 'pianta' in key:
                cam.rotation_euler=(0,0,0)
                cam.data.type='ORTHO'
                cam.data.ortho_scale=3.91 if number==87 else 5.29
            s.camera=cam
            s.render.resolution_x=w
            s.render.resolution_y=h
            s.render.resolution_percentage=33 if quick else 100
            s.cycles.samples=4 if quick else 20
            s.render.filepath=str(out/(('prova-' if quick else '')+key+'.png'))
            assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=name)
        if not quick:
            bpy.data.libraries.write(str(out/'Insieme.blend'),{s},fake_user=True,compress=True)
    finally:
        bpy.context.window.scene=old
