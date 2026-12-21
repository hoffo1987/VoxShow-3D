"""085 · Inventario e totali prima della costruzione, una voce per sessione, fotografie e
brief iniziali, solo Blender MCP, primo piano per tutte le parti. UE e gioco solo a foyer
finito su richiesta esplicita. Scena autonoma, nessuna cancellazione delle scene aperte."""
import bpy
import sys
import runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Saved/085'
OUT.mkdir(exist_ok=True,parents=True)
NAME='SM_Salotto'
VIEWS={
    "01-salotto":((2.44,-4.18,1.97),(0,0,.427),69,1696,1152),
    "02-retro":((-1.83,4.52,1.61),(0,0,.436),69,1696,1080),
    "03-fianco":((3.19,-.805,1.138),(.51,0,.353),47,1336,1088),
    "04-guanciale":((-1.061,-.89,.996),(-.755,-.033,.612),53,1264,1216),
    "05-costa":((.297,-.376,.714),(.087,.132,.591),60,1312,1152),
    "06-braccio":((1.646,-.732,.914),(1.04,-.097,.487),51,1248,1232),
    "07-piede":((-1.37,-.759,.119),(-.958,-.279,.099),63,1288,1112),
    "08-fondo":((-.66,-1.445,-2.61),(0,0,.194),42,1560,980),
    "09-impuntura":((.504,-.757,.534),(.303,-.348,.387),65,1376,1056),
    "10-dorso":((1.113,1.012,.924),(.867,.342,.73),56,1344,1040),
    "11-sotto":((.311,-.527,-.335),(.018,-.235,.108),60,1248,1136),
    "12-fronte":((.008,-4.37,1.12),(0,0,.417),62,1728,976),
    "13-lettura":((-2.54,-4.02,2.411),(-.109,-.256,.413),64,1664,1232),
    "14-distanze":((0,-.411,4.008),(0,-.411,.352),46,1560,1168)
}


