"""101 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Riprese del pavimento esportato. Le dimensioni del materiale seguono VoxFoyer.
"""
import bpy
import json
import runpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/101'
OUT.mkdir(exist_ok=True,parents=True)
SET=runpy.run_path(str(HERE/'studio_setto.py'))
BASE=SET['STUDIO']
NAME='SM_Seminato'
VIEWS={
    '01-pavimento': ((0,-3.35,6.51),(0,0,0),36,1856,1024),
    '02-pianta': ((2.163,0,15),(2.163,0,0),-11.82,1760,1424),
    '03-onda': ((-.377,-.912,.981),(.075,.054,0),52,1384,1064),
    '04-stella': ((2.448,.337,.624),(2.35,.72,0),56,1304,1216),
    '05-tessere': ((-3.038,-.882,.457),(-3.135,-1.259,0),53,1272,1184),
    '06-ventaglio': ((2.644,-.581,.897),(2.48,-.093,0),44,1336,1136),
    '07-punti': ((-1.752,-1.547,.76),(-2.024,-.99,0),45,1208,1312),
    '08-giunto': ((1.24,.285,.258),(1.185,.49,0),61,1328,1104),
    '09-bivio': ((2.541,0,4.963),(5.64,0,0),20,1712,1000),
    '10-trama': ((5.148,-2.433,.396),(5.362,-2.712,0),56,1232,1136),
    '11-terminale': ((7.327,3.825,.821),(7.305,4.371,0),54,1368,1112),
    '12-soglia': ((3.502,1.121,.347),(3.748,1.327,0),52,1344,1176),
    '13-fianco': ((-.125,-1.639,.042),(0,-1.47,0),58,1336,1032),
    '14-fondo': ((2.16,-2.51,-12),(2.16,0,0),-12.06,1616,1304)
}


