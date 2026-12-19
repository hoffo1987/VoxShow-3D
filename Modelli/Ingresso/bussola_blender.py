"""098 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
Studio Cycles della vetrata e controllo della copia FBX. Distanze camere in metri.
"""
import bpy
import sys
import json
import runpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/098'
OUT.mkdir(exist_ok=True,parents=True)
BASE=runpy.run_path(str(HERE/'portone_blender.py'))
STUDIO=BASE['STUDIO']
NAME='SM_Bussola'

VIEWS={
    '01-alba': ((.05,-6.84,1.53),(0,-.098,1.51),56,2032,1584),
    '02-dorso': ((-1.42,6.42,1.74),(0,-.054,1.51),50,1776,1480),
    '03-vestibolo': ((1.33,-2.36,1.63),(-.012,-.096,1.54),39,1568,1440),
    '04-raggi': ((-.16,-2.56,1.52),(0,-.096,1.89),53,1488,1240),
    '05-campanile': ((-.55,-1.85,1.62),(-1.08,-.096,1.974),56,1184,1536),
    '06-cupola': ((1.48,-1.86,1.42),(1.17,-.096,1.84),60,1408,1432),
    '07-ponte': ((.19,-2.43,.825),(0,-.096,.734),54,1536,1176),
    '08-battello': ((-.21,-1.33,.63),(-.056,-.096,.468),49,1488,1032),
    '09-logge': ((.81,-1.31,1.14),(1.29,-.096,.913),56,1408,1456),
    '10-piombo': ((-1.02,-.38,1.78),(-.946,-.096,1.913),58,1296,1200),
    '11-borchia': ((1.73,-.60,.231),(1.893,-.125,.114),61,1328,1168),
    '12-attacco': ((-1.949,-.281,.118),(-1.936,-.142,.064),60,1272,1216),
    '13-ferro': ((2.34,.73,2.48),(1.89,-.068,2.82),55,1344,1096),
    '14-base': ((-2.27,-.55,-.176),(-1.863,-.103,.104),46,1360,1088),
}

CAPTIONS=[
    'Alba sui tetti. Il canale conduce al sole opalino fra il campanile e la cupola.',
    'Dorso prima della posa, con la battuta perimetrale che appoggia sulla muratura.',
    'Il disegno visto di sbieco all’altezza degli occhi.',
    'I due aloni di vetro e le lame di luce dietro i tetti.',
    'Il campanile con bifora e il rondone nel cielo.',
    'Il tamburo finestrato e gli otto spicchi sotto la lanterna.',
    'L’arcata con i conci alterni e le ultime case del canale.',
    'Il battello col tendalino e i riflessi spezzati nell’acqua.',
    'Logge, balconi e ormeggi della riva destra.',
    'Incroci saldati e bordo del vetro sotto il labbro di piombo.',
    'Angolo inferiore con la bordura, i filetti di ottone e il telaio di noce.',
    'Stella in rilievo, ghiera tornita e quattro viti a taglio.',
    'Il fermavetro sul retro con la battuta che chiude il vano.',
    'Appoggio inferiore visto da sotto, prima della posa.',
]


def finish(mat):
    key=mat.name.split(' · ')[-1].split('.')[0]
    if key in ('MI_Noce','MI_Ottone','MI_Metallo'):
        BASE['finish'](mat)
        if key=='MI_Metallo':
            bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value=(.013,.021,.028,1)
            bs.inputs['Roughness'].default_value=.382
        return
    # Tinte e potenze della scena, strie di colata per i primi piani.
    glass={
        'MI_Schermo':((.017,.044,.094),.24),
        'MI_Petrolio':((.018,.154,.181),.4),
        'MI_Smalto':((.047,.394,.425),.54),
        'MI_Parete':((.18,.44,.61),.65),
        'MI_Argilla':((.63,.114,.064),.51),
        'MI_Miele':((1,.335,.072),.76),
        'MI_Ocra':((.99,.625,.135),.98),
        'MI_Avorio':((.99,.814,.495),1.01),
        'MI_Opale':((1,.825,.432),2.05)}
    color,power=glass[key]
    tree=mat.node_tree
    new,link=tree.nodes.new,tree.links.new
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    mat.diffuse_color=(*color,1)
    bs.inputs['Roughness'].default_value=.231
    bs.inputs['Coat Weight'].default_value=.42
    bs.inputs['Coat Roughness'].default_value=.117
    bs.inputs['Emission Strength'].default_value=power
    uv=new('ShaderNodeTexCoord')
    stretch=new('ShaderNodeVectorMath')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(1,3.8,1)
    link(uv.outputs['UV'],stretch.inputs[0])
    noise=new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=7.4
    noise.inputs['Detail'].default_value=4.8
    noise.inputs['Distortion'].default_value=2.2
    link(stretch.outputs[0],noise.inputs[0])
    tint=new('ShaderNodeValToRGB')
    for el,q,k in zip(tint.color_ramp.elements,(.225,.782),(.39,1.29)):
        el.position=q
        el.color=(*[x*k for x in color],1)
    link(noise.outputs[0],tint.inputs[0])
    for pin in ('Base Color','Emission Color'):
        link(tint.outputs[0],bs.inputs[pin])
    pores=new('ShaderNodeTexNoise')
    pores.inputs['Scale'].default_value=185
    pores.inputs['Detail'].default_value=3
    link(uv.outputs['UV'],pores.inputs[0])
    ripple=new('ShaderNodeBump')
    ripple.inputs['Distance'].default_value=.00148
    ripple.inputs['Strength'].default_value=.316
    link(noise.outputs[0],ripple.inputs['Height'])
    bump=new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.000344
    bump.inputs['Strength'].default_value=.25
    link(pores.outputs[0],bump.inputs['Height'])
    link(ripple.outputs[0],bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])


