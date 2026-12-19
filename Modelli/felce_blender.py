"""087 · Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.
Set fotografico autosufficiente. Le finiture per Cycles restano isolate dai materiali del gioco.
"""
from pathlib import Path
import runpy
import sys
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Saved/087'
OUT.mkdir(exist_ok=True,parents=True)
NAME='SM_Felce'
VIEWS={
    '01-felce':((1.44,-2.62,1.62),(0,0,.703),84,1248,1680),
    '02-retro':((-1.37,2.52,1.74),(0,0,.704),79,1224,1616),
    '03-profilo':((2.38,.875,1.47),(0,0,.712),62,1248,1600),
    '04-chioma':((.916,-1.339,1.84),(0,0,.925),46,1512,1384),
    '05-pastorale':((.196,-.199,1.38),(.064,.021,1.32),69,1248,1376),
    '06-pinne':((.349,-.593,1.13),(.209,-.298,.873),83,1440,1176),
    '07-sori':((.20,-.203,.325),(.18,-.354,.694),84,1376,1200),
    '08-coppa':((.473,-.811,.648),(0,0,.516),65,1464,1216),
    '09-sede':((.484,-.43,.327),(.063,-.08,.352),65,1304,1160),
    '10-piede':((.328,-.522,.195),(0,0,.092),59,1392,1160),
    '11-fondo':((.095,-.309,-.582),(0,0,.012),62,1376,1160),
    '12-terra':((.019,-.176,.677),(.032,-.098,.637),38,1440,1176),
    '13-smalto':((.337,-.389,.66),(.135,-.145,.596),67,1488,1096),
    '14-assetto':((0,-.031,2.937),(0,0,.816),68,1392,1392)
}
studio=runpy.run_path(str(HERE/'salotto_blender.py'))
base=studio['studio']
original=base['finish']
maps={}


def veins(fertile):
    if fertile in maps:
        return maps[fertile]
    # La costa si ramifica dalla base alla punta. Due file di sori sul solo rovescio maturo.
    n=1024
    Y,X=np.mgrid[0:n,0:n]/n
    x=(X-.02)/.96
    y=((Y%.5)-.25)/.235
    d=np.abs(y)
    back=Y>=.5
    noise=np.random.default_rng(873).random(x.shape)
    phase=(x-.065*d+.019*d**2)*13.1+.043*np.sin(x*30+y*1.78)+.17*np.sign(y)
    def line(t,w):
        return np.exp(-((t-.5-np.floor(t))/w)**2)
    veins=line(phase,.039)*.68+line(phase-.34*(d-.12),.028)*.52*(d>.12)
    costa=np.exp(-(y/(.027+.033*(1-x)))**2)
    fleck=.065*np.sin(23*x+y*3)+.062*np.sin(x*39-y*6)+.016*np.cos(x*104+y*5)
    L=.87+.1*back+.116*noise+.23*x-.064*d+fleck+.207*veins+.074*np.cos(phase*np.pi*2)
    L+=.2*np.exp(-((d-.96)/.044)**2)
    rgb=L[:,:,None]*np.ones((1,1,3))
    rgb+=costa[:,:,None]*np.array([.994,.483,.097])
    h=.21+.167*veins+.214*costa+.145*noise+.073*np.cos(phase*np.pi*2)
    if fertile:
        u=(x-.022*np.sin(y*3))*13.5
        a=(u-np.floor(u)-.5)
        b=(d-.684-.041*np.sin(24*x+y*6))*2.35
        r=(a*a+b*b)**.5
        m=back & (x>.096) & (x<.839)
        spot=m*np.clip((.209+.048*noise-r)*29,0,1)
        ring=spot*(.39+.65*noise+.46*np.exp(-((r-.151)/.04)**2))
        rgb+=m[:,:,None]*np.array([.213,.075,.19])
        inner=.27+.85*np.clip((r+.11*b-.072)*25,0,1)
        rgb=rgb*(1-spot[:,:,None])+(inner*ring)[:,:,None]*np.array([4.61,.297,.38])
        h+=ring*.41
    def packed(label,values):
        img=bpy.data.images.new("087 · "+label,width=n,height=n,alpha=False)
        img.colorspace_settings.name='Non-Color'
        pixels=np.ones((n,n,4),dtype=np.float32)
        pixels[:,:,:3]=values
        img.pixels.foreach_set(pixels.reshape(-1))
        img.update()
        img.pack()
        return img
    result=packed("Nervature",rgb/6),packed("Rilievo",h[:,:,None])
    maps[fertile]=result
    return result


