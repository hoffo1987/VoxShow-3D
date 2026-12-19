"""091 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.

Usare da runpy nella sessione collegata. Nessuna scena esistente viene azzerata.
"""
from pathlib import Path
import runpy
import json
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Saved/091'
OUT.mkdir(exist_ok=True,parents=True)
NAME = 'SM_Partitura'
STUDIO = runpy.run_path(str(HERE/'banco_blender.py'))
QA = runpy.run_path(str(HERE/'controllo_partitura.py'))
# Posizioni in metri, focale e dimensioni finali in pixel.
VIEWS = {
    '01-partitura': ((.33,-2.83,.246),(0,-.04,0),62,1740,1220),
    '02-dorso': ((-.67,2.77,.35),(0,0,0),62,1560,1140),
    '03-chiave': ((-.267,-.995,.143),(-.425,-.063,.0),72,1096,1464),
    '04-crome': ((-.383,-.749,.238),(-.083,-.065,.024),65,1352,1128),
    '05-minima': ((.665,-.462,.061),(.462,-.077,-.063),77,1260,1064),
    '06-canne': ((-.015,-.487,.571),(-.211,-.066,.342),62,1324,1040),
    '07-staffa': ((-.114,.166,.369),(-.389,.009,.302),69,1296,1024),
    '08-tampone': ((.341,.227,-.46),(.508,.008,-.36),78,1224,1080),
    '09-taglio': ((-1.11,-1.98,-1.35),(0,-.041,-.06),48,1592,1160),
    '10-parete': ((.956,-5.33,1.58),(.977,.83,1.28),40,1910,1136),
    '11-fronte': ((0,-3.02,0),(0,0,0),65,1780,1208),
    '12-distanziali': ((.822,-.181,.218),(.515,-.057,.072),58,1280,1144),
    '13-angolo': ((.823,-.506,.531),(.61,-.049,.366),72,1176,1208),
    '14-innesto': ((-.13,.036,.311),(-.344,.011,.30),75,1296,1072),
    '15-ficus': ((2.252,-1.698,1.57),(2.433,1.06,1.67),59,1320,1256)
}


def assemble():
    assert bpy.context.mode=='OBJECT'
    paths = sys.path[:]
    try:
        scene = bpy.data.scenes.new("091 · Partitura")
        bpy.context.window.scene = scene
        scene.unit_settings.system='METRIC'
        build = runpy.run_path(str(HERE/(NAME+'.py')))['build']
        build.__globals__['Model'] = STUDIO['private_model']()
        spans = []
        obj = build(NAME, spans)
        for mat in obj.data.materials:
            mat.name = mat.name.replace('083 · ','091 · ')
        (OUT/'parti.json').write_text(json.dumps(spans,indent=1),encoding='utf-8')
        scene['parts']=json.dumps(spans)
        return scene, obj
    finally:
        sys.path[:]=paths


