"""093 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Studio fotografico comune alle insegne. Le distanze delle camere sono in metri.
"""
import bpy
import runpy
import sys
import json
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
STUDIO=runpy.run_path(str(HERE/'banco_blender.py'))
BASE=runpy.run_path(str(HERE/'partitura_blender.py'))


def assemble(name,out,number):
    assert bpy.context.mode=='OBJECT'
    paths=sys.path[:]
    try:
        s=bpy.data.scenes.new(str(number)+' · '+name[3:])
        bpy.context.window.scene=s
        build=runpy.run_path(str(HERE/(name+'.py')))['build']
        build.__globals__['Model']=STUDIO['private_model']()
        spans=[]
        ob=build(name,spans)
        for mat in ob.data.materials:
            mat.name=mat.name.replace('083 · ',str(number)+' · ')
        (out/'parti.json').write_text(json.dumps(spans,indent=1),encoding='utf-8')
        s['parts']=json.dumps(spans)
        return s,ob
    finally:
        sys.path[:]=paths


def finish(mat,key):
    BASE['finish'](mat,{'MI_InOnda':'MI_Argilla','Muro':'MI_Petrolio'}.get(key,key))
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    if key=='MI_Metallo':
        bs.inputs['Base Color'].default_value=(.092,.074,.053,1)
        bs.inputs['Roughness'].default_value=.372
    if key=='Muro':
        tint=next(n for n in tree.nodes if n.type=='MIX_RGB')
        tint.inputs[1].default_value=(.006,.032,.043,1)
        tint.inputs[2].default_value=(.019,.096,.103,1)
        return
    palette={
        'MI_Ceramica':((.802,.69,.50),.235,.06),
        'MI_Avorio':((.87,.745,.546),.263,.08),
        'MI_Ocra':((.96,.367,.027),.245,.19),
        'MI_InOnda':((.592,.009,.004),.198,.25),
    }
    if key in palette:
        color,rough,glow=palette[key]
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(*color,1)
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Coat Weight'].default_value=.48
        bs.inputs['Coat Roughness'].default_value=.132
        bs.inputs['Emission Color'].default_value=(*color,1)
        bs.inputs['Emission Strength'].default_value=glow
        for n in tree.nodes:
            if n.type=='BUMP':
                n.inputs['Strength'].default_value=.049


def stage(s,depth,views):
    s.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        s.cycles.device='GPU'
    s.cycles.use_denoising=True
    s.cycles.max_bounces=6
    s.cycles.adaptive_threshold=.016
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.exposure=-1.05
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - High Contrast'
    s.world=bpy.data.worlds.new("Setto · Ambiente")
    s.world.color=(.167,.188,.19)
    def link(label,data,location):
        ob=bpy.data.objects.new('Setto · '+label,data)
        s.collection.objects.link(ob)
        ob.location=location
        return ob
    def surface(label,points,position):
        mesh=bpy.data.meshes.new("Setto · "+label)
        mesh.from_pydata(points,[],[(0,1,2,3)])
        ob=link(label,mesh,position)
        mat=bpy.data.materials.new('Setto · '+label)
        finish(mat,label)
        mesh.materials.append(mat)
        return ob
    wall=surface('Muro',[(-10,0,-10),(10,0,-10),(10,0,10),(-10,0,10)],(0,depth/100,0))
    wall['wall']=True
    offset=Vector((0,0,0))
    for label,pos,power,w,h,color in (
        ('Finestra',(-1.64,-2.05,2.24),236,2.19,2.42,(1,.85,.697)),
        ('Lama',(2.29,-.38,.805),119,.55,2.45,(1,.93,.84)),
        ('Schiarita',(.42,1.53,.39),175,1.35,1.82,(1,.897,.798)),
        ('Riflesso',(1.43,2.27,1.903),247,1.74,2.47,(.81,.902,1)),
        ('Controluce',(-2.04,1.06,1.79),163,1.07,2.11,(1,.737,.517)),
        ('Sotto',(-.24,-1.06,-1.73),69,1.51,1.81,(1,.88,.79)),
        ('Riempimento',(1.01,-3.01,.07),74,1.97,1.91,(.82,.901,1)),
        ('Pannello',(-.91,-1.62,.054),15,2.2,.26,(1,.933,.837))):
        data=bpy.data.lights.new(label,'AREA')
        data.shape='RECTANGLE'
        data.energy=power
        data.color=color
        data.size=w
        data.size_y=h
        lamp=link(label,data,Vector(pos)+offset)
        if label=='Pannello':
            lamp.visible_diffuse=False
        elif label=='Riempimento':
            lamp.visible_glossy=False
        STUDIO['aim'](lamp,offset)
        if label=='Pannello':
            lamp.rotation_euler.rotate_axis('Z',.58)
    for label,(pos,target,lens,w,h) in views.items():
        data=bpy.data.cameras.new(label)
        data.lens=lens
        data.clip_start=.001
        data.sensor_fit='HORIZONTAL'
        cam=link(label,data,pos)
        cam['view']=label
        STUDIO['aim'](cam,target)


def setup(s,name,depth,views,source=None):
    def item(scene):
        return next(ob for ob in scene.objects if ob.name.startswith(name))
    model=item(s)
    if source:
        for i,mat in enumerate(item(source).data.materials):
            model.data.materials[i]=mat
        s['readback']=True
    else:
        STUDIO['ensure_maps']()
        for mat in model.data.materials:
            finish(mat,mat.name.split(' · ')[-1].split('.')[0])
    stage(s,depth,views)


def pictures(s,numbers,views,rear,out,quick=False):
    bpy.context.window.scene=s
    def select(n,preview):
        label=next(k for k in views if k.startswith(f'{n:02}-'))
        s.camera=next(ob for ob in s.objects if ob.get('view')==label)
        s.render.resolution_x,s.render.resolution_y=views[label][-2:]
        s.render.resolution_percentage=34 if preview else 100
        s.cycles.samples=4 if preview else 10
        for ob in s.objects:
            if ob.get('wall'):
                ob.hide_render=n in rear
        prefix='' if s.get('readback') else 'sorgente-'
        s.render.filepath=str(out/(prefix+('prova-' if preview else '')+label+'.png'))
    for i in numbers:
        select(i,quick)
        bpy.ops.render.render(write_still=True,scene=s.name)
    select(1,False)


def save(out,title,scenes):
    (out/'set.json').write_text(json.dumps([s.name for s in scenes]),encoding='utf-8')
    bpy.data.libraries.write(str(out/(title+'.blend')),set(scenes),fake_user=True,compress=True)