def paint(mat,key):
    if key in ('MI_Noce','MI_Ottone','MI_Metallo','MI_Smalto','Sfondo'):
        original(mat,key)
        return
    palette={
        'MI_Foglia':((.101,.334,.036),.392,.137),
        'MI_Lamina':((.041,.185,.032),.409,.141),
        'MI_Germoglio':((.222,.501,.049),.388,.198),
        'MI_Stelo':((.133,.194,.035),.48,.085),
        'MI_Ceramica':((.804,.731,.559),.215,0),
        'MI_Torba':((.076,.03,.011),.92,0),
        'MI_Corteccia':((.231,.086,.031),.87,0),
        'MI_FibraSecca':((.473,.278,.102),.78,0)}
    col,rough,thin=palette[key]
    tree=mat.node_tree
    add=tree.nodes.new
    link=tree.links.new
    tree.nodes.clear()
    out=add("ShaderNodeOutputMaterial")
    bs=add("ShaderNodeBsdfPrincipled")
    bs.inputs['Roughness'].default_value=rough
    coords=add("ShaderNodeTexCoord")
    def noise(scale,detail=4):
        t=add('ShaderNodeTexNoise')
        t.inputs["Scale"].default_value=scale
        t.inputs["Detail"].default_value=detail
        link(coords.outputs["Object"],t.inputs[0])
        return t.outputs[0]
    def shade(val,lo,hi):
        mix=add('ShaderNodeMixRGB')
        for i,k in enumerate((lo,hi)):
            mix.inputs[i+1].default_value=(*(u*k for u in col),1.)
        link(val,mix.inputs[0])
        return mix.outputs[0]
    def bump(value,height,strength):
        b=add("ShaderNodeBump")
        b.inputs['Distance'].default_value=height
        b.inputs['Strength'].default_value=strength
        link(value,b.inputs['Height'])
        link(b.outputs[0],bs.inputs['Normal'])
    if thin:
        color=shade(noise(6),.33,1.54)
        if key!='MI_Stelo':
            d,h=veins(key=='MI_Lamina')
            def tex(img):
                t=add('ShaderNodeTexImage')
                t.image=img
                link(coords.outputs["UV"],t.inputs[0])
                return t.outputs[0]
            prod=add('ShaderNodeVectorMath')
            prod.operation='MULTIPLY'
            link(color,prod.inputs[0])
            link(tex(d),prod.inputs[1])
            mult=add('ShaderNodeVectorMath')
            mult.operation='SCALE'
            mult.inputs['Scale'].default_value=6.
            link(prod.outputs[0],mult.inputs[0])
            color=mult.outputs[0]
            bump(tex(h),.00064,.553)
        else:
            bump(noise(1100),.00012,.33)
        sub=add('ShaderNodeBsdfTranslucent')
        link(color,sub.inputs[0])
        mix=add('ShaderNodeMixShader')
        mix.inputs[0].default_value=thin
        link(bs.outputs[0],mix.inputs[1])
        link(sub.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out.inputs[0])
    elif key=='MI_Ceramica':
        bs.inputs["Coat Weight"].default_value=.31
        color=shade(noise(21),.82,1.14)
        ramp=add('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.701
        ramp.color_ramp.elements[1].position=.766
        link(noise(587,1),ramp.inputs[0])
        mix=add("ShaderNodeMixRGB")
        mix.inputs[2].default_value=(.207,.092,.032,1.)
        link(ramp.outputs[0],mix.inputs[0])
        link(color,mix.inputs[1])
        color=mix.outputs[0]
        bump(noise(370),.000064,.179)
        link(bs.outputs[0],out.inputs[0])
    else:
        color=shade(noise(335),.01,2.37)
        bump(noise(921,5),.0014,.794)
        link(bs.outputs[0],out.inputs[0])
    link(color,bs.inputs['Base Color'])


def view(s,label,quick):
    studio['base_view'](s,'01-felce' if label=='01-banco' else label,quick)


base.update(OUT=OUT,NAME=NAME,VIEWS=VIEWS,finish=paint,set_view=view)


def small_lights(s):
    # Luce di lettura tra chioma e vaso. Attiva solo nelle viste ravvicinate.
    for i,origin,target,power,size in (
        (7,(.38,-.29,.37),(.176,-.352,.68),6.8,.29),
        (12,(-.043,-.153,.724),(.02,-.122,.634),.51,.121),
        (13,(.254,-.274,.571),(.123,-.141,.607),.576,.122)):
        data=bpy.data.lights.new("087 · Macro",'AREA')
        data.energy=power
        data.size=size
        ob=bpy.data.objects.new("087 · Macro",data)
        ob["spot"]=i
        s.collection.objects.link(ob)
        ob.location=origin
        base['aim'](ob,target)
        ob.hide_render=True


def setup(s,obj,paint_mesh=True):
    base['stage'](s,obj,paint=paint_mesh)
    studio['backdrop'](s)
    # Accordare il fondo al piano nelle viste rasanti.
    mix=next(n for n in s.world.node_tree.nodes if n.type=='MIX_RGB')
    mix.inputs[2].default_value=(.007,.009,.009,1)
    s.view_settings.exposure=-.106
    for ob in s.objects:
        if ob.name.startswith(('083 · ','085 · ')):
            ob.name='087'+ob.name[3:]
        if ob.type=='LIGHT':
            if ob.get("low_fill"):
                ob.hide_render=True
            elif 'Finestra' in ob.name:
                ob.data.energy=281
            elif 'Lama' in ob.name:
                ob.data.energy=82
            elif 'Riflesso' in ob.name:
                ob.data.energy=247
        if ob.get('ground'):
            ob.scale=(4,4,1)
    small_lights(s)
    return s.name


def build():
    old=bpy.context.window.scene
    prev=sys.path[:]
    try:
        assert bpy.context.mode=='OBJECT'
        s=bpy.data.scenes.new("087 · Felce a spada")
        bpy.context.window.scene=s
        d=runpy.run_path(str(HERE/'Ingresso'/'SM_Felce.py'))
        d['build'].__globals__['Model']=base['private_model']()
        obj=d['build'](NAME)
        bpy.context.view_layer.update()
        for mat in obj.data.materials:
            mat.name=mat.name.replace("083 · ","087 · ")
        return setup(s,obj)
    finally:
        bpy.context.window.scene=old
        sys.path[:]=prev


def select(s,i,quick,prefix):
    label=list(VIEWS)[i-1]
    view(s,label,quick)
    for ob in s.objects:
        if ob.get("spot"):
            ob.hide_render=ob["spot"]!=i
        if ob.get('ground'):
            ob.hide_render=i==11
        if ob.get('underside'):
            ob.hide_render=i!=11
    s.cycles.samples=5 if quick else (22 if i in (1,4,5,7) else 16)
    s.render.resolution_percentage=40 if quick else 100
    s.render.filepath=str(OUT/(prefix+label+'.png'))


def shoot(name,indices,quick=False,prefix=None,save=False):
    old=bpy.context.window.scene
    try:
        s=bpy.data.scenes[name]
        bpy.context.window.scene=s
        for i in indices:
            select(s,i,quick,('prova-' if quick else '') if prefix is None else prefix)
            assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=name)
        select(s,1,False,'')
        if save:
            bpy.data.libraries.write(str(OUT/'Felce.blend'),{s},fake_user=True,compress=True)
    finally:
        bpy.context.window.scene=old

def readback(name,imported):
    old=bpy.context.window.scene
    try:
        # Se si ripetono i controlli il ritorno originale rimane intatto.
        s=bpy.data.scenes.new("087 · Riscontro visivo FBX")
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
