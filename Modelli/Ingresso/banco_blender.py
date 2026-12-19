"""083 · Inventario e totali prima di modellare. Un oggetto per sessione, foto reali e brief,
Blender MCP, dettagli da primo piano. Prove UE e in gioco solo alla fine su richiesta esplicita.
Eseguire con runpy in Blender MCP, in modalità oggetto. Nessuna scena esistente viene azzerata.
"""
import importlib.util
import json
from pathlib import Path
import runpy
import sys
from math import radians
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "Saved/083"
OUT.mkdir(exist_ok=True, parents=True)
NAME = "SM_BancoIngresso"
MAPS = ROOT / "Saved/Foto/MacroVox/mappe"
# Posizione e bersaglio in metri, focale e dimensioni finali in pixel.
VIEWS = {
    "01-banco": ((2.34,-3.94,2.14),(0,0,.527),72,1680,1250),
    "02-retro": ((-1.64,4.27,1.92),(0,0,.535),72,1680,1250),
    "03-registro": ((.115,-.41,1.87),(.034,-.064,1.05),49,1472,1216),
    "04-campanello": ((.667,-.46,1.212),(.54,-.15,1.085),70,1224,1256),
    "05-cassetta": ((-.421,-.25,1.227),(-.35,-.12,1.046),67,1392,1240),
    "06-biglietti": ((.68,-.488,1.365),(.49,.145,1.118),49,1472,1112),
    "07-maniglia": ((-.319,1.112,.854),(-.11,.321,.72),54,1400,1216),
    "08-penna": ((.411,-.312,1.266),(.289,-.112,1.048),52,1240,1432),
    "09-doghe": ((1.433,-.786,1.235),(.812,-.272,.884),63,1224,1352),
    "10-fondo": ((-1.26,-1.74,-1.74),(0,0,.18),46,1440,1064),
    "11-sopra": ((0,-.02,4.12),(0,0,1.04),51,1800,908),
    "12-targa": ((.319,-1.484,.776),(0,-.32,.57),51,1400,938),
    "13-battente": ((.512,-.352,1.143),(.548,-.158,1.081),55,1280,1080),
    "14-taglio": ((.822,-.031,1.261),(.647,.153,1.135),68,1280,1192),
    "15-feltrino": ((-.315,-.249,1.224),(-.35,-.124,1.046),64,1504,1064),
    "16-accoglienza": ((1.85,-3.96,2.01),(0,0,.722),64,1700,1380),
    "17-appoggio": ((-.324,.616,1.377),(-.576,.121,1.068),59,1376,1232),
}


