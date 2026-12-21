"""Cornice, soffitto, binari e posa nella sala. Solo Blender in background."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Saved'/'070'
base=out.parents[1]/'Modelli'
sys.path[:0]=[str(base),str(base/'Stanze')]
if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1:]
import SM_SoffittoStudio as rig

dest=out/'Modello'
dest.mkdir(parents=True,exist_ok=True)
if not all((dest/f'T_{prefix}_{kind}.png').is_file() for prefix in ('NoceLeggio','Officina','ForiStudio')
           for kind in ('Tinta','Rilievo','Ruvido')):
    from finiture_soffitto import textures
    textures(dest)

def assemble(module):
    ranges={}
    obj=module.build(module.__name__,sections=ranges)
    print(obj.name,len(obj.data.loop_triangles),'triangoli',len(obj.data.materials),'materiali',flush=True)
    for collider in list(s.objects):
        if collider.name.startswith('UCX_'):
            bpy.data.objects.remove(collider,do_unlink=True)
    return split(obj,ranges)

def split(whole,ranges):
    name=whole.name
    mesh=whole.data
    root=bpy.data.objects.new('Gruppo',None)
    root.empty_display_size=.06
    s.collection.objects.link(root)
    pieces=[]
    cursor=0
    for label,region in ranges.items():
        first=cursor
        while cursor<len(mesh.polygons) and mesh.polygons[cursor].vertices[0] in region:
            cursor+=1
        faces=[mesh.polygons[k] for k in range(first,cursor)]
        data=bpy.data.meshes.new(label)
        data.from_pydata([mesh.vertices[k].co for k in region],[],
                         [tuple(v-region.start for v in f.vertices) for f in faces])
        slots=sorted({f.material_index for f in faces})
        for slot in slots:
            data.materials.append(mesh.materials[slot])
        uv=data.uv_layers.new(name='Superficie').data
        src=mesh.uv_layers.active.data
        for a,b in zip(faces,data.polygons):
            b.material_index=slots.index(a.material_index)
            b.use_smooth=a.use_smooth
            for i,j in zip(a.loop_indices,b.loop_indices):
                uv[j].uv=src[i].uv
        data.update()
        data.calc_loop_triangles()
        obj=bpy.data.objects.new(label,data)
        s.collection.objects.link(obj)
        obj.parent=root
        pieces.append(obj)
    assert sum(len(o.data.loop_triangles) for o in pieces)==len(mesh.loop_triangles)
    bpy.data.objects.remove(whole,do_unlink=True)
    root.name=name
    return root,pieces

def nodes(mat,prefix,tint,rough,metal):
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*tint,1.)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Specular IOR Level'].default_value=.30
    mat.diffuse_color=(*tint,1.)
    def connect(a,b):mat.node_tree.links.new(a,b)
    def node(t,x,y):
        item=mat.node_tree.nodes.new('ShaderNode'+t)
        item.location=(x,y)
        return item
    uv=node('TexCoord',-1500,0).outputs['UV']
    def tex(kind,y):
        item=node('TexImage',-1230,y)
        path=out/'Modello'/('T_'+prefix+'_'+kind+'.png')
        item.image=bpy.data.images.load(str(path),check_existing=True)
        if kind!='Tinta':item.image.colorspace_settings.name='Non-Color'
        if prefix=='NoceLeggio':item.extension='EXTEND'
        connect(uv,item.inputs[0])
        return item.outputs[0]
    color=node('VectorMath',-710,280);color.operation='MULTIPLY'
    color.inputs[1].default_value=tint
    connect(tex('Tinta',310),color.inputs[0]);connect(color.outputs[0],bs.inputs['Base Color'])
    rg=node('MapRange',-710,-50)
    rg.inputs['To Min'].default_value=rough-.276
    rg.inputs['To Max'].default_value=rough+.274
    connect(tex('Ruvido',-65),rg.inputs[0]);connect(rg.outputs[0],bs.inputs['Roughness'])
    inv=node('VectorMath',-764,-410);inv.operation='MULTIPLY_ADD'
    inv.inputs[1].default_value=(1,-1,1)
    inv.inputs[2].default_value=(0,1,0)
    connect(tex('Rilievo',-426),inv.inputs[0]);nm=node('NormalMap',-469,-374)
    nm.inputs['Strength'].default_value=.38 if prefix=='Officina' else 1.05
    connect(inv.outputs[0],nm.inputs['Color']);connect(nm.outputs[0],bs.inputs['Normal'])
    if mat.name==rig.WOOD:
        bs.inputs['Coat Weight'].default_value=.09
        bs.inputs['Coat Roughness'].default_value=.376


s.world=bpy.data.worlds.new("Luce ambiente")
def studio_mat(label, rgb):
    material=bpy.data.materials.new(label)
    material.diffuse_color=(*rgb,1)
    shader=material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1)
    shader.inputs['Roughness'].default_value=.87
    return material
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,position,energy,size,color,look):
    bpy.ops.object.light_add(type='AREA',location=position)
    o=bpy.context.object
    o.name=name
    o.data.shape='DISK'
    o.data.size=size
    o.data.energy=energy
    o.data.color=color
    o.visible_glossy=False
    o.visible_transmission=False
    aim(o,look)
    return o
def strip(name,pos,energy,width,height,tint,look):
    o=light(name,pos,energy,width,tint,look)
    o.data.shape='RECTANGLE'
    o.data.size_y=height
    return o



wall=studio_mat('Ardesia',(.031,.059,.071))
w=wall.node_tree
coord=w.nodes.new('ShaderNodeTexCoord')
rough=w.nodes.new('ShaderNodeTexNoise')
rough.inputs['Scale'].default_value=717
bump=w.nodes.new('ShaderNodeBump')
bump.inputs['Distance'].default_value=.000714
bump.inputs['Strength'].default_value=.393
w.links.new(coord.outputs['Object'],rough.inputs['Vector'])
w.links.new(rough.outputs[0],bump.inputs['Height'])
w.links.new(bump.outputs[0],w.nodes['Principled BSDF'].inputs['Normal'])

bpy.ops.object.camera_add(location=(1.87,-3.84,1.54))
cam=bpy.context.object
s.camera=cam
cam.data.clip_start=.002
cam.data.sensor_fit='HORIZONTAL'
s.render.filter_size=1.69
s.render.engine='CYCLES'
s.cycles.use_denoising=True
s.cycles.transmission_bounces=6
s.cycles.transparent_max_bounces=10
s.cycles.sample_clamp_indirect=1.5
s.cycles.sample_clamp_direct=18.
s.cycles.diffuse_bounces=2
s.render.threads_mode='FIXED'
s.render.threads=5
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.use_persistent_data=True
s.cycles.max_bounces=9
s.cycles.adaptive_threshold=.034
s.cycles.adaptive_min_samples=6
if "hip" in mode:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type="HIP"
        prefs.refresh_devices()
        if any(d.type=='HIP' for d in prefs.devices):
            for d in prefs.devices:
                d.use=d.type=='HIP'
            s.cycles.device='GPU'
            print('Dispositivi di calcolo',[(d.type,d.name) for d in prefs.devices if d.use],flush=True)
    except (ValueError,TypeError,RuntimeError) as err:
        print('Calcolo CPU',err,flush=True)
s.view_settings.exposure=-.51
s.render.resolution_percentage=43 if 'prova' in mode else 100
s.render.film_transparent=False

def render(name,eye,at,lens,width=1560,height=960,samples=13,save=False):
    if 'all' not in mode and name not in mode and not ('scena' in mode and save):return
    print('Vista',name,flush=True)
    cam.location=Vector(eye)/100
    aim(cam,Vector(at)/100)

    cam.data.shift_x=cam.data.shift_y=0
    cam.data.lens=lens
    cam.data.type='ORTHO' if name=='pianta' else 'PERSP'
    cam.data.ortho_scale=9.79
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.cycles.samples=(4 if 'prova' in mode else max(12,samples)) if s.cycles.device=='GPU' else max(8,samples-5)
    s.render.filepath=str(out/('Provini' if 'prova' in mode else '')/(name+'.png'))
    cam.data.dof.use_dof=lens>=70 and not save
    cam.data.dof.focus_distance=(cam.location-Vector(at)/100).length
    cam.data.dof.aperture_fstop=33 if lens>=70 else 8
    if save and 'prova' not in mode:
        for ob in s.objects:ob.select_set(False)
        body.select_set(True)
        bpy.context.view_layer.objects.active=body
        for sc in bpy.data.screens:
            for area in sc.areas:
                if area.type=='VIEW_3D':
                    area.spaces.active.region_3d.view_perspective='CAMERA'
                    area.spaces.active.overlay.show_overlays=False
                    area.spaces.active.shading.type='MATERIAL'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')))
    bpy.context.view_layer.update()
    if 'scena' not in mode:
        bpy.ops.render.render(write_still=True)


def block(name,at,dims,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=at)
    o=bpy.context.object
    o.name=name
    o.dimensions=dims
    o.data.materials.append(mat)
    return o



body,pieces=assemble(rig)
body['Luce']=0
body.id_properties_ui('Luce').update(min=0,max=2,description='0 Lavanda   1 Laguna   2 Tramonto')
body['Intensità']=1.
body.id_properties_ui('Intensità').update(min=0.,max=3.,description='Luminosità della cornice e della gola')
def bind(source,key,index,prop,expr):
    curve=source.driver_add(key,index)
    d=curve.driver
    d.type='SCRIPTED'
    var=d.variables.new()
    var.name='valore'
    var.targets[0].id=body
    var.targets[0].data_path='["'+prop+'"]'
    d.expression=expr

def led_color(source,prop):
    for i,(a,b,c) in enumerate(zip(*rig.PALETTE)):
        bind(source,prop,i,'Luce',f'{a} if valore==0 else ({b} if valore==1 else {c})')

def set_led(n,level=1.):
    body['Luce']=n
    body['Intensità']=float(level)
    body.update_tag()
    bpy.context.view_layer.update()
    s.frame_set(s.frame_current)
    mat=bpy.data.materials[rig.BLUE].node_tree.nodes['Principled BSDF']
    print('Linea',mat.inputs['Emission Color'].default_value[:],
          mat.inputs['Emission Strength'].default_value,flush=True)

for slot in {mat.name for o in pieces for mat in o.data.materials}:
    mat=bpy.data.materials[slot]
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if slot in (rig.BLUE,rig.CORONA):
        bs.inputs['Base Color'].default_value=(.82,.84,.86,1)
        bs.inputs['Roughness'].default_value=.374
        led_color(bs.inputs['Emission Color'],'default_value')
        power=6.4 if slot==rig.BLUE else 29.
        bind(bs.inputs['Emission Strength'],'default_value',-1,'Intensità',f'{power}*valore')
    elif slot!=rig.BORDER:
        prefix={rig.WOOD:'NoceLeggio',rig.GYPSUM:'ForiStudio'}.get(slot,'Officina')
        nodes(mat,prefix,*rig.COATS[slot])

from lastra_soffitto import perforated
perforated(body,pieces,wall)


def bare():
    s.world.color=(.098,.114,.133)
    area=light('Luce morbida',(-.06,.22,.52),648,5.6,(.904,.94,1.),(.09,.71,3.2))
    strip('Riflesso di sinistra',(-2.51,.49,2.1),124,4.6,.71,(1.,.77,.57),(-4.4,.51,3.16))
    strip('Riflesso di destra',(3.409,-.22,2.06),98,3.01,.92,(1.,.83,.684),(4.38,.14,3.1))
    for sign in (-1,1):
        block('Fondo lungo',(sign*4.431,.6,1.58),(.104,9.,3.2),wall)
        block('Fondo corto',(0,.6+sign*4.531,1.58),(8.766,.104,3.2),wall)
    set_led(0)
    render('soffitto',(0,81,4),(0,59,316),9.0,1664,1352,16,save=True)
    render('pianta',(0,60,-482),(0,60.0001,317),32,1600,1600,14)
    render('taglio',(-293,-310,235),(-403,-369,307),41,1680,1096,18)
    set_led(1)
    render('gola',(-365,-58,276),(-425,93,307),66,1664,1000,18)
    render('angolo',(-367,448,274),(-423,498,307),58,1664,1112,23)
    area.data.energy=1094
    set_led(2)
    render('radente',(-382,213,289),(-419,328,306),71,1632,1004,22)
    render('binario',(-374,165,286),(-412,191,313.26),67,1664,1064,20)
    strip('Sotto il binario',(.41,-2.974,3.042),.58,.21,.019,(1.,.844,.621),(.415,-2.98,3.14))
    render('contatti',(53,-303,303),(42,-298,313),46,1624,1024,23)
    bpy.data.objects['Sotto il binario'].hide_render=True
    set_led(0,0.)
    strip('Sul gesso',(-3.87,-2.62,3.088),4,.277,.047,(1.,.791,.625),(-3.32,-2.45,3.165))
    render('fori',(-314,-272,305),(-327,-264,316.5),58,1536,1056,22)
    render('spenta',(-379,464,290),(-421,499,304),53,1560,1032,21)
    strip('Officina',(-4.016,.86,2.972),3.12,.293,.051,(1.,.85,.702),(-4.25,.67,3.07))
    hatch=next(o for o in pieces if o.name=='Nicchia · sportello opale')
    hatch.location=(.048,0,-.071)
    render('aperta',(-360,27,296),(-425,55,304),36,1640,1016,20)
    render('nastro',(-409,89,305),(-425,96.9,306.6),59,1616,1024,23)
    hatch.location=(0,0,0)

def sources():
    libraries={
        'arredo':'parquet068/068/sala',
        'telo':'schermo058/058/schermo',
        'isola':'nuvola065/065/nuvola',
        'faro':'faro061/061/faro',
        'regia':'vetrata066/066/vetrata',
        'nicchia':'nicchia071/071/nicchia'}
    root=Path(mode[mode.index('fonti')+1]) if 'fonti' in mode else Path(__file__).resolve().parents[3]
    for label,key in libraries.items():
        path,number,scene=key.split('/')
        yield label,root/path/'VoxShow-3D-astra'/'Saved'/number/(scene+'.blend')


def dressing(path,tag,location,select,rotation=0,scale=1.):
    with bpy.data.libraries.load(str(path),link=False) as (library,scene):
        scene.objects=[n for n in library.objects if not n.startswith(('UCX_', 'Camera','Fondale'))]
    loaded=[a for a in scene.objects if a is not None]
    def include(obj):
        if obj.type not in ('MESH','EMPTY','CURVE','FONT'):return False
        while obj.parent:
            obj=obj.parent
        return obj.name.startswith(select)
    members=[o for o in loaded if include(o)]
    if not members:raise ValueError((tag,[o.name for o in loaded]))
    group=bpy.data.collections.new(tag)
    s.collection.children.link(group)
    parent=bpy.data.objects.new(tag,None)
    parent.location=location
    parent.rotation_euler.z=math.radians(rotation)
    parent.scale=(scale,)*3
    group.objects.link(parent)
    for o in members:
        group.objects.link(o)
        if not o.parent:o.parent=parent
    print(tag,len(members),flush=True)
    return parent,members


def installation():
    files=dict(sources())
    def add(key,at,selection,rot=0,factor=1):
        return dressing(files[key],key.capitalize()+' del set',at,selection,rot,factor)
    def copy(group,label,at,rot=0,factor=1):
        parent,items=group
        dupe={o:o.copy() for o in [parent]+items}
        for o,part in dupe.items():
            parent.users_collection[0].objects.link(part)
            if o.parent in dupe:part.parent=dupe[o.parent]
        root=dupe[parent]
        root.name=label
        root.location=at
        root.rotation_euler.z=math.radians(rot)
        root.scale=(factor,)*3
        return root

    add('arredo',(0,0,0),'')
    add('regia',(0,2.30,0),'SM_Vetrata')
    if files['telo'].is_file():
        add('telo',(4.27,0,.62),'SM_Schermo',-90,1.42)
    if files['nicchia'].is_file():
        add('nicchia',(0,0,0),'SM_NicchiaStudio')
        signboard=s.objects['SM_NicchiaStudio']
        bind(signboard,'["Luce"]',-1,'Luce','valore')
    # Completiamo la parete del numero oltre la zona ripresa nella foto del 068.
    def repeat(old,new,pos,angle):
        parent=bpy.data.objects[old]
        copy((parent,list(parent.children_recursive)),new,pos,angle)
    repeat('Listelli del set','Risvolto del numero',(-4.335,1.35,.151),90)
    repeat('Listelli del set','Dietro il numero',(-4.335,2.27,.151),90)
    for sign in (-1,1):
        repeat('Diffusore del set','Pozzetti del numero',(-4.271,sign*1.66,1.15),90)
    shells=add('isola',(-2.32,3.74,3.16),'SM_Nuvola')
    for x in rig.COLUMNS:
        for y in rig.ROWS:
            if (x,y)!=(-232,374):
                copy(shells,'Isola acustica',(x/100,y/100,3.16))
    lights=add('faro',(-3.71,1.91,3.12),'SM_Faro',180)
    for y in rig.TRACKS:
        for x in rig.SPOTS:
            if (x,y)!=(-371,191):
                copy(lights,'Faretto su binario',(x/100,y/100,3.12),180 if y>0 else 0)
    print('Set',len(s.objects),len(bpy.data.images),flush=True)
    s.world.color=(.058,.061,.084)
    s.view_settings.exposure=-.32
    for x in (-2.32,0,2.32):
        for y in (-1.98,-.56,.86,3.74):
            light('Sotto la nuvola',(x,y,2.862),33,.94,(1.,.839,.663),(x,y,.25))
    for y in rig.TRACKS:
        for x in rig.SPOTS:
            sign=-1 if y<0 else 1
            bpy.ops.object.light_add(type='SPOT',location=(x/100,y/100+sign*.087,2.821))
            lamp=bpy.context.object
            lamp.name='Fascio sulla parete'
            lamp.data.energy=87 if sign==-1 else 112
            lamp.data.color=(1.,.758,.534)
            lamp.data.spot_size=math.radians(68)
            lamp.data.spot_blend=.751
            lamp.data.shadow_soft_size=.082
            lamp.visible_glossy=False
            lamp.visible_transmission=False
            aim(lamp,(x/100,-3.93 if y<0 else 5.09,1.44))
    light('Piantana',(3.516,-2.757,1.38),38,.364,(1.,.41,.138),(3.436,-3.77,.57))
    strip('Sulla tenda',(2.05,-2.7,2.68),56,1.86,.94,(1.,.809,.624),(2.26,-3.91,1.9))
    light('Strelitzia',(-2.754,-2.047,2.52),39,.83,(1.,.693,.421),(-3.39,-2.9,.45))
    light('Alluminio',(1.98,-1.62,1.74),89,3.36,(.695,.822,1.),(.713,-3.2,3.4))
    light('Rimbalzo sul legno',(-1.85,-.63,1.31),77,2.657,(1.,.746,.471),(-2.84,-2.22,3.3))
    light('Sul numero',(-3.03,-.57,2.187),62,1.33,(1.,.748,.537),(-4.37,0,1.65))
    light('Sui cavi',(-2.56,2.58,2.62),39,1.16,(.701,.771,1.),(-1.5,3.4,3.16))
    strip('Velo di riflesso',(1.83,-3.783,1.706),76,2.54,.916,(.768,.845,1.),(-.78,-.235,.06))
    # Il riflesso radente sui bordi del feltro segue lo stesso selettore della gola.
    for sign in (-1,1):
        for axis in (0,1):
            x,y=(sign*4.211,.6) if axis else (0,.6+sign*4.371)
            bounce=strip('Riflesso della cornice',(x,y,3.073),54,8.29,.033,(1.,1.,1.),(0,.6,2.38))
            led_color(bounce.data,'color')
            bind(bounce.data,'energy',-1,'Intensità','54*valore')
    for k,name in enumerate(('lavanda','laguna','tramonto')):
        set_led(k,1.08)
        render(name,(0,164,119),(0,-326,231),19,1776,1168,17,save=k==0)
    render('salotto',(-296,75,136),(207,-282,207),22,1776,1136,19)
    render('accensione',(295,-67,132),(-150,-357,279),25,1680,1104,18)
    set_led(1)
    render('nicchia',(-32,96,145),(-424,-38,214),24,1616,1072,17)
    render('verticale',(-184,-116,130),(-425,-12,208),34,1216,1648,22)
    render('soffitto_sala',(58,65,136),(-56,-127,319),13,1600,1168,17)
    set_led(0)
    strip('Sulla forcella',(-3.971,-2.445,2.68),4.6,.38,.079,(1.,.823,.653),(-3.714,-2.98,3.04))
    render('pattino',(-331,-233,265),(-369,-299,297),46,1560,1032,18)
    strip('Sui grani',(-1.497,3.048,3.088),1.63,.197,.041,(1.,.896,.764),(-1.45,3.33,3.117))
    render('attacchi',(-163,304,308),(-147,334,312.6),53,1600,1040,20)
    render('sospensione',(-358,-168,235),(-221,-270,295),34,1616,1040,18)


if 'ambiente' in mode:
    installation()
else:
    bare()