def finish(mat,key):
    if key=='MI_Ottone':
        BASE['finish'](mat,key)
        return
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    connect=tree.links.new
    def node(t):
        return tree.nodes.new('ShaderNode'+t)
    tex=node('TexCoord')
    def coords(scale):
        vec=node('VectorMath')
        vec.operation='MULTIPLY'
        vec.inputs[1].default_value=scale
        connect(tex.outputs['UV'],vec.inputs[0])
        return vec.outputs[0]
    def tint(color,source):
        rgb=node('MixRGB')
        rgb.blend_type='MULTIPLY'
        rgb.inputs[0].default_value=1
        rgb.inputs[2].default_value=(*color,1)
        connect(source,rgb.inputs[1])
        connect(rgb.outputs[0],bs.inputs['Base Color'])
        mat.diffuse_color=(*color,1)
    if key in ('MI_Tela','MI_InOnda','Moquette'):
        color={'MI_Tela':(.017,.068,.071),'MI_InOnda':(.415,.065,.028),'Moquette':(.137,.093,.076)}[key]
        noise=node('TexNoise')
        noise.inputs['Scale'].default_value=745
        noise.inputs['Detail'].default_value=2.2
        connect(coords((1.57,.79,1)),noise.inputs[0])
        bump=node('Bump')
        bump.inputs['Distance'].default_value=.00069
        bump.inputs['Strength'].default_value=.43
        connect(noise.outputs[0],bump.inputs['Height'])
        connect(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.844
        bs.inputs['Sheen Weight'].default_value=.236
        tint(color,noise.outputs[0])
        return
    texture,color,span,rough={
        'MI_Petrolio':('FoyerVerde',(.79,.77,.81),(6.72,3.12),.307),
        'MI_Argilla':('FoyerRosso',(.91,.86,.86),(1.28,1.28),.352),
        'MI_Ocra':('FoyerOnice',(.83,.445,.14),(.76,.76),.264),
        'MI_Avorio':('FoyerOnice',(.881,.921,.998),(.57,.57),.312),
        'Graniglia':('Graniglia',(.62,.60,.57),(2.4,2.4),.325)
    }[key]
    uv=coords((1/span[0],1/span[1],1))
    def sample(kind):
        t=node('TexImage')
        t.image=bpy.data.images.load(str(BASE['MAPS']/f'T_{texture}_{kind}.png'),check_existing=False)
        if kind!='Tinta':
            t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        connect(uv,t.inputs[0])
        return t.outputs[0]
    tint(color,sample('Tinta'))
    gloss=node('Math')
    gloss.operation='MULTIPLY_ADD'
    gloss.inputs[1].default_value=.54
    gloss.inputs[2].default_value=rough-.27
    connect(sample('Ruvido'),gloss.inputs[0])
    connect(gloss.outputs[0],bs.inputs['Roughness'])
    inv=node('VectorMath')
    inv.operation='MULTIPLY_ADD'
    inv.inputs[1].default_value=(1,-1,1)
    inv.inputs[2].default_value=(0,1,0)
    connect(sample('Rilievo'),inv.inputs[0])
    normal=node('NormalMap')
    normal.inputs[0].default_value=.45
    connect(inv.outputs[0],normal.inputs[1])
    connect(normal.outputs[0],bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value=.393


def plane(x0,x1,y0,y1,z,key):
    coords=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
    body=BASE['private_model']()()
    body.vertices=[Vector(v) for v in coords]
    body.face((0,1,2,3),key)
    obj=body.finish('101 · '+key,4)
    layer=obj.data.uv_layers.new(name='Superficie')
    for i,(x,y,_) in enumerate(coords):
        layer.data[i].uv=(x/100,y/100)
    mat=obj.data.materials[0]
    mat.name='101 · '+key
    finish(mat,key)
    return obj


def stage(sc):
    sc.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        sc.cycles.device='GPU'
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4
    sc.cycles.adaptive_threshold=.015
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.44
    sc.world=bpy.data.worlds.new('101 · Studio')
    sc.world.color=(.114,.146,.163)
    def link(key,data,position,target):
        ob=bpy.data.objects.new('101 · '+key,data)
        sc.collection.objects.link(ob)
        ob.location=position
        BASE['aim'](ob,Vector(target))
        return ob
    for key,pos,target,power,w,h,color,glossy in (
        ('Soffitto',(-.35,.11,5.47),(0,0,0),1300,7,5,(1,.926,.864),False),
        ('Luce sul bivio',(5.13,0,4.32),(5.77,0,0),1400,4,8,(1,.902,.791),False),
        ('Taglio',(-4.6,1.51,2.19),(-1.48,0,0),258,.74,5.44,(1,.826,.571),True),
        ('Riflesso',(3.527,2.41,3.31),(1.1,0,0),116,1.11,4.67,(.764,.899,1),True),
        ('Radente',(.554,-3.954,.677),(0,0,0),155,4.41,.647,(1,.809,.59),True),
        ('Sotto',(2.22,0,-4.65),(2.22,0,0),1680,8,7,(1,.924,.835),False)):
        data=bpy.data.lights.new('101 · '+key,'AREA')
        data.shape='RECTANGLE'
        data.energy=power
        data.color=color
        data.size=w
        data.size_y=h
        lamp=link(key,data,pos,target)
        lamp.visible_glossy=glossy
        lamp['underside']=key=='Sotto'
    for key,(pos,target,lens,w,h) in VIEWS.items():
        data=bpy.data.cameras.new('101 · '+key)
        data.clip_start=.001
        data.sensor_fit='HORIZONTAL'
        ob=link(key,data,pos,target)
        ob['view']=key
    plane(-1700,366,-1400,1400,0,'Graniglia')['bed']=True
    plane(366,1760,-1400,1400,0,'Moquette')['bed']=True
    m=BASE['private_model']()()
    m.box('MI_Ottone',(366,0,.1),(4,496,.2))
    beam=m.finish('101 · Soglia',18)
    beam['bed']=True
    finish(beam.data.materials[0],'MI_Ottone')


def pictures(sc,shots,quick=False):
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=sc
        if not any(o.get('end_light') for o in sc.objects):
            for side in (-1,1):
                data=bpy.data.lights.new('101 · Punti finali','AREA')
                data.color=(1,.904,.828)
                data.shape='RECTANGLE'
                data.size=3.62
                data.size_y=2.76
                lamp=bpy.data.objects.new(data.name,data)
                sc.collection.objects.link(lamp)
                lamp['end_light']=True
                lamp['underside']=False
                lamp.location=(7.51,side*4.64,2.52)
                BASE['aim'](lamp,Vector((6.95,side*4.09,0)))
                lamp.visible_glossy=False
        for num in [*shots,None]:
            label=next(key for key in VIEWS if not num or key.startswith(f'{num:02}-'))
            pos,target,lens,w,h=VIEWS[label]
            cam=next(o for o in sc.objects if o.get('view')==label)
            cam.location=pos
            BASE['aim'](cam,Vector(target))
            if lens<0:
                cam.data.type='ORTHO'
                cam.data.ortho_scale=-lens
            else:
                cam.data.type='PERSP'
                cam.data.lens=lens
            for ob in sc.objects:
                if ob.get('bed'):
                    ob.hide_render=num in (2,14)
                if ob.type=='LIGHT':
                    ob.hide_render=ob['underside']!=(num==14)
                    if ob.get('end_light'):
                        ob.hide_render=num not in (2,9)
                        ob.data.energy=810 if num==2 else 350
            sc.view_settings.look='AgX - High Contrast'
            sc.view_settings.exposure={2:-1.25,9:-.57,10:-.38,11:.78,12:-.94,14:.43}.get(num,-1.78)
            sc.world.color={2:(.58,.65,.71),14:(.65,.58,.53)}.get(num,(.114,.146,.163))
            sc.camera=cam
            sc.render.resolution_x,sc.render.resolution_y=w,h
            sc.render.resolution_percentage=33 if num and quick else 100
            sc.cycles.samples=4 if num and quick else 10
            sc.render.filepath=str(OUT/(('prova-' if num and quick else '')+label+'.png'))
            if num:
                bpy.ops.render.render(write_still=True,scene=sc.name)
    finally:
        bpy.context.window.scene=old


def studio(sc,fb):
    original,=sc.objects
    obj,=fb.objects
    for i,mat in enumerate(original.data.materials):
        finish(mat,mat.name.split(' · ')[-1].split('.')[0])
        obj.data.materials[i]=mat
    for scene in (sc,fb):
        bpy.context.window.scene=scene
        stage(scene)
        pictures(scene,[])
    SET['save'](OUT,'Seminato',[sc,fb])


def run(shots=()):
    import sys
    paths=sys.path[:]
    old=bpy.context.window.scene
    try:
        sc,ob=SET['assemble'](NAME,OUT,'101')
        qa=runpy.run_path(str(HERE/'controllo_seminato.py'))
        report=qa['roundtrip'](sc)
        fb=bpy.data.scenes[report['scena']]
        studio(sc,fb)
        qa['inlay_and_doors']()
        pictures(fb,shots)
        return report
    finally:
        bpy.context.window.scene=old
        sys.path[:]=paths
