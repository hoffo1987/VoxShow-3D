"""Scenografie e foto per i tre modelli 064. Solo Blender in background."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Saved'/'064'
base=out.parents[1]/'Modelli'
sys.path[:0]=[str(base),str(base/'Stanze')]
if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1:]
import serramenti as rig

# Le mappe di base della sala provengono dal generatore comune.
if 'listelli' in mode or 'vano' in mode:
    from finiture import _oak, _cloth, _satin
    dest=out/'Modello'
    for series,bake in (('Vena',_oak),('Fibra',_cloth),('Studio_Satinato',_satin)):
        if not all((dest/f'T_{series}_{kind}.png').is_file() for kind in ('Tinta','Rilievo','Ruvido')):
            bake(dest)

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
           rig.FACE:(1.15,1,1),rig.BORDER:(1.15,1,1)}.get(mat.name,(1,1,1))
    ratio=node('VectorMath',-1440,260)
    ratio.operation='MULTIPLY'
    ratio.inputs[1].default_value=scale
    connect(uv,ratio.inputs[0])
    shift=node('VectorMath',-1270,510)
    shift.name='Origine'
    shift.operation='ADD'
    connect(ratio.outputs[0],shift.inputs[0])
    uv=shift.outputs[0]
    if prefix in ('Fibra','CimosaSala','FeltroCosta'):
        bs.inputs['Sheen Weight'].default_value=.215
        bs.inputs['Sheen Roughness'].default_value=.74
    def tex(kind,y):
        item=node('TexImage',-1230,y)
        path=out/'Modello'/('T_'+prefix+'_'+kind+'.png')
        item.image=bpy.data.images.load(str(path),check_existing=True)
        if kind!='Tinta':item.image.colorspace_settings.name='Non-Color'
        if prefix=='TestaDoghe':item.extension='EXTEND'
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
    nm.inputs['Strength'].default_value=.51 if prefix=='Officina' else .95
    connect(inv.outputs[0],nm.inputs['Color']);connect(nm.outputs[0],bs.inputs['Normal'])


def finish():
    for mat in list(bpy.data.materials):
        if mat.name not in rig.FINISH or mat.get('campione'):continue
        mat['campione']=True
        prefix={rig.OAK:'Vena',rig.NUT:'Vena',rig.FELT:'Fibra',rig.BRASS:'Studio_Satinato',
                rig.FACE:'Fibra',rig.BORDER:'Fibra',rig.STRIPE:'Fibra',rig.TAPE:'CimosaSala',
                rig.STITCH:'CimosaSala',rig.CORD:'CimosaSala',rig.LINER:'FeltroCosta',
                rig.CUT:'TestaDoghe'}.get(mat.name,'Officina')
        nodes(mat,prefix,*rig.FINISH[mat.name])

def repeat(body,parts,label,shift,grain=0):
    root=body.copy()
    root.name=label
    root.location=shift
    s.collection.objects.link(root)
    for p in parts:
        obj=p.copy()
        s.collection.objects.link(obj)
        obj.parent=root
        if grain:
            for slot in obj.material_slots:
                if slot.name not in (rig.OAK,rig.NUT):continue
                mat=slot.material.copy()
                slot.link='OBJECT'
                slot.material=mat
                mat.node_tree.nodes["Origine"].inputs[1].default_value=(grain,.471*grain,0)
    return root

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

s.world.color=(.078,.091,.111)
def plane(name,y,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(-5,y,-3),(5,y,-3),(5,y,5),(-5,y,5)],[],[(0,1,2,3)])
    obj=bpy.data.objects.new(name,mesh)
    s.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj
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
s.cycles.max_bounces=4
s.cycles.transparent_max_bounces=10
s.cycles.sample_clamp_indirect=1.5
s.cycles.sample_clamp_direct=2.8
s.cycles.diffuse_bounces=2
s.render.threads_mode='FIXED'
s.render.threads=5
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.use_persistent_data=True
s.cycles.max_bounces=6
s.cycles.adaptive_threshold=.038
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
s.render.resolution_percentage=48 if 'prova' in mode else 100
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
    s.render.filepath=str(out/(name+'.png'))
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


if 'listelli' in mode:
    import SM_Listelli
    body,pieces=assemble(SM_Listelli)
    finish()
    w=plane('Fondale',.0156,wall)
    strip('Riflesso caldo',(-1.78,-1.23,2.38),142,.88,2.41,(1,.832,.66),(0,0,1.3))
    strip('Luce laterale',(1.95,-.96,1.31),92,.42,2.73,(.75,.87,1),(0,0,1.44))
    strip('Cielo',(0,-.477,3.18),63,2.12,.66,(1,.833,.63),(0,0,2.31))
    strip('Schiarita',(.25,-2.61,.71),56,1.86,1.51,(1,.9,.82),(0,0,1.03))
    strip('Dorso',(-.81,1.19,1.18),91,1.21,2.76,(1,.89,.73),(0,0,1.46))
    render('boiserie',(133,-358,164),(0,-2,134),65,1040,1650,15,True)
    render('corrente',(-68,-39,19),(-35,-5,5),67,1560,975,17)
    render('fresatura',(44,-22,162),(1,-4,150),60,1560,1010,15)
    render('testa',(-59,-26,286),(-36,-4,267),63,1530,940,17)
    w.hide_render=True
    render('piastra',(40,22,251),(30,1,249),61,1350,945,15)
    w.hide_render=False
    repeat(body,pieces,'Modulo sinistro',(-.92,0,0),.37)
    repeat(body,pieces,'Modulo destro',(.92,0,0),.72)
    render('successione',(-215,-440,164),(0,0,136),46,1560,1380,16)
    render('giunto',(-7,-77,28),(45,-4,8),63,1620,940,16)

def stage(label,pos,size,mat,roll=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    ob=bpy.context.object
    ob.name=label
    ob.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if roll:
        b=ob.modifiers.new('Raccordo','BEVEL')
        b.width=roll
        b.segments=4
    ob.data.materials.append(mat)
    return ob


def drape(folds,drop):
    height=123.
    for i,fold in enumerate(folds):
        t=max(0.,min(1.,(drop-.16*i)/.52))
        flat=t*t*(3-2*t)
        pitch=7+22.5*flat
        depth=.93+.04*i
        height-=pitch
        fold.location=(0,-.142,height/100)
        fold.scale=(1,depth+(.29-depth)*flat,pitch/29.5)
    bpy.context.view_layer.update()


if 'vano' in mode:
    import SM_Finestra,SM_Piega,SM_Listelli
    body,hardware=assemble(SM_Finestra)
    fold,cloth=assemble(SM_Piega)
    folds=[fold]+[repeat(fold,cloth,f'Falda {k+1}',(0,0,0)) for k in range(1,4)]
    background,slats=assemble(SM_Listelli)
    background.location=(-.789,3.713,-1)
    finish()
    for sign in (-1,1):
        stage('Spalla',(sign*3.31,0,.61),(4.,.20,7.),wall)
        stage('Architrave' if sign==1 else 'Sottofinestra',(0,0,.61+sign*2.11),(2.62,.2,3.),wall)
    glass=studio_mat('Vetro della parete  ·  14 mm',(.948,.994,.985))
    tree=glass.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.inputs['Metallic'].default_value=1
    bs.inputs['Roughness'].default_value=.103
    through=tree.nodes.new('ShaderNodeBsdfTransparent')
    through.inputs[0].default_value=(.976,.995,.991,1)
    mix=tree.nodes.new('ShaderNodeMixShader')
    fresnel=tree.nodes.new('ShaderNodeFresnel')
    fresnel.inputs[0].default_value=1.24
    tree.links.new(fresnel.outputs[0],mix.inputs[0])
    tree.links.new(through.outputs[0],mix.inputs[1])
    tree.links.new(bs.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
    pane=stage('Vetro della mappa',(0,0,.61),(2.62,.014,1.22),glass)
    pane.visible_shadow=False
    back=studio_mat('Intonaco oltre il vetro',(.152,.195,.197))
    bronze=studio_mat('Zoccolo di fondo',(.096,.048,.021))
    stage('Fondale del corridoio',(0,3.787,.43),(12.,.11,4.7),back)
    stage('Pavimento del corridoio',(0,2.,-1.21),(14.,4.,.08),bronze)
    stage('Soffitto del corridoio',(0,2.,2.08),(14.,4.,.1),back)
    stage('Fascia del corridoio',(0,3.702,1.79),(12.,.04,.12),bronze)
    strip('Riflesso di sinistra',(-2.409,-1.67,1.89),176,1.11,2.44,(1,.833,.683),(-.74,-.1,.88))
    strip('Riempimento',(2.167,-1.49,.809),91,1.203,1.91,(.78,.913,1),(.79,0,.56))
    strip('Taglio caldo',(.25,-.697,2.127),82,2.88,.53,(1,.817,.64),(0,-.1,.773))
    strip('Schiarita',(0,-2.36,-.21),54,2.37,1.287,(1,.956,.897),(0,-.11,.3))
    strip('Vano',(-1.04,3.14,1.873),114,1.18,.387,(1,.732,.489),(-.82,3.72,.414))
    strip('Parete',(1.33,2.351,1.33),71,.81,1.21,(.646,.808,1),(1.4,3.71,.262))
    strip('Controluce',(-1.19,1.37,1.26),69,1.42,.84,(1,.825,.569),(.18,0,.41))
    s.objects['Schiarita'].visible_glossy=False
    s.objects['Riempimento'].visible_glossy=False
    strip('Riflesso di bordo',(2.72,-1.63,1.173),10,.165,2.3,(.76,.912,1.),(.713,0,.689))
    strip('Vela sul fondo',(-2.51,2.74,1.56),77,.646,1.318,(1,.741,.547),(-2.49,3.717,.836))
    # Corsa reversibile in Blender con gli stessi parametri usati dalla stanza.
    for n in range(46):
        drape(folds,n/45.)
        for part in folds:
            part.keyframe_insert('location',frame=1+n)
            part.keyframe_insert('scale',frame=1+n)
    s.frame_start=1
    s.frame_end=46
    s.render.fps=31
    s.frame_set(21)
    render('finestra',(155,-494,109),(0,-8,61),55,2100,1300,18,True)
    s.frame_set(1)
    render('raccolta',(-18,-509,82),(0,-9,61),56,1900,1110,16)
    render('davanzale',(-163,-78,33),(-119,-14,5),68,1570,980,15)
    render('impugnatura',(154,-46,71),(133.34,-15.5,64),43,1210,1530,18)
    render('guida',(143,-32,90),(133.34,-15.5,84),57,1310,1120,17)
    render('marchio',(16,-45,116),(0,-17.6,124.38),69,1430,933,16)
    s.frame_set(30)
    render('pieghe',(-178,-103,127),(-109,-14.2,73),56,1800,1150,18)
    render('cimosa',(109,-43,80),(124,-17.5,76),68,1570,995,17)
    render('terminale',(161,-52,105),(128,-14,119),65,1510,960,14)
    s.frame_set(46)
    render('distesa',(-94,-493,79),(0,-11,61),55,1950,1190,18)
    render('orlo',(-154,-53,18),(-126,-15,6),67,1420,954,18)
    s.frame_set(1)
    pane.hide_render=True
    strip('Riflettore sul richiamo',(-1.399,.377,.99),12,.586,.76,(1,.936,.826),(-1.06,-.142,.86))
    render('rovescio',(-117,9,104),(-106,-14,103),79,1430,932,17)
    pane.hide_render=False
    s.objects['Riflettore sul richiamo'].hide_render=True
    s.frame_set(1)
    for p in hardware:
        if 'Fascia' in p.name:
            p.location.z+=.103
        elif 'Carter' in p.name:
            p.location.y+=.001
    # Il coperchio anteriore e l'asse si separano per la vista di montaggio.
    for p in hardware:
        if 'Albero' in p.name:
            p.location.y-=.107
    render('albero',(76,-87,148),(106,-20,127),68,1700,1050,18)

    if 'stanza' in mode:
        for p in hardware:
            p.location=(0,0,0)
        s.frame_set(17)
        cloud=next((Path(a) for a in mode if a.endswith('.blend')),out.parent/'065'/'nuvola.blend')
        with bpy.data.libraries.load(str(cloud),link=False) as (src,dst):
            dst.objects=['SM_Nuvola','Tiranti','Alimentazione','Profilo opalino','Telaio in noce',
                         'Materassini','Fodera','Cordoncino','Onda','Supporto di posa']
        island,*rest=dst.objects
        assert all(ob is not None for ob in dst.objects)
        # Angolo di presentazione lato finestra. Sono montate le due isole più vicine.
        ceiling=studio_mat('Intonaco del soffitto',(.12,.133,.137))
        stage('Soffitto',(0,-3,2.025),(12,6,.06),ceiling)
        stage('Ritorno laterale',(-2.319,-3,.43),(.098,6,3.2),wall)
        stage('Assito di scena',(0,-3,-1.205),(12,6,.07),bronze)
        for k,x in enumerate((-.19,2.13)):
            item=island.copy() if k else island
            s.collection.objects.link(item)
            item.location=(x,-2.02,1.99)
            for child in rest:
                ob=child.copy() if k else child
                s.collection.objects.link(ob)
                ob.parent=item
            for sign in (-1,1):
                for dx,dy,width,h in ((0,.565*sign,1.937,.044),(1.064*sign,0,.044,.951)):
                    strip('Luce indiretta',(x+dx,-2.02+dy,1.889),3.29*max(width,h),width,h,
                          (1,.729,.466),(x+dx,-2.02+dy,1.995))
        for i in range(2):
            ob=repeat(background,slats,'Rivestimento laterale',(-2.21,-.8-.92*i,-1.02),.416*i)
            ob.rotation_euler.z=math.pi/2
        # Il fondale è uno studio delle quattro finiture, senza gli arredi della partita.
        for lamp_name in ('Riflesso di sinistra','Taglio caldo'):
            s.objects[lamp_name].hide_render=True
        strip('Luce sul listellato',(-1.22,-.735,1.11),24,.534,.924,(1,.764,.531),(-2.21,-1.172,.38))
        strip('Luce in alto',(-.861,-3.381,.51),83,1.65,.91,(1,.837,.681),(-.19,-2.02,1.761))
        strip('Luce della stanza',(-1.47,-2.39,1.13),156,1.30,1.22,(1,.827,.636),(-.63,0,.68))
        s.objects['Luce in alto'].visible_glossy=False
        s.objects['Luce della stanza'].visible_glossy=False
        s.objects['Luce sul listellato'].visible_glossy=False
        render('stanza',(93,-519,45),(-43,0,131),32,2160,1728,20,True)

if 'album' in mode:
    views=[
        ('finestra','La finestra della sala','Quattro falde a metà della corsa. Il vetro appartiene al fondale.'),
        ('raccolta','Tenda raccolta','La prima e la quarta falda hanno profondità diverse.'),
        ('distesa','Tenda abbassata','L’orlo arriva a 5 cm dal davanzale.'),
        ('pieghe','I sormonti','La stoffa si tende in corrispondenza dei richiami.'),
        ('cimosa','La cimosa','Doppia bordatura e impunture a filo caldo.'),
        ('orlo','La curva dell’orlo','La trama segue lo sviluppo della piega.'),
        ('rovescio','Un passante','Il cordino si ferma sul rovescio della tasca. Vetro nascosto per lo scatto.'),
        ('impugnatura','La presa','Tirante tornito e anello di ottone.'),
        ('guida','La guida','Boccola scura e doppio cordone a tre capi.'),
        ('terminale','Il terminale','Due coppie di fermi sotto il binario.'),
        ('marchio','L’intarsio','Sette segni di ottone incassati nella fascia.'),
        ('albero','Il rinvio','Asse e fascia separati per mostrare il tamburo avvolgicavo.'),
        ('davanzale','L’appoggio','Profilo in noce, sottosquadro e doppia linea trasversale.'),
        ('boiserie','Un modulo della boiserie','Sedici elementi con passo di 57,5 mm.'),
        ('successione','La parete','La venatura cambia all’affiancamento di tre moduli.'),
        ('fresatura','Il profilo','Il taglio ai lati articola il bordo illuminato.'),
        ('testa','Il taglio di testa','Larghezza e profondità diminuiscono in prossimità delle testate.'),
        ('corrente','Il corrente inferiore','Doppio filo, rondella e vite a taglio.'),
        ('giunto','Due correnti','Una pausa fra le estremità delle traverse.'),
        ('piastra','Il dorso','Piastra, viti e impronta della sede sul fondello.'),
    ]
    if (out/'stanza.png').is_file():
        views.insert(0,('stanza','Il lato dello studio verso il corridoio','Studio di finiture con due isole sospese.'))
    gallery=next((Path(a) for a in mode if a.endswith('galleria.blend')),out.parent/'065'/'galleria.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Pareti  •  064'
    images=[]
    for index,(stem,title,caption) in enumerate(views,1):
        image=bpy.data.images.load(str(out/(stem+'.png')))
        image.name=f"{index:02}   {title}"
        image.use_fake_user=True
        image["Descrizione"]=caption
        image.pack()
        if not image.packed_file:
            raise ValueError(stem)
        images.append(image)
    if gallery.is_file():
        with bpy.data.libraries.load(str(gallery),link=False) as (source,dest):
            dest.images=sorted(k for k in source.images if k[0].isdigit())
        for im in dest.images:
            title=im.name[2:].strip()
            im.name=f"{len(images)+1:02d}   Soffitto  ·  {title}"
            im.use_fake_user=True
            assert im.packed_file
            images.append(im)
            views.append(('',title,''))
    print("Tavole incorporate",len(images),flush=True)
    ws=bpy.context.window.workspace
    ws.name="La sala verso il corridoio  •  Cycles"
    for screen in ws.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.type='IMAGE_EDITOR'
                space=area.spaces.active
                space.image=images[0]
                space.mode='VIEW'
                space.show_region_ui=False
                space.show_region_toolbar=False
                try:
                    region=next(r for r in area.regions if r.type=='WINDOW')
                    with bpy.context.temp_override(area=area,region=region):
                        bpy.ops.image.view_all(fit_view=True)
                except RuntimeError as err:
                    print(err)
            elif area.type=='OUTLINER':
                area.spaces.active.display_mode='LIBRARIES'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'galleria.blend'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=str(out/'galleria.blend'),load_ui=True)
    print([(a.type,a.spaces.active.image.name) for a in bpy.context.screen.areas if a.type=="IMAGE_EDITOR"],flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.temp_data() as data:
        with data.libraries.load(str(out/'galleria.blend'),link=False) as (source,dest):
            dest.images=[k for k in source.images if k[0].isdigit()]
        assert len(dest.images)==len(views) and all(im.packed_file for im in dest.images)
        print("Rilette",len(dest.images),"immagini dalla libreria",flush=True)
