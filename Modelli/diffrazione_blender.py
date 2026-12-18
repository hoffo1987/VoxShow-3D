"""Scena fotografica e galleria del diffusore. Per l’esportazione del modello usare Stanze/SM_Diffrazione.py."""
from pathlib import Path
import sys
import bpy
from mathutils import Matrix, Vector
out=Path(__file__).resolve().parents[1]/'Saved'/'062'
sys.path.insert(0,str(out.parents[1]/'Modelli'/'Stanze'))
if not bpy.app.background:
    raise RuntimeError("Avviare con Blender in modalità -b")
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all','hip']
if not (out/'Modello'/'T_TestaTasselli_Tinta.png').is_file():
    raise RuntimeError('Prima esportare SM_Diffrazione in Saved/062/Modello')

from SM_Diffrazione import build
import SM_Diffrazione as rig

ranges={}
body=build('SM_Diffrazione',sections=ranges)
lines=[]
for ob in (body,):
    mesh=ob.data
    mn=tuple(round(min(v.co[i] for v in mesh.vertices)*100,4) for i in range(3))
    mx=tuple(round(max(v.co[i] for v in mesh.vertices)*100,4) for i in range(3))
    slots=[m.name for m in mesh.materials]
    cols=[m for m in s.objects if m.name.startswith('UCX_'+ob.name)]
    lines.append((ob.name,len(mesh.loop_triangles),len(cols),len(slots),mn,mx,slots))
    print(lines[-1],flush=True)
assert [v[2] for v in lines]==[1]
(out/'conteggi.txt').write_text(repr(lines),encoding='utf8')
for obj in list(s.objects):
    if obj.name.startswith('UCX_'):
        bpy.data.objects.remove(obj,do_unlink=True)

# La scena resta modificabile per singolo pezzo. Gli intervalli seguono
# l'ordine di costruzione della stessa geometria esportata in FBX.
def split(whole):
    mesh=whole.data
    root=bpy.data.objects.new('Diffusore',None)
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
        # Origine sul centro della base incollata. Ogni tassello si può
        # ruotare intorno al proprio asse senza spostare la fila vicina.
        if len(pieces)<225:
            j,i=divmod(len(pieces),15)
            pivot=Vector(((i-7)*rig.PITCH,-rig.BASE,56+(j-7)*rig.PITCH))/100
            data.transform(Matrix.Translation(-pivot))
            obj.location=pivot
        pieces.append(obj)
    assert sum(len(o.data.loop_triangles) for o in pieces)==len(mesh.loop_triangles)
    bpy.data.objects.remove(whole,do_unlink=True)
    root.name='SM_Diffrazione'
    return root,pieces

body,pieces=split(body)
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
    def tex(kind,y):
        item=node('TexImage',-1230,y)
        path=out/'Modello'/('T_'+prefix+'_'+kind+'.png')
        item.image=bpy.data.images.load(str(path),check_existing=True)
        if kind!='Tinta':item.image.colorspace_settings.name='Non-Color'
        if prefix in (rig.END,rig.EDGE,rig.PLATE):item.extension='EXTEND'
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

for mat in list(bpy.data.materials):
    if mat.name not in rig.SHADES or not mat.users: continue
    prefix={rig.HEAD:rig.END,rig.SIDE:rig.EDGE,rig.LABEL:rig.PLATE,rig.WOOD:'NoceLeggio'}.get(mat.name,'Officina')
    nodes(mat,prefix,*rig.SHADES[mat.name])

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

