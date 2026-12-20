"""108 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
"""
import bpy
import sys
import runpy
import json
from pathlib import Path
from math import radians
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/108'
OUT.mkdir(exist_ok=True,parents=True)
STUDIO=runpy.run_path(str(HERE/'studio_setto.py'))
QA=runpy.run_path(str(HERE/'controllo_telaio.py'))
NAME='SM_Portone'

VIEWS={
    '01-portone': ((.55,-9.6,1.56),(0,-.021,1.59),46,1800,1040),
    '02-retro': ((-.78,9.9,1.57),(0,.035,1.59),46,1800,1040),
    '03-sopraluce': ((.77,-4.28,1.92),(0,-.073,2.573),41,1896,834),
    '04-marchio': ((.624,-1.64,2.35),(.008,-.074,2.59),55,1472,1040),
    '05-luce': ((.84,-1.53,1.58),(1.377,-.037,1.305),66,1024,2112),
    '06-ventaglio': ((1.06,-.93,1.79),(1.378,-.062,1.915),60,1344,1088),
    '07-stella': ((1.63,-.44,1.27),(1.381,-.073,1.11),62,1264,1176),
    '08-cerniera': ((-.64,.47,1.2),(-1.022,.076,1.11),80,1064,1376),
    '09-perno': ((-.858,.149,1.168),(-1.022,.061,1.167),80,1152,1176),
    '10-zoccolo': ((-1.10,-1.31,.422),(-1.39,-.025,.272),60,1352,1072),
    '11-soglia': ((-.43,-.59,.48),(-.895,.011,.036),56,1328,1104),
    '12-cornice': ((.58,-1.68,2.844),(1.294,-.069,2.677),65,1320,1168),
    '17-corona': ((.31,-4.95,2.05),(0,-.12,2.78),45,1728,740),
    '18-angolo': ((1.57,-1.32,2.563),(2.19,-.107,3.012),40,1400,920),
    '19-stella': ((-.19,-.925,2.885),(0,-.124,3.077),52,1260,820),
    '20-interno': ((.34,4.884,1.92),(0,.267,2.68),39,1560,800),
}
MATCH={
    '13-chiuso': ((.362,-9.36,1.575),(0,-.02,1.59),46,1800,1040),
    '14-passaggio': ((-1.25,-5.51,1.508),(-.062,.07,1.465),48,1696,1544),
    '15-aperto': ((.166,9.6,1.42),(0,.172,1.55),45,1800,1040),
    '16-cardine': ((-.66,.429,1.19),(-1.02,.089,1.11),66,1176,1184),
}


def leaf_reference():
    saved=sys.path[:]
    try:
        sc=bpy.data.scenes.new('108 · Anta di riscontro')
        bpy.context.window.scene=sc
        build=runpy.run_path(str(HERE/'SM_AntaIngresso.py'))['build']
        build.__globals__['Model']=STUDIO['STUDIO']['private_model']()
        leaf=build('SM_AntaIngresso')
        for mat in leaf.data.materials:
            mat.name=mat.name.replace('083 · ','108 · Anta · ')
        return sc,leaf
    finally:
        sys.path[:]=saved


def finish(mat):
    key=mat.name.split(' · ')[-1].split('.')[0]
    STUDIO['finish'](mat,{'MI_Opale':'MI_Smalto','MI_Miele':'MI_Ocra',
                  'MI_Avorio':'MI_Ottone','MI_Ocra':'MI_Ottone'}.get(key,key))
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    if key in ('MI_Opale','MI_Smalto','MI_Miele'):
        color,rough,glow={
            'MI_Opale':((.068,.174,.181,1),.293,.135),
            'MI_Smalto':((.025,.071,.082,1),.352,.10),
            'MI_Miele':((1,.522,.148,1),.33,4.7)}[key]
        shader.inputs['Base Color'].default_value=mat.diffuse_color=color
        shader.inputs['Roughness'].default_value=rough
        shader.inputs['Coat Weight'].default_value=.31
        shader.inputs['Emission Color'].default_value=color
        shader.inputs['Emission Strength'].default_value=glow
    if key=='MI_Noce':
        tint=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB')
        tint.inputs[2].default_value=(.358,.146,.069,1)


def balance(sc):
    for o in sc.objects:
        if o.type=='LIGHT':
            if o.name.startswith('Setto · Finestra'):
                o.location.x-=.95
                o.location.z+=.95
                o.data.energy*=.82
            if o.name.startswith('Setto · Pannello'):
                o.data.energy*=.34
                o.location.z+=1.17
            if o.name.startswith(('Setto · Controluce','Setto · Riflesso','Setto · Schiarita')):
                o.data.energy*=.42
            STUDIO['STUDIO']['aim'](o,Vector((0,0,1.51)))
    sc.world.color=(.075,.125,.139)
    sc.view_settings.exposure=-.86