def private_model():
    # I materiali d'anteprima appartengono solo alla scena del banco.
    spec = importlib.util.spec_from_file_location('comune083',ROOT/'Modelli/comune.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    local = {}
    def material(key):
        if key not in local:
            local[key] = bpy.data.materials.new("083 · "+key)
        return local[key]
    module.material = material
    return module.Model


def assemble():
    if bpy.context.mode!='OBJECT':
        raise ValueError("Occorre la modalità oggetto")
    scene = bpy.data.scenes.new("083 · Accoglienza")
    bpy.context.window.scene = scene
    scene.unit_settings.system='METRIC'
    d = runpy.run_path(str(HERE/(NAME+'.py')))
    d['build'].__globals__['Model'] = private_model()
    obj = d['build'](NAME)
    return scene,obj


def finish(mat,key):
    # Le mappe di FoyerRadica, FoyerBrunito e Graniglia sono prodotte dagli script del 036.
    recipes = {
        'MI_Noce': ((.311,.176,.107),.325,0,'FoyerRadica',(.91,2.22,1)),
        'MI_Ottone': ((.947,.621,.274),.262,.91,'FoyerBrunito',(3.12,3.12,1)),
        'MI_Ceramica': ((.767,.774,.706),.362,0,'Graniglia',(1.37,1.37,1)),
        'MI_Metallo': ((.044,.051,.056),.29,.68),
        'MI_Schermo': ((.009,.014,.017),.28,.25),
        'MI_Smalto': ((.012,.133,.137),.26,.19),
        'MI_Argilla': ((.61,.066,.032),.42,0),
        'MI_Avorio': ((.91,.774,.532),.68,0),
        'MI_Tela': ((.034,.016,.009),.85,0),
        'MI_Ocra': ((.92,.449,.062),.46,.12),
        'Sfondo': ((.027,.058,.061),.57,0)
    }
    color,rough,metal,*mapping = recipes[key]
    tree = mat.node_tree
    nodes = tree.nodes
    link = tree.links.new
    bs = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1)
    mat.diffuse_color=(*color,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if key in ['MI_Noce','MI_Smalto']:
        bs.inputs['Coat Weight'].default_value=.21
        bs.inputs['Coat Roughness'].default_value=.258
    coords = nodes.new('ShaderNodeTexCoord')
    if mapping:
        family, scale = mapping
        uv=nodes.new('ShaderNodeVectorMath')
        uv.operation='MULTIPLY'
        link(coords.outputs['UV'],uv.inputs[0])
        uv.inputs[1].default_value=scale
        def texture(suffix):
            tex=nodes.new('ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(MAPS/f"T_{family}_{suffix}.png"),check_existing=False)
            if suffix!='Tinta':
                tex.image.colorspace_settings.name='Non-Color'
            tex.image.pack()
            link(uv.outputs[0],tex.inputs[0])
            return tex.outputs[0]
        tint=nodes.new('ShaderNodeMixRGB')
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1
        tint.inputs[2].default_value=(*color,1)
        link(texture('Tinta'),tint.inputs[1])
        link(tint.outputs[0],bs.inputs['Base Color'])
        gloss=nodes.new('ShaderNodeMath')
        gloss.operation='MULTIPLY_ADD'
        gloss.inputs[1].default_value=.24 if key=='MI_Ottone' else .41
        gloss.inputs[2].default_value=rough-.093
        link(texture('Ruvido'),gloss.inputs[0])
        link(gloss.outputs[0],bs.inputs['Roughness'])
        invert=nodes.new('ShaderNodeVectorMath')
        invert.operation='MULTIPLY_ADD'
        invert.inputs[1].default_value=(1,-1,1)
        invert.inputs[2].default_value=(0,1,0)
        link(texture('Rilievo'),invert.inputs[0])
        normal=nodes.new('ShaderNodeNormalMap')
        normal.inputs[0].default_value=.37
        link(invert.outputs[0],normal.inputs[1])
        link(normal.outputs[0],bs.inputs['Normal'])
    else:
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=1680 if key!='Sfondo' else 41
        noise.inputs['Detail'].default_value=2.8
        link(coords.outputs['Object'],noise.inputs[0])
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.000124
        bump.inputs['Strength'].default_value=.21 if key in ('MI_Tela','MI_Avorio') else .073
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])


def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def ensure_maps():
    global MAPS
    def available(key):
        return all((MAPS/f"T_{key}_{suffix}.png").is_file()
                   for suffix in ("Tinta","Rilievo","Ruvido"))
    if all(available(k) for k in ("FoyerRadica","FoyerBrunito","Graniglia")):
        return
    MAPS=OUT/"mappe"
    previous=sys.path[:]
    try:
        sys.path.insert(0,str(ROOT/"Tools"))
        if not available("Graniglia"):
            runpy.run_path(str(ROOT/"Tools/seminato.py"))["generate"](MAPS,2048,2)
        if not (available("FoyerRadica") and available("FoyerBrunito")):
            runpy.run_path(str(ROOT/"Tools/finiture_ingresso.py"))["generate"](MAPS)
    finally:
        sys.path[:]=previous