def glint(sc):
    # La patina è quasi nera. Due strisce di luce radente solo per la macro
    # separano il labbro di piombo dalla smerigliatura del vetro.
    for i,(pos,energy,w,h) in enumerate((((-.922,-.205,2.16),2.65,.27,.043),
                                          ((-.712,-.223,2.01),1.85,.058,.27))):
        data=bpy.data.lights.new('098 · Riflesso',type='AREA')
        data.shape='RECTANGLE'
        data.energy=energy
        data.color=(1,.92,.79) if not i else (.79,.93,1)
        data.size=w
        data.size_y=h
        lamp=bpy.data.objects.new('098 · Riflesso',data)
        sc.collection.objects.link(lamp)
        lamp.location=pos
        lamp['glint']=i+1
        lamp.visible_diffuse=False
        lamp.hide_render=True
        STUDIO['STUDIO']['aim'](lamp,Vector((-.946,-.096,1.913)))


def display(sc,obj,source=None):
    bpy.context.window.scene=sc
    if source:
        for i,mat in enumerate(source.data.materials):
            obj.data.materials[i]=mat
    else:
        STUDIO['STUDIO']['ensure_maps']()
        for mat in obj.data.materials:
            finish(mat)
    BASE['stage'](sc,VIEWS)
    for o in sc.objects:
        if o.type=='LIGHT':
            o.data.energy*=.53
    sc.view_settings.exposure=-.73
    glint(sc)
    pictures(sc,[])


def pictures(sc,shots,quick=False):
    bpy.context.window.scene=sc
    for i in [*shots,None]:
        name=next(k for k in VIEWS if i is None or k.startswith(f'{i:02}-'))
        sc.camera=next(ob for ob in sc.objects if ob.get('view')==name)
        sc.render.resolution_x,sc.render.resolution_y=VIEWS[name][-2:]
        sc.render.resolution_percentage=33 if quick and i else 100
        sc.cycles.samples=4 if quick and i else (12 if i in (None,1,2,10,12) else 8)
        sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+name+'.png'))
        for ob in sc.objects:
            if ob.get('glint'):
                ob.hide_render=i!=10
            if ob.name.startswith('096 · Piano di appoggio'):
                ob.hide_render=i==14
        if i:
            bpy.ops.render.render(write_still=True,scene=sc.name)


def complete(sc,obj):
    display(sc,obj)
    validation=runpy.run_path(str(HERE/'controllo_bussola.py'))
    report=validation['roundtrip'](sc)
    fb=bpy.data.scenes[report['scena']]
    mesh,=fb.objects
    display(fb,mesh,obj)
    STUDIO['save'](OUT,'Bussola',[sc,fb])
    captions=[['098/'+label,caption] for label,caption in zip(VIEWS,CAPTIONS,strict=True)]
    (OUT/'didascalie.json').write_text(json.dumps(captions,indent=2,ensure_ascii=False),encoding='utf-8')
    return fb,report


def run(shots=()):
    old=bpy.context.window.scene
    paths=sys.path[:]
    try:
        sc,obj=STUDIO['assemble'](NAME,OUT,'098')
        fb,report=complete(sc,obj)
        pictures(fb,shots)
        return report
    finally:
        bpy.context.window.scene=old
        sys.path[:]=paths