def finish(mat,key):
    match={'MI_Legno':'MI_Noce','MI_Petrolio':'MI_Tela',
           'MI_Ceramica':'MI_Avorio','Fondale':'Sfondo','Muro':'Sfondo'}
    STUDIO['finish'](mat,match.get(key,key))
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    if key=='MI_Legno':
        tint=next(n for n in tree.nodes if n.type=='MIX_RGB')
        tint.inputs[2].default_value=(.469,.228,.105,1)
        mat.diffuse_color=(.469,.228,.105,1)
        bs.inputs['Coat Weight'].default_value=.12
    elif key=='MI_Ottone':
        next(n for n in tree.nodes if n.type=='NORMAL_MAP').inputs[0].default_value=.146
        rough=next(n for n in tree.nodes if n.type=='MATH')
        rough.inputs[1].default_value=.176
        rough.inputs[2].default_value=.212
    recipes={
        'MI_Petrolio':((.008,.076,.083),.875),
        'MI_Tela':((.016,.031,.034),.795),
        'MI_Ceramica':((.921,.811,.608),.326),
        'MI_Ocra':((.958,.339,.023),.349),
        'MI_Argilla':((.149,.033,.014),.336),
        'Muro':((.354,.257,.16),.791),
        'Fondale':((.081,.067,.058),.698)
    }
    if key in recipes:
        color,rough=recipes[key]
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(*color,1)
        bs.inputs['Roughness'].default_value=rough
    if key in ('MI_Petrolio','MI_Tela'):
        noise=next(n for n in tree.nodes if n.type=='TEX_NOISE')
        noise.inputs['Scale'].default_value=1310
        bs.inputs['Sheen Weight'].default_value=.082
        bump=next(n for n in tree.nodes if n.type=='BUMP')
        bump.inputs['Strength'].default_value=.61
        bump.inputs['Distance'].default_value=.000357
        tint=tree.nodes.new('ShaderNodeMixRGB')
        tint.inputs[1].default_value=(*[x*.55 for x in color],1)
        tint.inputs[2].default_value=(*[x*1.25 for x in color],1)
        tree.links.new(noise.outputs[0],tint.inputs[0])
        tree.links.new(tint.outputs[0],bs.inputs['Base Color'])


def stage(s,group=False):
    s.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        s.cycles.device='GPU'
    s.cycles.use_denoising=True
    s.cycles.max_bounces=6
    s.cycles.adaptive_threshold=.016
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.exposure=-1.49 if group else -.75
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - High Contrast'
    s.world=bpy.data.worlds.new("091 · Ambiente")
    s.world.color=(.167,.188,.19)
    def link(label,data,location):
        ob=bpy.data.objects.new('091 · '+label,data)
        s.collection.objects.link(ob)
        ob.location=location
        return ob
    def surface(label,points,position):
        mesh=bpy.data.meshes.new("091 · "+label)
        mesh.from_pydata(points,[],[(0,1,2,3)])
        ob=link(label,mesh,position)
        mat=bpy.data.materials.new('091 · '+label)
        finish(mat,label)
        mesh.materials.append(mat)
        return ob
    if group:
        surface('Fondale',[(-12,-12,0),(12,-12,0),(12,12,0),(-12,12,0)],(0,0,0))
    wall=surface('Muro',[(-10,0,-10),(10,0,-10),(10,0,10),(-10,0,10)],(0,1.13 if group else .02,0))
    wall['wall']=True
    offset=Vector((.82,-.82,1.56)) if group else Vector((0,0,0))
    for label,pos,power,w,h,color in (
        ('Finestra',(-1.64,-2.05,2.24),236,2.19,2.42,(1,.85,.697)),
        ('Lama',(2.29,-.38,.805),119,.55,2.45,(1,.93,.84)),
        ('Riflesso',(1.43,2.27,1.903),247,1.74,2.47,(.81,.902,1)),
        ('Controluce',(-2.04,1.06,1.79),163,1.07,2.11,(1,.737,.517)),
        ('Sotto',(-.24,-1.06,-1.73),69,1.51,1.81,(1,.88,.79)),
        ('Riempimento',(1.01,-3.01,.07),74,1.97,1.91,(.82,.901,1)),
        ('Pannello',(-.48,-1.62,-.159),(63 if group else 24),4.52,.83,(1,.933,.837))):
        data=bpy.data.lights.new(label,'AREA')
        data.shape='RECTANGLE'
        data.energy=power*(2.08 if group else 1)
        data.color=color
        data.size=w
        data.size_y=h
        lamp=link(label,data,Vector(pos)+offset)
        if label=='Pannello':
            lamp.visible_diffuse=False
        elif label=='Riempimento':
            lamp.visible_glossy=False
        STUDIO['aim'](lamp,offset)
    for label,(pos,target,lens,w,h) in VIEWS.items():
        if group != label.startswith(('10','15')):
            continue
        data=bpy.data.cameras.new(label)
        data.lens=lens
        data.clip_start=.002
        data.sensor_fit='HORIZONTAL'
        cam=link(label,data,pos)
        cam['view']=label
        STUDIO['aim'](cam,target)
    set_view(s,"10-parete" if group else "01-partitura",False)