def stage(s,obj,paint=True):
    if paint:
        ensure_maps()
        for mat in obj.data.materials:
            finish(mat,mat.name.split(' · ')[1].split('.')[0])
    for ob in s.objects:
        if ob.name.startswith("UCX_"):
            ob.hide_render=True
            ob.hide_set(True)
    s.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    if any(d.use and d.type==prefs.compute_device_type for d in prefs.devices):
        s.cycles.device='GPU'
    s.cycles.use_denoising=True
    s.cycles.max_bounces=6
    s.cycles.adaptive_threshold=.015
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.exposure=-.44
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new("083 · Ambiente")
    s.world.color=(.192,.229,.264)
    def link(label,data,location):
        ob=bpy.data.objects.new('083 · '+label,data)
        s.collection.objects.link(ob)
        ob.location=location
        return ob
    mesh=bpy.data.meshes.new("083 · Fondo")
    mesh.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)])
    floor=link('Fondale',mesh,(0,0,0))
    floor['ground']=True
    mat=bpy.data.materials.new('083 · Petrolio')
    finish(mat,'Sfondo')
    mesh.materials.append(mat)
    for label,pos,power,w,h,color in (
        ('Finestra',(-1.64,-2.14,3.05),229,2.31,2.71,(1,.85,.697)),
        ('Lama',(2.29,-.38,1.61),94,.57,2.45,(1,.93,.84)),
        ('Riflesso',(1.43,2.27,2.72),201,1.74,2.47,(.81,.902,1)),
        ('Controluce',(-2.04,1.06,2.4),116,1.07,2.11,(1,.737,.517)),
        ('Sotto',(0,-.5,-1.56),54,1.81,1.81,(1,.872,.742))):
        data=bpy.data.lights.new(label,'AREA')
        data.shape='RECTANGLE'
        data.energy=power
        data.color=color
        data.size=w
        data.size_y=h
        lamp=link(label,data,pos)
        lamp['underside']=label=='Sotto'
        aim(lamp,(0,0,.55))
    for label,(pos,target,lens,w,h) in VIEWS.items():
        data=bpy.data.cameras.new(label)
        data.lens=lens
        data.clip_start=.003
        data.sensor_fit='HORIZONTAL'
        cam=link(label,data,pos)
        cam['view']=label
        aim(cam,target)
    set_view(s,"01-banco",False)


def set_view(s,label,quick):
    s.camera=next(ob for ob in s.objects if ob.get('view')==label)
    s.render.resolution_x,s.render.resolution_y=VIEWS[label][-2:]
    s.render.resolution_percentage=46 if quick else 100
    s.cycles.samples=8 if quick else (32 if label[:2] in ("01","02","03","04","05","06","16") else 20)
    for ob in s.objects:
        if ob.get('ground'):
            ob.hide_render=label=="10-fondo"
        elif ob.get('underside'):
            ob.hide_render=label!="10-fondo"
    s.render.filepath=str(OUT/(("prova-" if quick else "")+label+".png"))


def pictures(s,labels,quick=False):
    for label in labels:
        set_view(s,label,quick)
        if label in ("13-battente","15-feltrino"):
            cutaway(s,label=="15-feltrino")
        else:
            bpy.ops.render.render(write_still=True,scene=s.name)
    set_view(s,'01-banco',False)


def cutaway(s,tape):
    # Vista tecnica. Il modello non si muove, si nasconde solo il guscio in una copia.
    import bmesh
    obj=next(ob for ob in s.objects if ob.name.startswith(NAME))
    mesh=obj.data.copy()
    src=obj.data
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        mask=obj.vertex_groups['cassetta' if tape else 'campanello'].index
        group={v.index for v in src.vertices if v.groups[0].group==mask}
        bm.verts.ensure_lookup_table()
        island=set()
        while group:
            ids={group.pop()}
            queue=list(ids)
            while queue:
                v=bm.verts[queue.pop()]
                for e in v.link_edges:
                    k=e.other_vert(v).index
                    if k in group:
                        group.remove(k)
                        ids.add(k)
                        queue.append(k)
            if tape:
                # Togliere coperchio, scala e viti. Conservare mozzi, rondelle e nastro.
                coords=[bm.verts[k].co.z for k in ids]
                # La scala comprende anche le nove tacche chiare sopra il supporto.
                if (min(coords)>1.0506 and max(coords)>1.05143) or 1.0498<min(coords)<1.0506:
                    island.update(ids)
            elif len(ids)>len(island):
                island=ids
        assert len(island)>1000
        bmesh.ops.delete(bm,geom=[bm.verts[k] for k in island],context='VERTS')
        bm.to_mesh(mesh)
        obj.data=mesh
        bpy.ops.render.render(write_still=True,scene=s.name)
    finally:
        obj.data=src
        bm.free()
        if not mesh.users:
            bpy.data.meshes.remove(mesh)


