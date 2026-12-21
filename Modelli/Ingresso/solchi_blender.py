"""092 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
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
from math import pi
from mathutils import Vector

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Saved/092'
OUT.mkdir(exist_ok=True,parents=True)
NAME = 'SM_Solchi'
STUDIO = runpy.run_path(str(HERE/'banco_blender.py'))

DETAIL=runpy.run_path(str(HERE/'partitura_blender.py'))

# Posizioni in metri, focale e dimensioni finali in pixel.
VIEWS={
    '01-disco': (0,(.354,-2.14,.278),(0,-.045,0),67,1456,1456),
    '02-etichetta': (0,(-.19,-.692,.122),(0,-.056,0),63,1220,1170),
    '03-solchi': (0,(.064,-.443,.476),(.246,-.05,.15),63,1232,1128),
    '04-bordo': (0,(.724,-.326,.024),(.44,-.039,.165),62,1136,1208),
    '05-dorso': (0,(-.49,2.25,.214),(0,0,0),68,1296,1296),
    '06-staffa': (0,(.029,.056,.335),(-.132,.010,.304),53,1120,900),
    '07-piede': (0,(-.022,.222,-.34),(-.238,.01,-.32),77,1140,966),
    '08-quattro': (1,(0,-4.41,.14),(0,-.025,0),62,1736,1116),
    '09-sei': (-1,(0,-4.41,.14),(0,-.025,0),62,1736,1116),
    '10-portone': (1,(.415,-1.62,.08),(.28,-.04,0),72,1176,1364),
    '11-maniglie': (-1,(-.618,-.557,.07),(-.279,-.052,-.012),65,1232,1256),
    '12-freccia': (-1,(.229,-1.066,.294),(.726,-.036,0),52,1424,1072),
    '13-tacche': (1,(.754,-.827,.237),(.969,-.021,.024),68,1112,1144),
    '14-retro': (1,(-.667,4.52,.496),(0,.006,0),62,1568,1040),
    '15-profilo': (-1,(2.274,-2.687,-1.26),(.232,-.014,-.01),48,1512,1100),
    '16-incastro': (-1,(1.025,.082,.532),(.868,.012,.503),64,1196,1104),
    '17-incisione': (0,(-.31,-.295,-.272),(-.201,-.055,-.113),68,1240,1056),
    '18-serratura': (1,(.395,-.424,-.331),(.384,-.05,-.255),71,1112,990),
}


def assemble():
    assert bpy.context.mode=='OBJECT'
    paths = sys.path[:]
    try:
        scene = bpy.data.scenes.new("092 · Solchi")
        bpy.context.window.scene = scene
        scene.unit_settings.system='METRIC'
        build = runpy.run_path(str(HERE/(NAME+'.py')))['build']
        build.__globals__['Model'] = STUDIO['private_model']()
        spans = []
        obj = build(NAME, spans)
        for mat in obj.data.materials:
            mat.name = mat.name.replace('083 · ','092 · ')
        (OUT/'parti.json').write_text(json.dumps(spans,indent=1),encoding='utf-8')
        scene['parts']=json.dumps(spans)
        return scene, obj
    finally:
        sys.path[:]=paths


def finish(mat,key):
    DETAIL['finish'](mat,{'MI_Opale':'MI_Avorio','Piastra':'Muro'}.get(key,key))
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    recipes={
        'MI_Metallo':((.012,.017,.024),.204),
        'MI_Argilla':((.39,.043,.009),.284),
        'MI_Tela':((.009,.033,.036),.754),
        'Piastra':((.044,.035,.026),.732),
        'MI_Opale':((.074,.301,.274),.18),
        'MI_Ocra':((.877,.247,.014),.219)
    }
    if key in recipes:
        color,rough=recipes[key]
        bs.inputs['Base Color'].default_value=mat.diffuse_color=(*color,1)
        bs.inputs['Roughness'].default_value=rough
    if key=='MI_Opale':
        bs.inputs['Emission Color'].default_value=(.16,.63,.57,1)
        bs.inputs['Emission Strength'].default_value=.136
        bs.inputs['Coat Weight'].default_value=.54
        bs.inputs['Coat Roughness'].default_value=.124
    if key=='MI_Metallo':
        # Il centro delle tracce è decentrato rispetto al perno della mesh.
        nodes=tree.nodes
        coord=next(n for n in nodes if n.type=='TEX_COORD')
        delta=nodes.new('ShaderNodeVectorMath')
        delta.operation='SUBTRACT'
        delta.inputs[1].default_value=(-1.53,3.08,1.74)
        tree.links.new(coord.outputs['Object'],delta.inputs[0])
        cross=nodes.new('ShaderNodeVectorMath')
        cross.operation='CROSS_PRODUCT'
        tree.links.new(delta.outputs[0],cross.inputs[0])
        cross.inputs[1].default_value=(0,1,0)
        tangent=nodes.new('ShaderNodeVectorTransform')
        tangent.vector_type='VECTOR'
        tangent.convert_from='OBJECT'
        tangent.convert_to='WORLD'
        tree.links.new(cross.outputs[0],tangent.inputs[0])
        tree.links.new(tangent.outputs[0],bs.inputs['Tangent'])
        bs.inputs['Metallic'].default_value=.47
        bs.inputs['Anisotropic'].default_value=.76
        bs.inputs['Coat Weight'].default_value=.175
        bs.inputs['Coat Roughness'].default_value=.19
        bump=next(n for n in nodes if n.type=='BUMP')
        bump.inputs['Strength'].default_value=.038


def stage(s,side):
    s.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        s.cycles.device='GPU'
    s.cycles.use_denoising=True
    s.cycles.max_bounces=6
    s.cycles.adaptive_threshold=.016
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.exposure=-.87
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - High Contrast'
    s.world=bpy.data.worlds.new("092 · Ambiente")
    s.world.color=(.167,.188,.19)
    def link(label,data,location):
        ob=bpy.data.objects.new('092 · '+label,data)
        s.collection.objects.link(ob)
        ob.location=location
        return ob
    def surface(label,points,position):
        mesh=bpy.data.meshes.new("092 · "+label)
        mesh.from_pydata(points,[],[(0,1,2,3)])
        ob=link(label,mesh,position)
        mat=bpy.data.materials.new('092 · '+label)
        finish(mat,label)
        mesh.materials.append(mat)
        return ob
    if side:
        width,height=1.235,.765
        plate=surface('Piastra',[(-width,0,-height),(width,0,-height),
                      (width,0,height),(-width,0,height)],(0,.02,0))
        plate['wall']=True
    wall=surface('Muro',[(-10,0,-10),(10,0,-10),(10,0,10),(-10,0,10)],
                 (0,.05 if side else .02,0))
    wall['wall']=True
    offset=Vector((0,0,0))
    for label,pos,power,w,h,color in (
        ('Finestra',(-1.64,-2.05,2.24),236,2.19,2.42,(1,.85,.697)),
        ('Lama',(2.29,-.38,.805),119,.55,2.45,(1,.93,.84)),
        ('Riflesso',(1.43,2.27,1.903),247,1.74,2.47,(.81,.902,1)),
        ('Controluce',(-2.04,1.06,1.79),163,1.07,2.11,(1,.737,.517)),
        ('Sotto',(-.24,-1.06,-1.73),69,1.51,1.81,(1,.88,.79)),
        ('Riempimento',(1.01,-3.01,.07),74,1.97,1.91,(.82,.901,1)),
        ('Pannello',(-.91,-1.62,.054),(23 if side else 17),2.2,.26,(1,.933,.837))):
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
        if label=='Pannello' and not side:
            lamp.rotation_euler.rotate_axis('Z',.58)
    for label,(idx,pos,target,lens,w,h) in VIEWS.items():
        if side!=idx:
            continue
        data=bpy.data.cameras.new(label)
        data.lens=lens
        data.clip_start=.002
        data.sensor_fit='HORIZONTAL'
        cam=link(label,data,pos)
        cam['view']=label
        STUDIO['aim'](cam,target)
    set_view(s,{0:'01-disco',1:'08-quattro',-1:'09-sei'}[side],False)


def set_view(s,label,quick):
    s.camera=next(ob for ob in s.objects if ob.get('view')==label)
    s.render.resolution_x,s.render.resolution_y=VIEWS[label][-2:]
    s.render.resolution_percentage=36 if quick else 100
    s.cycles.samples=4 if quick else 10
    for ob in s.objects:
        if ob.get('wall'):
            ob.hide_render=label[:2] in ('05','06','07','14','16')
    s.render.filepath=str(OUT/(("prova-" if quick else "")+label+".png"))


def pictures(studios,numbers,quick=False):
    for n in numbers:
        label=next(k for k in VIEWS if k.startswith(f'{n:02}-'))
        side=VIEWS[label][0]
        s=studios[side]
        bpy.context.window.scene=s
        set_view(s,label,quick)
        bpy.ops.render.render(write_still=True,scene=s.name)
        set_view(s,{0:'01-disco',1:'08-quattro',-1:'09-sei'}[side],False)


def model(s):
    return next(o for o in s.objects if o.name.startswith(NAME))


def prepare(source,reference=None):
    if reference:
        for i,mat in enumerate(model(reference).data.materials):
            model(source).data.materials[i]=mat
    else:
        STUDIO['ensure_maps']()
        for mat in model(source).data.materials:
            finish(mat,mat.name.split(' · ')[-1].split('.')[0])


def studios(source):
    views={}
    for side,group in ((0,'Disco'),(1,'Quattro tacche'),(-1,'Sei tacche')):
        sc=bpy.data.scenes.new('092 · '+group)
        bpy.context.window.scene=sc
        obj=model(source).copy()
        sc.collection.objects.link(obj)
        if side:
            obj.rotation_euler.z=-pi/2
            obj.location=(-4.55*side,3.81,-1.61)
        else:
            obj.location=(1.53,-3.08,-1.74)
        bpy.context.view_layer.update()
        stage(sc,side)
        views[side]=sc
    return views


def placement(source):
    """Riscontro sulla pianta. Le due strutture esistenti sono solo riferimenti temporanei."""
    from mathutils.bvhtree import BVHTree
    scene=bpy.data.scenes.new("092 · Posa sul portale")
    bpy.context.window.scene=scene
    obj=model(source).copy()
    scene.collection.objects.link(obj)
    def reference(name):
        paths=sys.path[:]
        try:
            build=runpy.run_path(str(HERE/(name+'.py')))['build']
            build.__globals__['Model']=STUDIO['private_model']()
            ob=build(name)
        finally:
            sys.path[:]=paths
        for mat in ob.data.materials:
            mat.name=mat.name.replace('083 · ','092 · Riferimento · ')
            finish(mat,mat.name.split(' · ')[-1].split('.')[0])
        return ob
    arch=reference('SM_Imbotte')
    arch.location=(3.66,0,0)
    arch.rotation_euler.z=-pi/2
    fins=reference('SM_Quinte')
    bpy.context.view_layer.update()
    def tree(ob):
        mesh=ob.data
        mesh.calc_loop_triangles()
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in mesh.vertices],
             [tuple(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
    master=tree(obj)
    report={}
    surroundings=[arch,fins]
    for o in bpy.data.scenes['089 · Sul divano.001'].objects:
        if o.name.startswith('SM_'):
            ob=o.copy()
            scene.collection.objects.link(ob)
            ob.location+=Vector((1.07,2.65,0))
            surroundings.append(ob)
    bpy.context.view_layer.update()
    for ob in surroundings:
        collision=master.overlap(tree(ob))
        assert not collision,(ob.name,collision[:3])
        report[ob.name]=len(collision)
    (OUT/'posa.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    sc=scene
    sc.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        sc.cycles.device='GPU'
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=5
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - High Contrast'
    sc.view_settings.exposure=-.52
    sc.world=bpy.data.worlds.new('092 · Posa')
    sc.world.color=(.17,.155,.14)
    def link(label,data,pos):
        ob=bpy.data.objects.new('092 · '+label,data)
        sc.collection.objects.link(ob)
        ob.location=pos
        return ob
    def board(key,pos,dims):
        m=STUDIO['private_model']()()
        m.box('MI_Tela',tuple(v*100 for v in pos),tuple(v*100 for v in dims))
        o=m.finish('092 · '+key,24)
        mat=o.data.materials[0]
        mat.name='092 · '+key
        finish(mat,key)
    for sign in (-1,1):
        board('Muro',(3.66,sign*4.75,1.6),(.2,4.52,3.2))
        board('Piastra',(3.775,sign*4.55,1.61),(.03,2.47,1.53))
        board('Muro',(0,sign*3.2,1.6),(7.12,.2,3.2))
    board('Fondale',(3.66,0,2.93),(.205,5.4,.54))
    board('Fondale',(0,0,-.05),(16,14,.1))
    board('Muro',(-3.66,0,1.6),(.2,6.2,3.2))
    def light(pos,target,power,width,height,color):
        data=bpy.data.lights.new('Appoggio','AREA')
        data.shape='RECTANGLE'
        data.energy=power
        data.color=color
        data.size=width
        data.size_y=height
        lamp=link('Luce',data,pos)
        STUDIO['aim'](lamp,target)
    for sign in (-1,1):
        light((5.2,sign*4.02,2.8),(3.8,sign*4.55,1.52),116,2.11,1.64,(1,.84,.64))
        light((6.41,sign*4.55,1.38),(3.8,sign*4.55,1.61),66,3.74,1.2,(1,.92,.78))
    light((5.84,.4,2.72),(3.74,0,1.52),286,4.33,1.55,(1,.93,.8))
    light((.22,-.13,2.78),(-.38,.13,1.14),392,3.64,2.84,(1,.81,.62))
    light((-1.87,1.51,2.68),(-1.53,3.04,1.68),163,2.26,1.32,(1,.88,.72))
    light((1.54,1.49,2.63),(1.01,3,1.57),149,2.83,1.98,(1,.94,.85))
    data=bpy.data.cameras.new('Lago')
    data.lens=34
    lake=link('Lago',data,(.13,-2.973,1.47))
    lake['group']='20-salotto'
    STUDIO['aim'](lake,(.176,2.86,1.365))
    data=bpy.data.cameras.new('Rientro')
    data.type='ORTHO'
    data.ortho_scale=12.78
    data.clip_start=2.68
    cam=link('Rientro',data,(7.1,0,1.6))
    STUDIO['aim'](cam,(3.66,0,1.6))
    cam['group']='19-rientro'
    scene.camera=cam
    return scene


def passage(scene,quick=False,n=19):
    bpy.context.window.scene=scene
    scene.camera=next(o for o in scene.objects if o.get('group','').startswith(str(n)))
    scene.render.resolution_x,scene.render.resolution_y=(3376,826) if n==19 else (1944,1192)
    scene.render.resolution_percentage=33 if quick else 100
    scene.view_settings.exposure=-.73 if n==19 else -.90
    scene.cycles.samples=4 if quick else 10
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath=str(OUT/(('prova-' if quick else '')+scene.camera['group']+'.png'))
    bpy.ops.render.render(write_still=True,scene=scene.name)


def archive(source,readback,views,room):
    names=[s.name for s in (source,readback,*views.values())]
    (OUT/'set.json').write_text(json.dumps(names),encoding='utf-8')
    bpy.data.libraries.write(str(OUT/'Solchi.blend'),{source,readback,*views.values(),room},
                             fake_user=True,compress=True)


def run(views=()):
    previous=bpy.context.window.scene
    try:
        s,obj=assemble()
        prepare(s)
        audit=runpy.run_path(str(HERE/'controllo_solchi.py'))
        info=audit['roundtrip'](s)
        fb=bpy.data.scenes[info['scena']]
        prepare(fb,s)
        shots=studios(fb)
        room=placement(fb)
        archive(s,fb,shots,room)
        pictures(shots,[n for n in views if n<19])
        for n in views:
            if n in (19,20):
                passage(room,n=n)
        return info
    finally:
        bpy.context.window.scene=previous
