"""Scena fotografica e galleria delle stampe. Per l’esportazione del modello usare Stanze/SM_Stampe.py."""
from pathlib import Path
from math import pi
import sys
import bpy
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Saved'/'060'
sys.path.insert(0,str(out.parents[1]/'Modelli'/'Stanze'))
if not bpy.app.background:
    raise RuntimeError("Avviare con Blender in modalità -b")
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all','hip']
if not (out/'Modello'/'T_Studio_Stampa.png').is_file():
    raise RuntimeError('Prima esportare SM_Stampe in Saved/060/Modello')

from SM_Stampe import build
import SM_Stampe as rig
import bmesh
ranges={}
body=build('SM_Stampe',sections=ranges)
lines=[]
for ob in (body,):
    mesh=ob.data
    mn=tuple(round(min(v.co[i] for v in mesh.vertices)*100,4) for i in range(3))
    mx=tuple(round(max(v.co[i] for v in mesh.vertices)*100,4) for i in range(3))
    slots=[m.name for m in mesh.materials]
    cols=[m for m in s.objects if m.name.startswith('UCX_'+ob.name)]
    lines.append((ob.name,len(mesh.loop_triangles),len(cols),len(slots),mn,mx,slots))
    print(lines[-1],flush=True)
assert [v[2] for v in lines]==[0]
(out/'conteggi.txt').write_text(repr(lines),encoding='utf8')
for obj in list(s.objects):
    if obj.name.startswith('UCX_'):
        bpy.data.objects.remove(obj,do_unlink=True)

def split(key,label):
    section=ranges[key]
    bm=bmesh.new()
    bm.from_mesh(body.data)
    bm.verts.index_update()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in section],context='VERTS')
    mesh=bpy.data.meshes.new(label)
    for slot in body.data.materials:mesh.materials.append(slot)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    child=bpy.data.objects.new(label,mesh)
    s.collection.objects.link(child)
    return child
count=len(body.data.loop_triangles)

obs={}
for j,title in enumerate(('01  La voce','02  Il traghetto')):
    assembly=bpy.data.objects.new(title,None)
    s.collection.objects.link(assembly)
    for k,label in [('frame','Modanature'),('print_set','Passe-partout e foglio'),('back','Sospensione e fermagli')]:
        piece=split((j,k),title+'  •  '+label)
        piece.parent=assembly
        obs[j,k]=piece
    obs[j,'root']=assembly
assert sum(len(o.data.loop_triangles) for o in obs.values() if o.type=='MESH')==count
bpy.data.objects.remove(body,do_unlink=True)
body=obs[0,'frame']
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
        if prefix in ('NoceCornice','Edizione'):item.extension='EXTEND'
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
    if mat.name not in rig.SHADES or not mat.users or mat.name==rig.ART:continue
    base={rig.WOOD:'NoceCornice',rig.TAG:'Edizione',**{k:'Cartone' for k in (rig.MOUNT,rig.CORE,rig.BACK,rig.TAPE)}}.get(mat.name,'Officina')
    nodes(mat,base,*rig.SHADES[mat.name])
    if base=='NoceCornice':
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Coat Weight'].default_value=.21
        bs.inputs['Coat Roughness'].default_value=.315

mat=bpy.data.materials[rig.ART]
nt=mat.node_tree
bs=nt.nodes.get('Principled BSDF')
def node(kind,x,y):
    n=nt.nodes.new("ShaderNode"+kind)
    n.location=(x,y)
    return n