def extend_views(s):
    for label,(pos,target,lens,w,h) in VIEWS.items():
        cam=next((ob for ob in s.objects if ob.get("view")==label),None)
        if not cam:
            cam=bpy.data.objects.new("083 · "+label,bpy.data.cameras.new(label))
            cam['view']=label
            s.collection.objects.link(cam)
        cam.location=pos
        cam.data.clip_start=.003
        cam.data.lens=lens
        cam.data.sensor_fit='HORIZONTAL'
        aim(cam,target)


def include_lamp(s,other):
    """Copia indipendente per la foto comune, mai parte dell'FBX del banco."""
    original,=[ob for ob in other.objects if ob.name.startswith("SM_LampadaIngresso")]
    assert not any(ob.name.startswith("SM_LampadaIngresso") for ob in s.objects)
    lamp=original.copy()
    lamp.data=original.data.copy()
    s.collection.objects.link(lamp)
    lamp.location=(-.61,0,1.04)
    lamp.rotation_euler=(0,0,0)
    lamp.scale=(1,1,1)
    bpy.context.view_layer.update()
    assert abs(min((lamp.matrix_world @ v.co).z for v in lamp.data.vertices)-1.04)<.000002
    return lamp


def save_studio(s,combined=False):
    set_view(s,"16-accoglienza" if combined else "01-banco",False)
    file="Accoglienza.blend" if combined else "Banco.blend"
    bpy.data.libraries.write(str(OUT/file),{s},fake_user=True,compress=True)


def run(views=(),lamp_scene=None):
    """Da MCP. Per le foto 16 e 17 indicare la scena fotografica preparata con il 084."""
    original=bpy.context.window.scene
    previous=sys.path[:]
    try:
        s,obj=assemble()
        stage(s,obj)
        check=runpy.run_path(str(HERE/"controllo_banco.py"))
        summary=check["validate"](s,obj)
        if views:
            pictures(s,[key for key in views if key in list(VIEWS)[:15]])
        save_studio(s)
        if lamp_scene:
            include_lamp(s,bpy.data.scenes[lamp_scene])
            pictures(s,[key for key in views if key in list(VIEWS)[15:]])
            save_studio(s,True)
        return s.name,summary
    finally:
        bpy.context.window.scene=original
        sys.path[:]=previous


def inspect_export(source,readback,views=("01-banco","02-retro","10-fondo","11-sopra")):
    """Rivedere la triangolazione esportata da più lati, illuminata come il sorgente."""
    original=bpy.context.window.scene
    try:
        # Il set e la mesh reimportata non vengono modificati.
        s=bpy.data.scenes.new("083 · Controllo visivo FBX")
        bpy.context.window.scene=s
        s.unit_settings.system='METRIC'
        model,=[o for o in readback.objects if o.name.startswith(NAME)]
        obj=model.copy()
        obj.data=model.data.copy()
        s.collection.objects.link(obj)
        src,=[o for o in source.objects if o.name.startswith(NAME)]
        for i,m in enumerate(src.data.materials):
            obj.data.materials[i]=m.copy()
        # I materiali sono già preparati. Si ricreano solo fondale, luci e camere.
        stage(s,obj,paint=False)
        for label in views:
            set_view(s,label,True)
            s.render.filepath=str(OUT/("fbx-"+label+".png"))
            bpy.ops.render.render(write_still=True,scene=s.name)
        set_view(s,"01-banco",False)
        return s.name
    finally:
        bpy.context.window.scene=original
