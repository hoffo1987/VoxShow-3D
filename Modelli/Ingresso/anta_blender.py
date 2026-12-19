"""097 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Prova in asse sui due FBX. Le scene e i materiali del telaio restano intatti.
"""
import bpy
import json
import runpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/097'
OUT.mkdir(exist_ok=True,parents=True)
SET=runpy.run_path(str(HERE/'portone_blender.py'))
STUDIO=SET['STUDIO']
NAME='SM_AntaIngresso'
VIEWS={
    '01-anta': ((1.38,-3.39,1.42),(.497,-.063,1.109),76,1120,1800),
    '02-retro': ((-.458,3.203,1.239),(.496,-.029,1.108),74,1120,1800),
    '03-ventaglio': ((.832,-1.54,1.86),(.458,-.096,1.863),62,1392,1040),
    '04-maniglione': ((.133,-.947,1.178),(.899,-.138,1.107),53,1040,1864),
    '05-rosetta': ((.654,-.487,1.695),(.919,-.151,1.534),60,1344,1256),
    '06-presa': ((1.22,-.404,.765),(.921,-.18,.735),75,1248,1432),
    '07-stella': ((.224,-.613,1.263),(.46,-.122,1.112),62,1248,1128),
    '08-cerniera': ((.25,.354,1.164),(.026,-.012,1.11),69,1120,1408),
    '09-foro': ((-.138,.112,2.127),(.012,-.009,1.973),80,1224,1368),
    '10-zoccolo': ((.335,-1.31,.402),(.5,-.102,.263),40,1592,968),
    '11-vetro': ((-.11,-.466,.673),(.157,-.101,.541),71,1112,1296),
    '12-bordo': ((1.27,-.204,.093),(.895,-.067,.078),61,1344,1040),
}
MATCH={
    '13-chiuso': ((.303,-6.69,1.53),(0,-.021,1.513),57,1632,1488),
    '14-passaggio': ((-1.09,-5.64,1.51),(-.052,.07,1.465),48,1632,1488),
    '15-aperto': ((.169,5.04,1.47),(0,.17,1.36),42,1536,1416),
    '16-cardine': ((-.643,.427,1.19),(-.997,.082,1.11),66,1176,1184),
    '17-soglia': ((-.576,-.77,.165),(-.79,.031,.071),62,1368,1024),
    '18-sotto': ((-.211,1.15,-.327),(-.364,.841,.075),55,1336,1024),
}


def display(s,obj,source=None):
    bpy.context.window.scene=s
    box,=[o for o in s.objects if o.name.startswith('UCX_')]
    box.hide_render=True
    box.hide_set(True)
    if source:
        for i,mat in enumerate(source.data.materials):
            obj.data.materials[i]=mat
    else:
        STUDIO['STUDIO']['ensure_maps']()
        for mat in obj.data.materials:
            SET['finish'](mat)
    SET['stage'](s,VIEWS)
    for o in s.objects:
        if o.type=='LIGHT':
            o.location+=Vector((.45,0,-.32))
            if o.name.startswith('Setto · Riflesso'):
                o.location.x+=1.02
                o.data.energy*=.66
            if o.name.startswith('Setto · Schiarita'):
                o.location.z+=.71
                o.data.energy*=.70
            STUDIO['STUDIO']['aim'](o,Vector((.5,0,1.11)))
    pictures(s,[])


def context(frame,leaf):
    s=bpy.data.scenes.new('097 · Battenti sul portone')
    bpy.context.window.scene=s
    SET['stage'](s,MATCH)
    s.collection.objects.link(frame.copy())
    for side in (-1,1):
        obj=leaf.copy()
        obj.location=(-side*1.0218,.061,0)
        obj.scale=(side,1,1)
        obj['side']=side
        s.collection.objects.link(obj)
    SET['swing_keys'](s)
    pictures(s,[],MATCH)
    return s


def pictures(sc,shots,views=VIEWS,quick=False):
    bpy.context.window.scene=sc
    for i in [*shots,None]:
        name=next(k for k in views if i is None or k.startswith(f'{i:02}-'))
        sc.camera=next(ob for ob in sc.objects if ob.get('view')==name)
        sc.render.resolution_x,sc.render.resolution_y=views[name][-2:]
        sc.render.resolution_percentage=33 if quick and i else 100
        sc.cycles.samples=4 if quick and i else 10
        if views is MATCH:
            sc.frame_set({14:54,15:91,16:31,17:18,18:53}.get(i,1))
            for o in sc.objects:
                if o.name.startswith('096 · Piano di appoggio'):
                    o.hide_render=i==18
        sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+name+'.png'))
        if i:
            bpy.ops.render.render(write_still=True,scene=sc.name)


def frame_at(index):
    path=OUT.parent/'096/set.json'
    room=bpy.data.scenes[json.loads(path.read_text())[index]]
    return next(o for o in room.objects if o.name.startswith('SM_Portone'))


def run():
    old=bpy.context.window.scene
    try:
        sc,ob=STUDIO['assemble'](NAME,OUT,'097')
        check=runpy.run_path(str(HERE/'controllo_anta.py'))
        fb,mesh=check['roundtrip'](sc,ob)
        display(sc,ob)
        display(fb,mesh,ob)
        room=context(frame_at(1),mesh)
        STUDIO['save'](OUT,'Anta',[sc,fb,room])
        check['motion'](frame_at(0),ob,'sorgente')
        check['motion'](frame_at(1),mesh,'ritorno')
    finally:
        bpy.context.window.scene=old