def fabric(mat,key):
    # La saia a scala fisica resta continua sul pelo. Sfumature molto più larghe della trama.
    colors={'MI_Ocra':(.493,.103,.043),'MI_Tela':(.89,.481,.153),
            'MI_Petrolio':(.012,.098,.101)}
    if key not in colors:
        basic(mat,'MI_Noce' if key=='MI_Legno' else key)
        return
    c=colors[key]
    mat.diffuse_color=(*c,1)
    tree=mat.node_tree
    add=tree.nodes.new
    link=tree.links.new
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.796
    bs.inputs['Sheen Weight'].default_value=.327 if key=='MI_Ocra' else .196
    bs.inputs['Sheen Tint'].default_value=(*(u**.45 for u in c),1)
    bs.inputs['Sheen Roughness'].default_value=.484
    tc=add('ShaderNodeTexCoord')
    noise=add('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=16.
    noise.inputs['Detail'].default_value=5.
    noise.inputs['Roughness'].default_value=.612
    link(tc.outputs['Object'],noise.inputs[0])
    mul=add('ShaderNodeMixRGB')
    for i,factor in enumerate((.59,1.37)):
        mul.inputs[i+1].default_value=(*(u*factor for u in c),1)
    link(noise.outputs[0],mul.inputs[0])
    uv=add('ShaderNodeVectorMath')
    uv.operation='SCALE'
    uv.inputs['Scale'].default_value=6.25 if key=='MI_Tela' else 1.5
    link(tc.outputs['UV'],uv.inputs[0])
    def texture(suffix):
        tex=add('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(studio['MAPS']/f'T_FoyerSaia_{suffix}.png'),check_existing=False)
        if suffix!='Tinta':
            tex.image.colorspace_settings.name='Non-Color'
        tex.image.pack()
        link(uv.outputs[0],tex.inputs['Vector'])
        return tex.outputs[0]
    shade=add('ShaderNodeMixRGB')
    shade.blend_type='MULTIPLY'
    shade.inputs[0].default_value=.54
    link(mul.outputs[0],shade.inputs[1])
    link(texture("Tinta"),shade.inputs[2])
    link(shade.outputs[0],bs.inputs['Base Color'])
    normal=add("ShaderNodeNormalMap")
    normal.inputs[0].default_value=.49
    flip=add("ShaderNodeVectorMath")
    flip.operation='MULTIPLY_ADD'
    flip.inputs[1].default_value=(1,-1,1)
    flip.inputs[2].default_value=(0,1,0)
    link(texture("Rilievo"),flip.inputs[0])
    link(flip.outputs[0],normal.inputs[1])
    fiber=add('ShaderNodeTexNoise')
    fiber.inputs['Scale'].default_value=2440
    fiber.inputs['Detail'].default_value=1.5
    link(tc.outputs['Object'],fiber.inputs[0])
    bump=add('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.31
    bump.inputs['Distance'].default_value=.00032
    link(fiber.outputs[0],bump.inputs['Height'])
    link(normal.outputs[0],bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])


# Istanziare il set del banco in uno spazio di nomi privato.
studio=runpy.run_path(str(HERE/'Ingresso/banco_blender.py'))['stage'].__globals__
basic=studio['finish']
base_view=studio['set_view']


def view(s,label,quick):
    base_view(s,"01-salotto" if label=="01-banco" else label,quick)


studio.update(OUT=OUT,NAME=NAME,VIEWS=VIEWS,finish=fabric,set_view=view)


def backdrop(s):
    # Il fondale prosegue oltre l'orizzonte anche con la camera al livello dei piedi.
    s.world.use_nodes=True
    nodes=s.world.node_tree.nodes
    link=s.world.node_tree.links.new
    bg=next(n for n in nodes if n.type=='BACKGROUND')
    rays=nodes.new("ShaderNodeLightPath")
    mix=nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.05,.05,.05,1)
    mix.inputs[2].default_value=(.004,.005,.005,1)
    link(rays.outputs["Is Camera Ray"],mix.inputs[0])
    link(mix.outputs[0],bg.inputs['Color'])
    light=bpy.data.lights.new('Rimbalzo','AREA')
    light.energy=3.1
    light.size=.64
    light.size_y=.21
    light.shape='RECTANGLE'
    fill=bpy.data.objects.new('085 · Rimbalzo',light)
    s.collection.objects.link(fill)
    fill.location=(-1.44,-.64,.21)
    studio['aim'](fill,(-.93,-.29,.085))
    fill["low_fill"]=True


def setup(s,obj,paint=True):
    studio['stage'](s,obj,paint=paint)
    for o in s.objects:
        if o.name.startswith('083 · '):
            o.name='085'+o.name[3:]
    backdrop(s)
    s.view_settings.exposure=-.13
    for ob in s.objects:
        if ob.type=='LIGHT' and 'Lama' in ob.name:
            ob.data.energy=120
        if ob.get("ground"):
            ob.scale=(5,5,1)
    return s.name


def build():
    old=bpy.context.window.scene
    prev=sys.path[:]
    try:
        assert bpy.context.mode=='OBJECT'
        s=bpy.data.scenes.new("085 · Tre posti")
        bpy.context.window.scene=s
        s.unit_settings.system='METRIC'
        ns=runpy.run_path(str(HERE/'Ingresso'/f'{NAME}.py'))
        ns['build'].__globals__['Model']=studio['private_model']()
        obj=ns['build'](NAME)
        bpy.context.view_layer.update()
        for mat in obj.data.materials:
            mat.name=mat.name.replace("083 · ","085 · ")
        setup(s,obj)
        return s.name
    finally:
        bpy.context.window.scene=old
        sys.path[:]=prev


def readback(name,imported):
    old=bpy.context.window.scene
    try:
        # Lo stesso set e i medesimi materiali su una copia della mesh di ritorno.
        s=bpy.data.scenes.new("085 · Riscontro visivo FBX")
        bpy.context.window.scene=s
        src=next(o for o in bpy.data.scenes[name].objects if o.name.startswith(NAME))
        fbx=next(o for o in bpy.data.scenes[imported].objects if o.name.startswith(NAME))
        obj=fbx.copy()
        obj.data=fbx.data.copy()
        s.collection.objects.link(obj)
        for i,mat in enumerate(src.data.materials):
            obj.data.materials[i]=mat
        setup(s,obj,False)
        return s.name
    finally:
        bpy.context.window.scene=old


def select(s,i,quick,prefix):
    label=list(VIEWS)[i-1]
    studio['set_view'](s,label,quick)
    for ob in s.objects:
        if ob.get("ground"):
            ob.hide_render=i in (8,11)
        elif ob.get("low_fill"):
            ob.hide_render=i!=7
        elif ob.get("underside"):
            ob.hide_render=i not in (8,11)
    s.cycles.samples=6 if quick else (24 if i in (1,4,13) else 16)
    s.render.resolution_percentage=42 if quick else 100
    s.render.filepath=str(OUT/(prefix+label+".png"))


def shoot(name,indices,quick=False,prefix=None,save=False):
    old=bpy.context.window.scene
    try:
        s=bpy.data.scenes[name]
        bpy.context.window.scene=s
        for i in indices:
            select(s,i,quick,("prova-" if quick else "") if prefix is None else prefix)
            assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=name)
        select(s,13 if s.get("together") else 1,False,"")
        if save:
            file="Lettura.blend" if s.get("together") else "Salotto.blend"
            bpy.data.libraries.write(str(OUT/file),{s},fake_user=True,compress=True)
    finally:
        bpy.context.window.scene=old