limbo=plane('Fondale',.01091,wall)
strip('Vetrata',(-1.34,-1.23,1.58),72,1.18,1.56,(1,.89,.76),(-.39,0,.62))
strip('Bordo destro',(1.396,-1.12,1.11),27,.68,1.583,(.79,.925,1),(.38,0,.41))
strip('Retro',(-.78,1.07,1.02),24,.713,1.201,(1,.9,.754),(0,0,.52))
strip('Retro freddo',(.872,.923,.75),29,.458,1.33,(.873,.928,1),(.32,0,.52))
strip('Luce della parete',(0,-.262,1.525),14,1.72,.123,(1,.769,.518),(0,0,.686))
strip('Schiarita',(.087,-1.983,.08),19,1.35,.67,(.877,.916,1),(0,0,.22))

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
s.cycles.max_bounces=3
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
    if 'all' not in mode and name not in mode and not ('scena' in mode and name=='diffusore'):return
    print('Vista',name,flush=True)
    cam.location=Vector(eye)/100
    aim(cam,Vector(at)/100)
    limbo.hide_render=eye[1]>0
    limbo.hide_viewport=limbo.hide_render
    cam.data.shift_x=cam.data.shift_y=0
    if name in ('diffusore','frontale','retro'):
        # Centra il volume proiettato senza cambiare il punto di osservazione.
        import numpy as np
        bpy.context.view_layer.update()
        bounds=[]
        for ob in s.objects:
            if ob.type!='MESH' or ob==limbo or ob.hide_render: continue
            pts=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
            ob.data.vertices.foreach_get('co',pts)
            mat=np.array(cam.matrix_world.inverted() @ ob.matrix_world)
            p=pts.reshape(-1,3) @ mat[:3,:3].T+mat[:3,3]
            uv=-p[:,:2]/p[:,2:3]
            bounds.extend([uv.min(axis=0),uv.max(axis=0)])
        lo=np.min(bounds,axis=0)
        hi=np.max(bounds,axis=0)
        lens=36*.888/max((hi-lo)*[1,width/height])
        cam.data.shift_x,cam.data.shift_y=(hi+lo)/2*lens/36
    cam.data.lens=lens
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.cycles.samples=(5 if 'prova' in mode else max(12,samples)) if s.cycles.device=='GPU' else max(8,samples-5)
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

render('diffusore',(143,-293,145),(0,-8,56),64,2048,1872,24,True)
render('frontale',(0,-355,56),(0,-8,56),64,2048,2048,25)
render('rilievo',(-114,-104,120),(0,-12,70),65,1872,1140,20)
render('fibre',(-14,-42,60),(-.7,-17,48.5),66,1680,1100,26)
render('quattro',(22,-73,68),(3.5,-16,45.55),69,1610,1160,23)
render('taglio',(6,-43,109),(16,-14,85),71,1690,1080,22)
render('angolo',(-79,-51,129),(-49,-14,106),69,1630,1040,24)
render('profilo',(83,-37,128),(54,-7,108),64,1640,1030,22)
render('firma',(35,-38,3.8),(42,-14.5,2),73,1750,990,24)
render('retro',(90,258,94),(0,0,56),60,1840,1720,20)
render('targa',(-8,46,61),(0,.3,56),59,1760,1070,24)
render('guida',(-63,17,98),(-42,.58,91.5),66,1570,1060,25)
render('appoggio',(65,22,110),(50,.6,105),62,1510,960,20)

# Smontaggio solo per le fotografie di dettaglio.
for piece in pieces:
    if piece.name.startswith('Parete'):
        piece.location.y=.054
        piece.location.z=-.048
render('incastro',(-62,17,99),(-42,2.4,89.5),61,1740,1080,26)
for piece in pieces:
    if piece.name.startswith('Parete'):
        piece.location=(0,0,0)
for k,piece in enumerate(pieces[:225]):
    if k//15==5:
        piece.delta_location.y=-.246
render('fila',(-83,-75,67),(-13,-31,43),55,1950,1090,24)
for piece in pieces[:225]:
    piece.delta_location.y=0