def connect(a,b):nt.links.new(a,b)
uv=node('TexCoord',-1300,40)
frame=node('TexImage',-985,410)
frame.image=bpy.data.images.load(str(out/'Modello'/'T_Studio_Stampa.png'))
frame.extension='EXTEND'
frame.label='La voce    /    Il traghetto'
connect(uv.outputs['UV'],frame.inputs[0])
connect(frame.outputs[0],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.79
bs.inputs['Specular IOR Level'].default_value=.185
scale=node('VectorMath',-1075,-180)
scale.operation='MULTIPLY'
scale.inputs[1].default_value=(9.375,6.094,1)
connect(uv.outputs['UV'],scale.inputs[0])
nm=node('TexImage',-845,-186)
nm.image=bpy.data.images.load(str(out/'Modello'/'T_Cartone_Rilievo.png'),check_existing=True)
nm.image.colorspace_settings.name='Non-Color'
connect(scale.outputs[0],nm.inputs[0])
inv=node('VectorMath',-520,-357)
inv.operation='MULTIPLY_ADD'
inv.inputs[1].default_value=(1,-1,1)
inv.inputs[2].default_value=(0,1,0)
connect(nm.outputs[0],inv.inputs[0])
tissue=node('NormalMap',-267,-460)
tissue.inputs[0].default_value=.451
connect(inv.outputs[0],tissue.inputs['Color'])
connect(tissue.outputs[0],bs.inputs['Normal'])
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

limbo=plane('Fondale',.02001,wall)
strip('Vetrata',(-1.183,-1.34,.96),50,1.435,1.78,(1,.873,.732),(-.39,0,0))
strip('Bordo destro',(1.396,-1.09,.61),44,.688,1.583,(.79,.925,1),(.38,0,0))
strip('Retro',(-.78,.74,.36),18,.713,1.201,(1,.9,.754),(0,0,0))
strip('Retro freddo',(.872,.91,.184),23,.458,1.33,(.873,.928,1),(.32,0,0))
strip('Luce della parete',(0,-.262,.786),15,1.72,.123,(1,.769,.518),(0,0,.146))
strip('Schiarita',(.087,-1.563,-.382),16,1.35,.485,(.877,.916,1),(0,0,-.15))

# La lastra antiriflesso lascia visibile la superficie della carta.
glass=studio_mat('Vetro antiriflesso 2,5 mm',(.936,.973,.983))
tree=glass.node_tree
nodeg=tree.nodes.new
def link(a,b):tree.links.new(a,b)
base=tree.nodes['Principled BSDF']
base.inputs['Roughness'].default_value=.115
base.inputs['Metallic'].default_value=1
tr=nodeg('ShaderNodeBsdfTransparent')
fr=nodeg('ShaderNodeFresnel')
fr.inputs[0].default_value=1.104
mix=nodeg('ShaderNodeMixShader')
link(fr.outputs[0],mix.inputs[0]);link(tr.outputs[0],mix.inputs[1]);link(base.outputs[0],mix.inputs[2])
link(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
mix.location=(225,120)
tree.nodes['Material Output'].location=(503,120)
fr.location=(-135,322)
tr.location=(-146,138)
ink=studio_mat('Inchiostro delle didascalie',(.022,.019,.016))
for j,x in enumerate((-.4,.4)):
    root=obs[j,'root']
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-.01655,0))
    g=bpy.context.object
    g.parent=root
    g.name="Lastra "+str(j+1)
    g.dimensions=(.6245,.0025,.7945)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=g.modifiers.new('Filo molato','BEVEL')
    b.width=.00049
    b.segments=4
    g.data.materials.append(glass)
    g.visible_shadow=False
    obs[j,'glass']=g
    bpy.ops.object.text_add(location=(x,-.01830,-.377),rotation=(pi/2,0,0))
    label=bpy.context.object
    label.name='Didascalia in stanza '+str(j+1)
    label.parent=root
    d=label.data
    d.body=('01   /   LA VOCE','02   /   IL TRAGHETTO')[j]
    d.size=.0172
    d.align_x='CENTER';d.align_y='CENTER'
    d.space_character=1.17
    d.offset=.000103
    d.materials.append(ink)
    obs[j,'label']=label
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
s.cycles.adaptive_threshold=.042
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
s.view_settings.exposure=-.61
s.render.resolution_percentage=48 if 'prova' in mode else 100
s.render.film_transparent=False

def render(name,eye,at,lens,width=1560,height=960,samples=13,save=False):
    if 'all' not in mode and name not in mode and not ('scena' in mode and name=='stampe'):return
    print('Vista',name,flush=True)
    cam.location=Vector(eye)/100
    aim(cam,Vector(at)/100)
    limbo.hide_render=eye[1]>0
    limbo.hide_viewport=limbo.hide_render
    cam.data.shift_x=cam.data.shift_y=0
    if name in ('stampe','frontale','retro'):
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
    s.cycles.samples=max(12,samples) if s.cycles.device=='GPU' else max(8,samples-5)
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