def stage(sc,views):
    # Vano libero dietro il telaio per leggere bene la luce.
    STUDIO['stage'](sc,0,views)
    for o in sc.objects:
        if o.get('wall'):
            o.hide_render=True
            o.hide_set(True)
        if o.type=='LIGHT':
            o.location.z+=1.51
            o.location.x*=1.24
            o.location.y*=1.31
            o.data.energy*=2.02
            o.data.size*=1.31
            o.data.size_y*=1.31
            STUDIO['STUDIO']['aim'](o,Vector((0,0,1.51)))
    sc.world.color=(.064,.098,.105)
    floor=STUDIO['STUDIO']['private_model']()()
    floor.box('Sfondo',(0,0,-.5),(2200,1800,1))
    # Anche gli studi di anta, vetrata e portale riconoscono questo piano per nome.
    base=floor.finish('096 · Piano di appoggio',24)
    mat=base.data.materials[0]
    mat.name='108 · Piano'
    STUDIO['STUDIO']['finish'](mat,'Sfondo')
    balance(sc)


def display(s,obj,source=None):
    bpy.context.window.scene=s
    if source:
        for i,mat in enumerate(source.data.materials):
            obj.data.materials[i]=mat
    else:
        STUDIO['STUDIO']['ensure_maps']()
        for mat in obj.data.materials:
            finish(mat)
    stage(s,VIEWS)
    pictures(s,[],VIEWS)


def context(frame,leaf):
    sc=bpy.data.scenes.new("108 · Prova delle ante")
    bpy.context.window.scene=sc
    stage(sc,MATCH)
    sc.collection.objects.link(frame.copy())
    for mat in leaf.data.materials:
        finish(mat)
    for side in (-1,1):
        ob=leaf.copy()
        ob.location=(-side*1.0218,.061,0)
        ob.scale=(side,1,1)
        ob['side']=side
        sc.collection.objects.link(ob)
    swing_keys(sc)
    pictures(sc,[],MATCH)
    return sc


def swing_keys(sc):
    """Le due ante di riferimento si aprono insieme trascinando il cursore da 1 a 91."""
    sc.frame_start=1
    sc.frame_end=91
    for ob in sc.objects:
        if ob.get('side'):
            for angle in range(91):
                ob.rotation_euler.z=radians(ob['side']*angle)
                ob.keyframe_insert(data_path='rotation_euler',index=2,frame=angle+1)
    for frame,label in ((1,'Chiuso'),(31,'Cardini'),(54,'Passaggio'),(91,'Aperto')):
        sc.timeline_markers.new(label,frame=frame)
    sc.frame_set(1)


def pictures(sc,shots,views=VIEWS,quick=False):
    bpy.context.window.scene=sc
    for i in [*shots,None]:
        name=next(k for k in views if i is None or k.startswith(f'{i:02}-'))
        sc.camera=next(ob for ob in sc.objects if ob.get('view')==name)
        sc.render.resolution_x,sc.render.resolution_y=views[name][-2:]
        sc.render.resolution_percentage=33 if quick and i else 100
        sc.cycles.samples=4 if quick and i else 7
        if views is MATCH:
            sc.frame_set({14:54,15:91,16:31}.get(i,1))
        sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+name+'.png'))
        if i:
            bpy.ops.render.render(write_still=True,scene=sc.name)


def run(views=()):
    previous=bpy.context.window.scene
    try:
        sc,model=STUDIO['assemble'](NAME,OUT,'108')
        display(sc,model)
        report=QA['roundtrip'](sc)
        fb=bpy.data.scenes[report['scena']]
        mesh,=fb.objects
        display(fb,mesh,model)
        ref,leaf=leaf_reference()
        poses={}
        tags=[]
        for key,n,_ in json.loads(sc['parts']):
            tags.extend([key]*(n-len(tags)))
        for obj,label in ((model,'sorgente'),(mesh,'ritorno')):
            poses[label]=QA['fixture'](obj.data,tags,label)
            test=QA['swing'](obj,leaf,label)
            assert not test['collisioni'] and test['centro_mm']>1.9
        (OUT/'muratura.json').write_text(json.dumps(poses,indent=2))
        runpy.run_path(str(HERE/'verifica_vano.py'))['verify'](model,mesh,leaf)
        room=context(mesh,leaf)
        STUDIO['save'](OUT,'Portone',[sc,fb,room,ref])
        pictures(fb,[n for n in views if n<=12 or n>=17])
        pictures(room,[n for n in views if 13<=n<=16],MATCH)
        return report
    finally:
        bpy.context.window.scene=previous
