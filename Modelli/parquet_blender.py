"""Parquet, sezioni e raccordi con la sala. Solo Blender in background."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Saved'/'068'
base=out.parents[1]/'Modelli'
sys.path[:0]=[str(base),str(base/'Stanze')]
if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1:]
import SM_ParquetStudio as rig

dest=out/'Modello'
dest.mkdir(parents=True,exist_ok=True)
if not all((dest/f'T_{prefix}_{kind}.png').is_file() for prefix in ('RovereStudio','Officina')
           for kind in ('Tinta','Rilievo','Ruvido')):
    from rovere_studio import textures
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
        if prefix=='RovereStudio':item.extension='EXTEND'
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
    if mat.name==rig.OAK:
        # Fini strisciamenti della spazzola al di sotto del texel.
        co=node('TexCoord',-942,-850)
        scale=node('VectorMath',-707,-870)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(327,4390,1283)
        connect(co.outputs['Object'],scale.inputs[0])
        scratch=node('TexNoise',-509,-809)
        scratch.inputs['Scale'].default_value=1
        scratch.inputs['Detail'].default_value=1.6
        scratch.inputs['Distortion'].default_value=.124
        connect(scale.outputs[0],scratch.inputs['Vector'])
        brush=node('Bump',-219,-399)
        brush.inputs['Strength'].default_value=.36
        brush.inputs['Distance'].default_value=.000062
        connect(scratch.outputs[0],brush.inputs['Height'])
        connect(nm.outputs[0],brush.inputs['Normal'])
        connect(brush.outputs[0],bs.inputs['Normal'])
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
s.render.filter_size=1.03
s.render.engine='CYCLES'
s.cycles.use_denoising=True
s.cycles.transmission_bounces=6
s.cycles.transparent_max_bounces=10
s.cycles.sample_clamp_indirect=1.5
s.cycles.sample_clamp_direct=7.8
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
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.cycles.samples=(4 if 'prova' in mode else max(10,round(samples*.78))) if s.cycles.device=='GPU' else max(8,samples-5)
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


def grain_study():
    # Bandiera con tre traverse davanti a una sorgente distante.
    flags=[]
    sun=strip('Finestrone',(-3,4,3.8),956,.119,.122,(1.,.852,.738),(0,.6,0))
    sun.visible_glossy=False
    flags.append(sun)
    for x in (-3.011,-2.657,-2.303,-1.949):
        flags.append(block('Montante del set',(x,3.49,3.165),(.054,.026,1.768),wall))
    flags.append(block('Traversa del set',(-1.5,3.49,3.18),(7.7,.026,.076),wall))
    for f in flags[1:]:
        f.visible_camera=f.visible_glossy=False
    flags.append(strip('Rimbalzo',(2.62,-1.74,2.92),216,3.79,4.7,(.78,.872,1.),(0,.6,0)))
    flags.append(strip('Luce di taglio',(-.85,3.991,1.3),29,2.391,.858,(1.,.946,.855),(0,.57,0)))
    render('parquet',(127,-131,152),(0,36,0),45,1800,1200,23,True)
    for f in flags[1:6]:
        f.hide_render=True
    render('posa',(34,47,579),(33.99,48,0),39,1760,1140,16)
    s.view_settings.exposure=-.49
    render('biselli',(-10,22,32),(36,72,0),64,1700,1050,26)
    render('olio',(193,-98,86),(-19,75,0),61,1740,1030,28)
    render('vena',(73,22,51),(-10,78,0),63,1710,1060,25)
    render('nodi',(-33,102,29),(-38,135.2,0),70,1680,1100,24)
    for ob in flags:
        bpy.data.objects.remove(ob,do_unlink=True)


def plan():
    if 'pianta' not in mode and 'all' not in mode:
        return
    support=block('Piano di posa',(0,.555,-.088),(19,19,.14),wall)
    top=light('Zenitale',(-.4,.51,7.51),3064,7.23,(1.,.876,.746),(0,.5,0))
    top.visible_glossy=False
    cam.data.type='ORTHO'
    cam.data.ortho_scale=9.71
    render('pianta',(0,53.01,1232),(0,53.014,0),45,1890,1944,15)
    cam.data.type='PERSP'
    for ob in (top,support):
        bpy.data.objects.remove(ob,do_unlink=True)


def samples():
    # Stessi solidi e UV del modello, estratti per far leggere il profilo.
    for piece in pieces:
        piece.hide_render=True
    stand=block('Piano di riscontro',(0,0,-.07815),(12,11,.13),wall)
    lamps=[light('Banco a sinistra',(-1.1,-.737,1.67),86,1.35,(1.,.779,.52),(0,0,0)),
           strip('Dal lato opposto',(.38,1.932,1.3),76,1.3,.45,(.698,.85,1.),(0,0,0)),
           light('Sul taglio',(1.06,-.4,.29),24,.96,(1.,.911,.828),(0,0,0))]
    plans=[('20 · doga 4',-.283,-.278,0,0),
           ('17 · doga 3',-.089,.04,0,0),
           ('18 · doga 3',-.485,.358,0,0)]
    for label,x,y,z,angle in plans:
        piece=bpy.data.objects['Corso '+label]
        piece.hide_render=False
        piece.rotation_euler.z=math.radians(angle)
        centre=sum((Vector(c) for c in piece.bound_box),Vector())/8
        piece.location=Vector((x,y,z))-piece.rotation_euler.to_matrix()@Vector((centre.x,centre.y,0))
    render('campioni',(193,-122,124),(11,4,0),42,1740,1080,26)
    render('incastro',(134,49,12),(90,13,-.4),64,1740,1040,28)
    render('sezione',(112,-18,5.1),(100,-6,-.5),61,1730,1090,30)
    for piece in pieces:
        piece.hide_render=False
        piece.rotation_euler=(0,0,0)
        piece.location=(0,0,0)
    for ob in [stand]+lamps:
        bpy.data.objects.remove(ob,do_unlink=True)


body,pieces=assemble(rig)
for mat in list(bpy.data.materials):
    if mat.name in (rig.OAK,rig.GOLD,rig.RUBBER):
        nodes(mat,'RovereStudio' if mat.name==rig.OAK else 'Officina',*rig.COATS[mat.name])
s.world.color=(.213,.246,.297)
s.view_settings.exposure=-.71
grain_study()
plan()
samples()

def sources():
    libraries={
        'pareti':'muri069/069/pareti',
        'porta':'porta067/067/porta',
        'salotto':'strelitzia/046/insieme',
        'stampe':'stampe060/060/stampe',
        'pianta':'strelitzia/042/strelitzia',
        'spia':'onair059/059/onair',
        'diffusore':'diffrazione062/062/diffusore',
        'listelli':'pareti064/064/boiserie',
        'vetro':'pareti064/064/finestra'}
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
    add('pareti',(0,0,0),'SM_ParetiStudio')
    _,door=add('porta',(0,-4,0),'SM_Telaio')
    leaf=next(o for o in door if o.name.startswith('SM_Porta'))
    leaf.rotation_euler.z=0
    add('vetro',(2.13,-4.,1.17),('Vetro della mappa','SM_Piega','Falda ','SM_Finestra'),180)
    add('salotto',(2.20,-1.67,.00285),'SM_')
    add('pianta',(-3.38,-2.89,.00285),'SM_Pianta',-27)
    add('stampe',(-2.39,-3.874,1.70),('01 ','02 '),180)
    panels=add('listelli',(-4.335,-2.27,.151),'SM_Listelli',90)
    copy(panels,'Fascia accanto',(-4.335,-1.35,.151),90)
    copy(panels,'Fascia di destra',(4.335,-2.28,.151),-90)
    copy(panels,'Fascia vicino alla tenda',(4.335,-3.2,.151),-90)

    add('spia',(0,-3.84,2.42),'SM_OnAir',180)
    add('diffusore',(4.271,-2.60,1.15),'SM_Diffrazione',-90)
    sky=studio_mat('Riflesso esterno',(.39,.50,.61))
    bs=sky.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(.51,.732,1.,1.)
    bs.inputs['Emission Strength'].default_value=1.6
    block('Luce dietro la tenda',(2.13,-4.18,1.78),(2.62,.01,1.22),sky)
    stone=studio_mat('Ardesia del corridoio',(.064,.071,.083))
    graph=stone.node_tree
    surface=graph.nodes.get('Principled BSDF')
    speck=graph.nodes.new('ShaderNodeTexNoise')
    speck.inputs['Scale'].default_value=788
    speck.inputs['Detail'].default_value=4.2
    graph.links.new(graph.nodes.new('ShaderNodeTexCoord').outputs['Object'],speck.inputs['Vector'])
    ramp=graph.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.28
    ramp.color_ramp.elements[0].color=(.029,.026,.032,1.)
    ramp.color_ramp.elements[1].position=.724
    ramp.color_ramp.elements[1].color=(.113,.104,.096,1.)
    graph.links.new(speck.outputs[0],ramp.inputs[0])
    graph.links.new(ramp.outputs[0],surface.inputs['Base Color'])
    block('Oltre la porta',(0,-5.24,-.018),(3,2.4646,.0417),stone)
    block('Corridoio del set',(0,-6.4,1.60),(4,.17,3.21),wall)
    block('Solaio di posa',(0,.55,-.043),(9,9.3,.056),wall)
    block('Muro sopra il vano',(0,-4.,2.806),(9,.179,.823),wall)
    block('Muro del set',(-2.49,-4.,1.24),(3.88,.18,2.48),wall)
    block('Sotto la finestra',(2.49,-4.,.58),(3.88,.18,1.16),wall)
    s.world.color=(.064,.071,.089)
    s.view_settings.exposure=-.56
    strip('Sulla tenda',(2.05,-2.7,2.827),96,1.86,.94,(1.,.809,.624),(2.26,-3.91,1.9))
    light('Piantana',(3.516,-2.757,1.38),32,.364,(1.,.41,.138),(3.436,-3.77,.57))
    strip('Sulla parete',(-2.18,-2.658,2.844),128,1.82,.489,(1.,.688,.402),(-2.29,-3.86,1.5))
    light('Rovere della porta',(-.753,-2.64,2.475),92,1.38,(1.,.756,.51),(0,-3.93,.77))
    light('Ingresso',(.233,-4.61,1.966),164,1.43,(.631,.778,1.),(.19,-3.26,.32))
    light('Sul vaso',(-2.754,-2.047,2.52),67,.83,(1.,.693,.421),(-3.39,-2.9,.45))
    light('Divano',(2.26,-1.534,2.52),207,2.02,(1.,.739,.566),(2.32,-3.028,.45))
    light('Rimbalzo',(-1.85,.247,2.738),302,3.207,(.718,.843,1.),(.71,-2.06,0))
    strip('Velo di riflesso',(1.83,-3.783,1.706),67,2.54,.916,(.768,.845,1.),(-.78,-.235,.06))
    for ob in s.objects:
        if ob.type=='LIGHT':
            ob.visible_glossy=ob.name.startswith('Velo')
            ob.visible_transmission=False
    render('sala',(-219,135,134),(101,-239,60),28,1872,1248,24,True)
    render('pavimento',(-276,-61,81),(143,-265,9),36,1872,1174,25)
    render('tappeto',(-94,-98,61),(87,-205,13),42,1752,1140,24)
    render('angolo',(-131,-177,57),(-337,-326,14),46,1656,1072,24)
    render('zoccolo',(-117,-308,21),(-179,-380,7.8),52,1704,1080,26)
    render('incontro',(39,-236,30),(-8,-391,18),41,1710,1068,28)
    render('piede',(-15,-298,20),(-63,-381,8),60,1744,1120,25)
    leaf.rotation_euler.z=math.radians(84)
    render('giunto',(-33,-340,33),(19,-397,1.8),46,1764,1120,27)
    strip('Sul giunto',(-.4,-4.47,.24),5,.51,.061,(1.,.89,.688),(0,-4,0))
    render('profilo',(26,-373,13),(9,-399,1),66,1720,1080,26)
    bpy.data.objects['Sul giunto'].hide_render=True
    render('passaggio',(-22,-467,78),(42,-284,-28),39,1720,1136,26)

    leaf.rotation_euler.z=0
    if 'sera' in mode or 'all' in mode:
        for ob in s.objects:
            if ob.type=='LIGHT':
                ob.data.energy*={'Piantana':2.8,'Rimbalzo':.26,'Velo di riflesso':.18,
                                 'Divano':.39,'Sulla tenda':.10}.get(ob.name,.49)
        bs.inputs['Emission Strength'].default_value=.103
        strip('Lama calda',(3.77,-2.284,2.925),42,.17,1.02,(1.,.51,.19),(4.28,-2.484,1.12))
        strip('Accento',(-.08,-3.41,2.811),8,.48,.318,(1.,.144,.063),(0,-3.884,2.461))
        render('sera',(-287,77,105),(102,-266,65),28,1872,1248,30)


if 'ambiente' in mode:
    installation()