render('stampe',(-76,-246,28),(0,-1,1),59,2300,1440,27,True)
render('frontale',(0,-270,0),(0,0,0),53,2460,1520,25)
render('voce',(-40,-140,0),(-40,-1,0),69,1440,1840,16)
render('traghetto',(40,-140,0),(40,-1,0),69,1440,1840,16)
render('angolo',(-88,-28,53),(-69,-1.78,37),77,1630,1040,24)
render('gola',(92,-24,-8),(69,-1.58,-24),69,1590,1000,20)
render('taglio',(17,-39,-18),(10,-1.53,-34),80,1690,1080,22)
render('tiratura',(-72,-12,-35),(-66,-1.56,-37.4),86,1500,1000,25)
render('sigillo',(74,-11,-35),(65.9,-1.53,-37.4),78,1500,1000,25)
render('collana',(-66,-36,-36),(-40,-1,-37.4),55,1820,918,21)
render('inchiostro',(-30,-25,14),(-46,-1.35,8.5),64,1470,1070,24)
render('lanterna', (18,-33,23),(24,-1.35,16),61,1510,960,24)
render('nave',(46,-64,-6),(48,-1.35,-14),53,1620,1010,21)
render('retro',(51,228,27),(0,0,0),60,2020,1250,18)
render('scheda',(32,34,-23),(40,1.46,-20),62,1520,970,18)
render('anello',(62,22,18),(70,1.72,14),91,1560,936,22)
render('fermaglio',(82,14,-37),(71,1.54,-31),76,1520,1050,20)
render('tampone',(-84,20,47),(-71,1.69,39.6),83,1510,910,18)


if ('all' in mode or 'album' in mode) and 'prova' not in mode:
    views=[
        ["stampe","Le due stampe della regia","La voce e Il traghetto sopra i monitor. Il disco alle spalle del microfono diventa il sole sul lago."],
        ["frontale","Da parete a parete","Due cornici da 66 × 83 cm, a 14 cm l’una dall’altra."],
        ["voce","01  /  La voce","Calotta inclinata, solchi concentrici e cavo sullo sfondo di un profilo urbano."],
        ["traghetto","02  /  Il traghetto","Il battello entra nella luce sotto il promontorio, accanto alla casa del guardiano."],
        ["angolo","Il taglio a mitra","Sui listelli in noce la venatura cambia direzione esattamente sul taglio a 45°."],
        ["gola","La modanatura","La luce segue i due filetti di ottone e la curvatura della gola."],
        ["taglio","Il doppio passe-partout","Il bisello avorio mette in luce il bordo verde della seconda finestra."],
        ["collana","Il margine inferiore","La posizione della didascalia è quella prevista nella sala."],
        ["tiratura","Settima copia","La numerazione a matita precede il titolo."],
        ["sigillo","Il timbro a secco","Il segno della regia affiora in rilievo alla destra della didascalia."],
        ["inchiostro","La griglia","Il retino e la carta affiorano attraverso i colori della capsula."],
        ["lanterna","La balconata","Balaustra, vetri e fascio della lanterna sul lago."],
        ["nave","La traversata","Due ponti vetrati, salvagenti e bandierina in cima all’albero."],
        ["retro","Il retro","Fondo sigillato, fermagli girevoli e sospensione a filo."],
        ["scheda","Scheda di archivio","Titolo, carta, colori e numero dell’esemplare."],
        ["anello","Attacco a D","Un’estremità ripiegata in otto spire attorno al filo teso."],
        ["fermaglio","Il fermaglio","La vite a croce tiene il fermo sul nastro perimetrale."],
        ["tampone","Appoggio a parete","La gomma lascia spazio al filo dietro il pannello."]
    ]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Dittico  •  060'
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
    ws.name="Le stampe della regia  •  Cycles"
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