# L'inquadratura in scala di regia è disponibile anche da un ramo parallelo.
panel=next((Path(a) for a in mode if a.endswith('.blend')),out.parent/'063'/'pannello.blend')
if panel.exists() and ('all' in mode or 'parete' in mode):
    with bpy.data.libraries.load(str(panel),link=False) as (src,dst):
        dst.objects=['SM_Pannello','Luce radente','Fissaggi a parete','Materassino',
                     'Fodera a canali','Cuciture','Doghe','Traversa','Profilo LED',
                     'Diffusore opalino','Cablaggio']
    root,led,*children=dst.objects
    assert root and led
    assert len(children)==9 and all(item.parent==root for item in children)
    limbo.location.y=.086
    for i,x in enumerate((-1.17,-1.83)):
        plate,bar=(root,led) if i==0 else (root.copy(),led.copy())
        s.collection.objects.link(plate)
        s.collection.objects.link(bar)
        plate.location=(x,.07,-.08)
        plate.scale=(1,1,1.44)
        bar.location=(x,.027,1.267)
        for child in children:
            item=child if i==0 else child.copy()
            s.collection.objects.link(item)
            item.parent=plate
            if i==1 and child.name in ('Doghe','Traversa'):
                # Come in sala, l'offset del legno cambia tra i due pannelli adiacenti.
                for slot in item.material_slots:
                    if slot.name!='MI_Legno':continue
                    variant=slot.material.copy()
                    slot.link='OBJECT'
                    slot.material=variant
                    node=slot.material.node_tree.nodes.get('Origine')
                    if node:node.inputs[1].default_value=(.585,.289,0)
    # Fondale con risalto per i fissaggi a due diverse distanze dalla parete.
    bpy.ops.mesh.primitive_cube_add(size=1,location=(.0,.054,.56))
    shim=bpy.context.object
    shim.name="Distanziale sul fondale"
    shim.dimensions=(1.03,.0862,1.06)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=shim.modifiers.new('Raccordo','BEVEL')
    b.width=.014
    b.segments=4
    shim.data.materials.append(wall)
    strip('Riflesso morbido',(-2.87,-.94,1.79),36,.675,1.564,(1,.873,.751),(-1.83,0,.62))
    s.objects['Vetrata'].data.energy=48
    render('parete',(63,-543,134),(-73,0,63),60,2640,1550,26,True)

if ('all' in mode or 'album' in mode) and 'prova' not in mode:
    views=[
        ("diffusore","Il diffusore della regia","Il campo di masselli è chiuso da una battuta in smalto petrolio e da quattro modanature in noce."),
        ("frontale","Duecentoventicinque pezzi","La disposizione è quella del diffusore originale della sala. Il lato misura 112 cm."),
        ("rilievo","Luce radente","Le coste in luce alternano acero, ciliegio e noce."),
        ("fibre","La sezione del legno","L’anello di accrescimento sulla faccia del massello continua lungo il fianco."),
        ("quattro","Il gruppo centrale","Quattro tappi torniti sulle teste in primo piano e gli elementi più corti attorno."),
        ("taglio","Teste inclinate","Il taglio obliquo delle quote intermedie interrompe il piano degli elementi maggiori."),
        ("fila","Una fila estratta","Vista di montaggio della sesta fila partendo dal basso, estratta in avanti di 24,6 cm."),
        ("angolo","La giunzione","I due profili sono tagliati a quarantacinque gradi. Un filetto di ottone segue il risalto."),
        ("profilo","I fianchi","Una coppia di chiavi di ottone su ciascun lato dello spigolo."),
        ("firma","Il marchio della regia","Sette elementi in ottone su un fondo di smalto."),
        ("retro","Il fondo","I profili orizzontali sono affiancati da quattro appoggi di gomma."),
        ("guida","Guide in presa","Sezione delle due metà del profilo a Z."),
        ("incastro","Guide separate","Il profilo a parete è stato allontanato per mostrare la seconda fila di fissaggi."),
        ("appoggio","Il distanziale","Un tampone arrotondato accanto alle viti del fondo."),
        ("targa","La targa di officina","Le quote dei 225 elementi sono riportate nell’ordine in cui si presentano dal retro."),
    ]
    if (out/'parete.png').exists():
        views.insert(1,("parete","La parete della regia","Il diffusore accanto a due pannelli fonoassorbenti da 144 cm nelle posizioni della sala."))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Rilievi  •  062'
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
    print("Tavole incorporate",len(images),flush=True)
    ws=bpy.context.window.workspace
    ws.name="Il legno della regia  •  Cycles"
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
