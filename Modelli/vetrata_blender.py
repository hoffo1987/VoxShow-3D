"""La vetrata, tavole di dettaglio e fotografie della regia. Solo Blender in background."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Saved'/'066'
base=out.parents[1]/'Modelli'
sys.path[:0]=[str(base),str(base/'Stanze')]
if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1:]
import divisorio as rig
import SM_Vetrata

# Le mappe di base della sala provengono dal generatore comune.
if 'album' not in mode:
    from finiture import _oak, _cloth, _satin
    dest=out/'Modello'
    dest.mkdir(parents=True,exist_ok=True)
    for series,bake in (('Vena',_oak),('Fibra',_cloth),('Studio_Satinato',_satin)):
        if not all((dest/f'T_{series}_{kind}.png').is_file() for kind in ('Tinta','Rilievo','Ruvido')):
            bake(dest)
    if not all((dest/f'T_{prefix}_{kind}.png').is_file() for prefix in ('PiumaNoce','Officina')
               for kind in ('Tinta','Rilievo','Ruvido')):
        from impiallacciatura import textures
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
    if mat.name=='MI_SmaltoPetrolio':
        bs.inputs['Coat Weight'].default_value=.29
        bs.inputs['Coat Roughness'].default_value=.224
    def connect(a,b):mat.node_tree.links.new(a,b)
    def node(t,x,y):
        item=mat.node_tree.nodes.new('ShaderNode'+t)
        item.location=(x,y)
        return item
    uv=node('TexCoord',-1500,0).outputs['UV']
    scale={rig.OAK:(.91,1.17,1),rig.NUT:(1.15,1.31,1),rig.BRASS:(2.4,2.4,1),
           rig.FIG:(1,1,1)}.get(mat.name,(1,1,1))
    ratio=node('VectorMath',-1440,260)
    ratio.operation='MULTIPLY'
    ratio.inputs[1].default_value=scale
    connect(uv,ratio.inputs[0])
    shift=node('VectorMath',-1270,510)
    shift.name='Origine'
    shift.operation='ADD'
    connect(ratio.outputs[0],shift.inputs[0])
    uv=shift.outputs[0]
    if prefix=='Fibra':
        bs.inputs['Sheen Weight'].default_value=.215
        bs.inputs['Sheen Roughness'].default_value=.74
    def tex(kind,y):
        item=node('TexImage',-1230,y)
        path=out/'Modello'/('T_'+prefix+'_'+kind+'.png')
        item.image=bpy.data.images.load(str(path),check_existing=True)
        if kind!='Tinta':item.image.colorspace_settings.name='Non-Color'
        if prefix=='PiumaNoce':item.extension='EXTEND'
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
    nm.inputs['Strength'].default_value=.38 if prefix=='Officina' else 1.18
    connect(inv.outputs[0],nm.inputs['Color']);connect(nm.outputs[0],bs.inputs['Normal'])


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
s.cycles.adaptive_threshold=.023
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
    s.cycles.samples=(4 if 'prova' in mode else max(10,samples)) if s.cycles.device=='GPU' else max(8,samples-5)
    s.render.filepath=str(out/('Provini' if 'prova' in mode else '')/(name+'.png'))
    cam.data.dof.use_dof=lens>=70 and not save
    cam.data.dof.focus_distance=(cam.location-Vector(at)/100).length
    cam.data.dof.aperture_fstop=13 if lens>=70 else 8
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



def materialize():
    pane=SM_Vetrata.glass()
    for obj in list(s.objects):
        if obj.name.startswith('UCX_'):
            bpy.data.objects.remove(obj,do_unlink=True)
    pane.parent=body
    for mat in list(bpy.data.materials):
        if mat.name not in rig.FINISH:continue
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if mat.name==rig.PANE:
            bs.inputs['Base Color'].default_value=(.989,.999,1,1)
            bs.inputs['Transmission Weight'].default_value=1.
            bs.inputs['IOR'].default_value=1.518
            bs.inputs['Roughness'].default_value=.024
            vol=mat.node_tree.nodes.new('ShaderNodeVolumeAbsorption')
            vol.inputs['Color'].default_value=(.144,.786,.663,1.)
            vol.inputs['Density'].default_value=4.8
            vol.location=(-200,-380)
            mat.node_tree.links.new(vol.outputs[0],mat.node_tree.nodes['Material Output'].inputs['Volume'])
            # La costa molata disperde la luce lungo il cammino più lungo nel vetro.
            tree=mat.node_tree
            orient=tree.nodes.new('ShaderNodeNewGeometry')
            orient.location=(-1030,145)
            sep=tree.nodes.new('ShaderNodeSeparateXYZ')
            sep.location=(-818,145)
            tree.links.new(orient.outputs['True Normal'],sep.inputs[0])
            strength=tree.nodes.new('ShaderNodeMath')
            strength.location=(-649,221)
            strength.operation='ABSOLUTE'
            tree.links.new(sep.outputs['Y'],strength.inputs[0])
            edge=tree.nodes.new('ShaderNodeMapRange')
            edge.location=(-447,248)
            tree.links.new(strength.outputs[0],edge.inputs[0])
            edge.inputs['From Max'].default_value=.99
            edge.inputs['To Min'].default_value=.305
            edge.inputs['To Max'].default_value=0.
            bs.inputs['Emission Color'].default_value=(.028,.326,.207,1)
            tree.links.new(edge.outputs[0],bs.inputs['Emission Strength'])
            pane.visible_shadow=False
            continue
        if mat.name==rig.AMBER:
            bs.inputs['Emission Color'].default_value=(1.,.581,.272,1)
            bs.inputs['Emission Strength'].default_value=3.62
            mat.cycles.emission_sampling='NONE'
            continue
        prefix={rig.OAK:'Vena',rig.NUT:'Vena',rig.FELT:'Fibra',rig.BRASS:'Studio_Satinato',
                rig.FIG:'PiumaNoce'}.get(mat.name,'Officina')
        nodes(mat,prefix,*rig.FINISH[mat.name])
        if mat.name in (rig.NUT,rig.OAK,rig.FIG):
            bs.inputs['Coat Weight'].default_value=.162
            bs.inputs['Coat Roughness'].default_value=.311
        if mat.name==rig.BRASS:
            bs.inputs['Anisotropic'].default_value=.29
    return pane


def lettering():
    # Il testo resta modificabile per gli otto studi e non viene cotto nell'FBX.
    # Il font interno non richiede distribuzione di font del sistema operativo.
    brass=bpy.data.materials[rig.BRASS]
    lettering=brass.copy()
    lettering.name='Ottone delle lettere'
    shader=lettering.node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value=(1.,.69,.351,1)
    shader.inputs['Emission Strength'].default_value=.459
    labels=[]
    for sign,word in ((-1,'REGIA'),(1,'SALA')):
        curve=bpy.data.curves.new('Componibile '+word,'FONT')
        curve.body=word+' / 01'
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.space_character=1.362
        curve.size=.163
        curve.extrude=.0033
        curve.bevel_depth=.00093
        curve.bevel_resolution=3
        curve.resolution_u=18
        curve.materials.append(lettering)
        obj=bpy.data.objects.new(word+'  •  dicitura variabile',curve)
        s.collection.objects.link(obj)
        obj.rotation_euler=(math.pi/2,0,math.pi if sign>0 else 0)
        obj.parent=body
        obj.location=(0,sign*.1186,2.8424)
        bpy.context.view_layer.update()
        if obj.dimensions.x>.929:
            curve.size*=.929/obj.dimensions.x
            bpy.context.view_layer.update()
        bounds=[obj.matrix_world@Vector(p) for p in obj.bound_box]
        obj.location.z+=2.8424-.5*(min(p.z for p in bounds)+max(p.z for p in bounds))
        labels.append(obj)
    return labels


def block(name,at,dims,mat,radius=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=at)
    ob=bpy.context.object
    ob.name=name
    ob.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if radius:
        bevel=ob.modifiers.new(name='Spigoli',type='BEVEL')
        bevel.segments=3
        bevel.width=radius
        bevel.harden_normals=True
    ob.data.materials.append(mat)
    return ob


def parquet():
    # Superficie fotografica provvisoria.
    import random
    rng=random.Random(606)
    m=rig.Partition()
    for i in range(-25,25):
        x=-9.-rng.random()*1.7
        while x<9:
            length=rng.uniform(1.31,2.49)
            a=len(m.faces)
            m.box(rig.OAK,(100*(x+length*.5),23*i,-1.689),(length*100-.106,22.906,3.376),.18,.084)
            m.grain(a,0,rng.random(),rng.uniform(1.45,2.1))
            x+=length
    obj=m.done('SM_Fondale')
    obj.name='Parquet del set'
    return obj


def light_set():
    main=light('Finestrone alto',(-3.86,-3.04,3.56),568,3.61,(1.,.811,.639),(-.39,0,1.44))
    fill=light('Cielo',(3.39,-2.16,2.57),356,2.7,(.653,.827,1.),(.28,0,1.33))
    key=strip('Riflesso di taglio',(-2.95,-.764,1.15),88,.428,2.17,(1.,.631,.343),(-1.,0,1.05))
    rim=light('Regia',(-1.6,2.31,3.06),476,2.63,(.601,.794,1.),(0,0,1.11))
    light('Controluce',(3.04,1.72,2.74),408,2.05,(1.,.691,.39),(1.,0,1.638))
    strip('Rimbalzo',(0,-3.45,1.99),135,4.14,.91,(1.,.915,.81),(0,0,1.71))
    for sign in (-1,1):
        for x in (-1.,1.):
            strip('Lama alta',(x,sign*.18,2.579),4.6,2.,.021,(1.,.597,.266),(x,0,2.41))
    # I pannelli di riempimento rimangono fuori dalla riflessione diretta.
    for obj in s.objects:
        if obj.type=='LIGHT':
            obj.visible_glossy=False
            obj.visible_transmission=False
    return main,fill,key,rim


if 'album' not in mode:
    body,parts=assemble(SM_Vetrata)
    pane=materialize()
    letters=lettering()
    ground=parquet()
    main,fill,key,rim=light_set()
    s.name='Sala di registrazione  •  divisorio'
    s.view_settings.exposure=-.56
    s.world.color=(.119,.153,.19)
    if 'set' not in mode:
        block('Fondo regia',(0,4.1,2.6),(26,.12,7.),wall)
        back=block('Fondo sala',(0,-5.22,2.6),(38,.12,17.),wall)
        back.visible_camera=False
        for xx in (-3.82,-3.666,-3.513,3.513,3.666,3.82):
            block('Rilievo del set',(xx,3.927,2.5),(.068,.161,5.),wall,.012)
        for j in range(3):
            strip('Riflesso di infisso',(-3.79+j*.35,-2.36,2.418),6,.235,2.22,(.552,.784,1.),(.19,0,1.66))
            strip('Riflesso opposto',(4.01-j*.38,2.36,2.62),6,.291,1.98,(1.,.809,.61),(.19,0,1.66))
        strip('Luce sul fondo',(-2.1,2.02,3.1),244,2.64,1.16,(.511,.739,1.),(1.,4.11,1.48)).visible_glossy=False
        for l in s.objects:
            if l.type=='LIGHT' and not l.name.startswith('Riflesso'):
                l.visible_transmission=False
        render('vetrata',(221,-741,215),(0,0,157),46,2016,1368,26,True)
        render('prospetto',(0,-752,166),(0,0,160),51,1920,1304,22)
        back.visible_camera=True
        render('fonico',(-77,379,161),(0,0,160),21.25,1812,1200,22)
        back.visible_camera=False
        render('scritta',(-94,-185,255),(-6,0,282),40,1800,1020,28)
        render('fibra',(96,65,112),(140,10,83),75,1488,1096,23)
        render('angolo',(-166,-97,139),(-203,-4,103),68,1656,1280,29)
        render('canale',(193,-51,44),(218.5,-12.1,25),83,1472,1120,29)
        render('piede',(253,-71,54),(217,-4,15),60,1560,1220,23)
        render('appoggio',(260,-52,128),(220,-7,98.9),73,1596,1160,29)
        render('coppia',(-65,-158,62),(-2,-10,51),57,1632,1160,28)
        render('intarsio',(-134,-69,76),(-189,-10,62),63,1600,1160,27)
        render('filetto',(64,-39,281),(76,-11.4,297),75,1472,1080,26)
        render('neoprene',(156,-40,122),(181,-4,103.3),80,1600,1160,32)
        render('tegolo',(-144,-96,218),(-198,-3,247),74,1680,1210,29)

        # Esploso reversibile. La traslazione si legge nella direzione del vetro.
        if any(q in mode for q in ('esploso','costa','serraggio','strati','all')):
            shifts={'guarnizione':.294,'pressore':.374,'viti':.466,'coprifilo':.546}
            s.frame_start=1
            s.frame_end=61
            s.timeline_markers.new('Montata',frame=1)
            s.timeline_markers.new('Distinta delle parti',frame=61)
            for part in [pane]+parts:
                if part==pane:
                    y=-.213
                elif part.name.startswith('Sala  •  ') and part.name.split('  •  ')[1].split()[0] in shifts:
                    y=-shifts[part.name.split('  •  ')[1].split()[0]]
                elif part.name.startswith('Regia  •  ') and part.name.split('  •  ')[1].split()[0] in shifts:
                    y=.43*shifts[part.name.split('  •  ')[1].split()[0]]
                else:
                    continue
                part.keyframe_insert(data_path='location',index=1,frame=1)
                part.location.y=y
                part.keyframe_insert(data_path='location',index=1,frame=61)
            s.frame_set(61)
            fill.data.energy*=1.24
            strip('Costa',(-2.86,-.24,2.24),49,.121,2.26,(.652,.876,1.),(-2.023,-.235,1.53)).visible_glossy=False
            render('esploso',(-310,-127,147),(-201,-28,109),52,1776,1256,29,True)
            if 'strati' in mode or 'all' in mode:
                # Fondale laterale solo per il tre quarti molto aperto.
                lateral=block('Quinta mobile',(6.033,0,2.4),(.1,10.05,9.),wall)
                soft=[o for o in s.objects if o.name.startswith('Riflesso opposto')]
                for l in soft:l.visible_transmission=False
                render('strati',(-435,-519,219),(-11,-17,160),36,1944,1386,27)
                for l in soft:l.visible_transmission=True
                lateral.hide_render=True
            render('costa',(-237,-36,113),(-212,-21,103),78,1632,1240,34)
            render('serraggio',(274,-106,153),(206,-38,110),56,1704,1280,29)


def assets():
    root=Path(__file__).resolve().parents[3]
    sources=[
        ('regia','scrivania054/054/regia'),
        ('salotto','strelitzia/046/insieme'),
        ('stampe','stampe060/060/stampe'),
        ('pianta','strelitzia/042/strelitzia'),
        ('leggio','strelitzia/048/insieme'),
        ('soffitto','nuvola065/065/nuvola'),
        ('listelli','pareti064/064/boiserie'),
        ('tela','pannello063/063/pannello'),
        ('vetro','pareti064/064/finestra')]
    for label,key in sources:
        if 'fonti' in mode:
            root=Path(mode[mode.index('fonti')+1])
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


def arrange():
    files=dict(assets())
    room=studio_mat('Pareti del set',(.054,.081,.078))
    upper=studio_mat('Intonaco',(.175,.174,.149))
    block('Parete posteriore',(0,2.833,1.6),(10,.081,3.2),room)
    block('Parete opposta',(0,-6.317,1.6),(10,.14,3.2),room)
    block('Soffitto',(0,-1.6,3.255),(10,9,.11),upper)
    wood=bpy.data.materials[rig.NUT]
    for side in (-1,1):
        block('Sala',(4.453*side,-1.7,1.6),(.1,9.413,3.2),wall)
        for z,h in ((.063,.126),(3.061,.132)):
            block('Cornice',(0,2.77,z),(8.8,.051,h),wood,.005)
            block('Cornice laterale',(4.374*side,-1.7,z),(.054,9.01,h),wood,.005)
        strip('Lama di luce',(2.79*side,2.535,2.819),44,2.403,.062,(1.,.607,.266),(side*2.7,2.8,1.4)).visible_glossy=False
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
    add('regia',(.1,2.09,0),('SM_', 'Sedia', 'Rack e cuffie','Mixer', 'Computer e ascolto'))
    add('stampe',(.1,2.761,1.903),('01 ', '02 '))
    pot=add('pianta',(-2.891,2.04,0),'SM_Pianta',51,1.13)
    copy(pot,'Strelitzia a destra',(3.17,.732,0),-69,1.107)
    battens=add('listelli',(-2.53,2.717,.151),'SM_Listelli')
    for x in (-3.45,2.53,3.45):
        copy(battens,'Listelli di fondo',(x,2.717,.151))
    for k in range(3 if 'porta' in mode else 4):
        copy(battens,'Tavole dietro la camera',(-3.52+k*.92,-6.14,.151),180)
    if 'porta' in mode:
        location=next((Path(p) for p in mode if p.endswith('porta.blend')),out.parent/'067'/'porta.blend')
        dressing(location,'Soglia dello studio',(0,-6.18,0),'SM_Telaio')
        strip('Sul rovere',(0,-5.27,2.52),136,1.29,.94,(1.,.711,.44),(0,-6.16,1.29)).visible_glossy=False
        for k in range(2):
            copy(battens,'Doghe laterali',(-4.305,-3.56-k*.921,.151),90)
        copy(pot,'Pianta presso la porta',(-1.28,-5.444,0),-64,.91)
        add('salotto',(2.2,-3.97,0),'SM_')
        light('Divano',(2.67,-4.047,2.34),133,1.971,(1.,.693,.421),(2.104,-5.5,.57)).visible_glossy=False
        light('Piantana',(3.455,-5.056,1.373),35,.323,(1.,.446,.217),(3.232,-5.656,.53)).visible_glossy=False
        block('Battiscopa a sinistra',(-2.51,-6.192,.067),(3.746,.11,.134),wood,.008)
        block('Battiscopa a destra',(2.51,-6.192,.067),(3.746,.11,.134),wood,.008)
        for k in (-1,1):
            block('Cornice della parete',(0,-6.162,3.06+k*.054),(8.832,.128,.104),wood,.009)
    add('vetro',(2.13,-6.13,1.17),('Vetro della mappa','SM_Piega','Falda ','SM_Finestra'),180)
    day=studio_mat('Chiarore del corridoio',(.32,.43,.48))
    shade=day.node_tree.nodes['Principled BSDF']
    shade.inputs['Emission Color'].default_value=(.48,.72,1.,1)
    shade.inputs['Emission Strength'].default_value=1.17
    block('Luce oltre la tenda',(2.13,-6.223,1.78),(2.62,.01,1.22),day)
    for k in (-1,1):
        for i in range(3):
            copy(battens,'Fianco della regia',(4.31*k,2.214-i*.92,.151),-90*k)
    baffle=add('tela',(-1.359,2.717,.977),'SM_Pannello')
    for p in (1.359,-1.993,1.993):
        copy(baffle,'Pannello di fondo',(p,2.717,.977))
    cloud=add('soffitto',(0,1.441,3.16),'SM_Nuvola')
    for i in (-1,0,1):
        for y in (1.441,-1.44,-2.86,-4.28):
            if (i,y)!=(0,1.441):copy(cloud,'Isola',(i*2.32,y,3.16))
    # Fondale con i mobili già costruiti. Il microfono si legge anche nel riflesso.
    boom,_=add('leggio',(1.403,-2.097,.68),('SM_','Cavo microfonico'),-42)
    for obj in s.objects:
        if obj.type=='LIGHT':
            obj.data.energy*=.482
    strip('Scrivania',(.07,.52,2.73),133,2.838,.51,(.835,.869,1.),(.11,2.09,1.)).visible_glossy=False
    strip('Quadri',(.11,2.04,2.902),86,2.17,.286,(1.,.764,.528),(.11,2.77,1.74)).visible_glossy=False
    light('Rack',(2.45,.862,2.387),86,1.41,(1.,.604,.274),(1.2,2.07,.72)).visible_glossy=False
    light('Fogliame',(-2.71,1.16,2.39),126,1.54,(1.,.75,.39),(-2.89,2.27,1.04)).visible_glossy=False
    light('Doppiatore',(1.25,-3.761,2.55),194,1.971,(1.,.602,.332),(0,-2.28,1.02)).visible_glossy=False
    light('Tenda del corridoio',(1.45,-4.37,2.19),123,2.901,(.637,.843,1.),(2.,-6.,1.4)).visible_glossy=False
    strip('Riflesso caldo',(-2.,-.845,2.131),35,.25,2.411,(1.,.559,.216),(-1.6,0,1.8)).visible_glossy=False
    main.data.energy*=1.675
    fill.data.energy*=1.36
    for o in s.objects:
        if o.type=='LIGHT':o.visible_transmission=False
    s.world.color=(.023,.031,.051)
    bpy.context.view_layer.update()
    s.view_settings.exposure=-.497
    print('Totale sul set',len(s.objects),flush=True)
    return boom


if 'set' in mode:
    boom=arrange()
    render('regia',(-108,-567,174),(0,0,160),33,2100,1400,36,True)
    render('oltre',(74,-198,178),(-52,0,140),36,1800,1272,33)
    render('incontro',(-310,-394,155),(-15,0,161),26,1968,1350,30)
    if 'porta' in mode:
        boom.location.x=1.179
        boom.location.y=-2.136
        render('dialogo',(-37,171,157),(6,0,153),22,1952,1350,31)
        render('soglia',(-142,113,162),(-96,0,153),29,1744,1296,32)
    render('dalbanco',(-130,156,135),(41,0,157),26,1800,1224,29)
    boom.location.y=-3.48
    boom.location.x=3.012
    render('visione',(0,-476,165),(0,0,160),31,2128,1452,36)
    render('riflessi',(-207,-154,155),(82,0,150),49,1872,1248,30)

    if 'sera' in mode or 'all' in mode:
        for obj in s.objects:
            if obj.type!='LIGHT':continue
            if obj.name.startswith(('Scrivania','Quadri','Fogliame','Rack')):
                obj.data.energy*=.697
            elif obj.name.startswith('Lama'):
                obj.data.energy*=1.32
            else:
                obj.data.energy*=.085
                obj.data.color=(.369,.617,1.)
        s.view_settings.exposure=-.185
        s.world.color=(.012,.013,.028)
        for side in (-1,1):
            # Luce riflessa dalle gole, schermata oltre il vetro.
            rail=strip('Bagliore sulla lesena',(2.18*side,-.17,1.595),3.12,.017,2.77,(1.,.345,.117),
                       (2.18*side,-.09,1.595))
            rail.visible_glossy=rail.visible_transmission=False
            light('Spalla',(3.084*side,-.66,1.93),46,1.57,(1.,.508,.197),
                  (side*2.83,1.109,1.28)).visible_glossy=False
        for x in (-1.71,1.71):
            bpy.ops.object.light_add(type='SPOT',location=(x,-1.036,2.86))
            cone=bpy.context.object
            cone.name='Faro di accento'
            cone.data.energy=155
            cone.data.color=(1.,.605,.296)
            cone.data.spot_size=math.radians(49)
            cone.data.spot_blend=.859
            cone.data.shadow_soft_size=.046
            aim(cone,(x*.8,-.138,.554))
        pin=strip('Targa',(-.24,-.753,3.019),13,1.515,.32,(1.,.653,.28),(0,-.12,2.817))
        pin.visible_glossy=pin.visible_transmission=False
        render('sera',(122,-486,152),(2,0,162),30,2144,1440,38)