def set_view(s,label,quick):
    s.camera=next(ob for ob in s.objects if ob.get('view')==label)
    s.render.resolution_x,s.render.resolution_y=VIEWS[label][-2:]
    s.render.resolution_percentage=38 if quick else 100
    s.cycles.samples=4 if quick else 10
    for ob in s.objects:
        if ob.get('wall'):
            ob.hide_render=label[:2] in ('02','07','08','14')
    prefix='sorgente-' if not (s.get('readback') or s.get('counter')) else ''
    s.render.filepath=str(OUT/(prefix+("prova-" if quick else "")+label+".png"))


def pictures(s,numbers,quick=False):
    bpy.context.window.scene=s
    for n in numbers:
        label=next(k for k in VIEWS if k.startswith(f'{n:02}-'))
        set_view(s,label,quick)
        bpy.ops.render.render(write_still=True,scene=s.name)
    set_view(s,"10-parete" if s.get('counter') else "01-partitura",False)


def model(s):
    return next(o for o in s.objects if o.name.startswith(NAME))


def booth(source,readback='090 · Accordo e accoglienza'):
    scene=bpy.data.scenes.new('091 · Partitura e accoglienza')
    scene['counter']=True
    bpy.context.window.scene=scene
    def copy_mesh(obj):
        clone=obj.copy()
        clone.data=obj.data.copy()
        scene.collection.objects.link(clone)
        clone.matrix_world=obj.matrix_world.copy()
        return clone
    panel=copy_mesh(model(source))
    panel.location=(1.9,1.11,1.76)
    props=[copy_mesh(o) for o in bpy.data.scenes[readback].objects if o.name.startswith('SM_')]
    bpy.context.view_layer.update()
    assert len(props)==4
    def bounds(ob):
        points=[ob.matrix_world@v.co for v in ob.data.vertices]
        return tuple(map(min,zip(*points))),tuple(map(max,zip(*points)))
    lo,hi=bounds(panel)
    limits={}
    for ob in props:
        a,b=bounds(ob)
        dist=[round(100*max(u-v,w-t),4) for u,v,w,t in zip(lo,b,a,hi)]
        limits[ob.name]=dist
        assert max(dist)>0
    assert abs(hi[1]-1.13)<1e-6
    (OUT/'banco.json').write_text(json.dumps(limits,indent=1),encoding='utf-8')
    stage(scene,True)
    return scene


def studio(scene,reference=None):
    if reference:
        scene['readback']=True
        for i,mat in enumerate(model(reference).data.materials):
            model(scene).data.materials[i]=mat
    else:
        STUDIO['ensure_maps']()
        for mat in model(scene).data.materials:
            finish(mat,mat.name.split(' · ')[-1].split('.')[0])
    stage(scene)


def save(scene,name):
    bpy.data.libraries.write(str(OUT/(name+'.blend')),{scene},fake_user=True,compress=True)


def run(views=(),comparison=(),counter=None):
    """Ricostruzione e verifica completa. Render opzionali per numero di camera."""
    previous=bpy.context.window.scene
    try:
        scene, obj=assemble()
        studio(scene)
        info=QA['roundtrip'](scene)
        save(scene,'Partitura')
        (OUT/'attiva.txt').write_text(scene.name,encoding='utf-8')
        pictures(scene,[n for n in views if n not in (10,15)])
        readback=bpy.data.scenes[info['scena']]
        bpy.context.window.scene=readback
        studio(readback,scene)
        pictures(readback,comparison)
        if counter or any(i in views for i in (10,15)):
            group=booth(readback,counter or '090 · Accordo e accoglienza')
            (OUT/'gruppo.txt').write_text(group.name,encoding='utf-8')
            if any(i in views for i in (10,15)):
                pictures(group,[n for n in views if n in (10,15)])
        return info
    finally:
        bpy.context.window.scene=previous
