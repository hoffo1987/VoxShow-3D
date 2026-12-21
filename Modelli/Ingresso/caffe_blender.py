"""094 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.

Usare da runpy nella sessione collegata. Nessuna scena esistente viene azzerata.
"""
from pathlib import Path
import runpy
import json
import sys
import bpy

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Saved/094'
OUT.mkdir(exist_ok=True,parents=True)
NAME = 'SM_Caffe'
STUDIO = runpy.run_path(str(HERE/'studio_setto.py'))

# Posizioni in metri, focale e dimensioni finali in pixel.
VIEWS={
    '01-ristoro': ((.297,-3.64,.281),(0,-.013,0),62,1760,1096),
    '02-retro': ((-.391,3.54,.324),(0,.0,0),60,1568,1016),
    '03-tazza': ((.117,-2.191,.206),(.305,-.032,0),61,1480,1360),
    '04-ansa': ((1.41,-.853,.363),(.735,-.034,.147),66,1136,1280),
    '05-bordo': ((.109,-.807,.693),(.286,-.042,.382),59,1488,922),
    '06-ventaglio': ((.464,-1.092,.235),(.273,-.041,.039),65,1216,1144),
    '07-piattino': ((.718,-1.869,-.656),(.354,-.038,-.338),51,1592,882),
    '08-freccia': ((-.456,-1.138,.274),(-.661,-.028,0),66,1232,1072),
    '09-taglio': ((1.77,-2.306,-1.394),(.169,-.019,-.017),43,1656,1072),
    '10-distanziali': ((.618,.122,.152),(.873,.001,.194),59,1192,1092),
    '11-punta': ((-.71,.232,-.205),(-.746,.0,-.138),61,1164,1012),
    '12-fianco': ((1.084,-.254,-.077),(.475,-.039,-.102),62,1284,1148),
    '13-crema': ((.631,-.412,.549),(.532,-.039,.411),67,1312,1004),
}
REAR={2,10,11}
WALL=.19/.571


def studio(s,original=None):
    STUDIO['setup'](s,NAME,WALL,VIEWS,original)
    pictures(s,[])


def pictures(s,views,quick=False):
    STUDIO['pictures'](s,views,VIEWS,REAR,OUT,quick)


PAIR={
    '14-setto': ((-.91,-5.711,.134),(-.658,-.015,0),57,2052,1032),
    '15-limite': ((-2.773,-1.829,.149),(-1.847,-.021,.001),62,1620,1064)
}


def wall_contacts(sc,models=(('SM_VoxShow','093',58),('SM_Caffe','094',15)),out=OUT):
    """Controllo sulle coordinate trasformate delle insegne, in millimetri."""
    wall=next(o for o in sc.objects if o.get('wall'))
    def points(obj):
        return [(obj.matrix_world@v.co)*1000 for v in obj.data.vertices]
    felt=points(wall)
    left,depth,bottom=map(min,zip(*felt))
    right,back,top=map(max,zip(*felt))
    assert abs(depth-back)<.001
    readings={}
    for name,folder,total in models:
        item=next(o for o in sc.objects if o.name.startswith(name))
        pts=points(item)
        spans=json.loads((OUT.parent/folder/'parti.json').read_text(encoding='utf-8'))
        assert len(pts)==spans[-1][1]
        assert all(left<p.x<right and bottom<p.z<top and p.y<=depth+.001 for p in pts)
        start=0
        pins={}
        for key,end,_ in spans:
            support=[p for p in pts[start:end] if abs(p.y-depth)<.001]
            start=end
            if key.endswith('.wall'):
                assert len(support)>=3,key
                pins[key]=dict(vertici=len(support),
                    margine_mm=round(min(min(p.x-left,right-p.x,p.z-bottom,top-p.z)
                                         for p in support),4),
                    scarto_mm=round(max(abs(p.y-depth) for p in support),6))
            else:
                assert not support,key
        assert len(pins)==total
        readings[name]=pins
    (out/'appoggi-setto.json').write_text(json.dumps(readings,indent=2),encoding='utf-8')
    return readings


def placement(source):
    """I due FBX in un riferimento frontale, con origine al centro del marchio sul feltro."""
    from mathutils.bvhtree import BVHTree
    sc=bpy.data.scenes.new('094 · Setto e ristoro')
    bpy.context.window.scene=sc
    sc['readback']=True
    def add_from(original,name,pos,factor):
        ob=next(o for o in original.objects if o.name.startswith(name)).copy()
        sc.collection.objects.link(ob)
        ob.location=pos
        ob.scale=(factor,)*3
        return ob
    names=json.loads((OUT.parent/'093/set.json').read_text(encoding='utf-8'))
    logo=add_from(bpy.data.scenes[names[1]],'SM_VoxShow',(0,-.002,0),1.03)
    cup=add_from(source,'SM_Caffe',(-1.69,-.0019,.01),.571)
    STUDIO['stage'](sc,0,PAIR)
    for o in sc.objects:
        if o.type=='LIGHT':
            o.location.x-=.647
            o.data.energy*=1.24
        if o.get('wall'):
            o.location.z=-.06
            o.scale=(.223,1,.141)
    # Piani di riferimento del setto e listelli di VoxFoyer.cpp.
    Model=STUDIO['STUDIO']['private_model']()
    m=Model()
    for sign in (-1,1):
        m.box('MI_Ottone',(sign*108,-1.1,-5),(1,3,118),.21,.09,4)
        m.box('MI_Ottone',(sign*232, -2,-12),(2.2,7,276),.38,.13,4)
        m.box('MI_Ocra',(sign*226,-3,-6),(1.26,5,212),.26,.11,4)
    bars=m.finish('094 · Filetti di riferimento',2400)
    # Box del muro dietro il tessuto. La superficie anteriore è a 2 cm dal feltro.
    wall=Model()
    wall.box('MI_Noce',(0,3,-6),(520,2,300))
    bg=wall.finish('094 · Fondale',24)
    for o in (bars,bg):
        for mat in o.data.materials:
            mat.name=mat.name.replace('083 · ','094 · Posa · ')
            STUDIO['finish'](mat,mat.name.split(' · ')[-1].split('.')[0])
    bpy.context.view_layer.update()
    def tree(o):
        mesh=o.data
        mesh.calc_loop_triangles()
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
                    [tuple(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
    bt,lt,ct=map(tree,(bars,logo,cup))
    assert not (bt.overlap(lt) or bt.overlap(ct) or lt.overlap(ct))
    def limits(ob):
        pts=[ob.matrix_world@v.co*100 for v in ob.data.vertices]
        return tuple(map(min,zip(*pts))),tuple(map(max,zip(*pts)))
    lower,upper=limits(cup)
    lo,hi=limits(logo)
    assert max(abs(hi[1]),abs(upper[1]))<.0001
    gaps=dict(punta_mm=(223+lower[0])*10,fascia_mm=(-108.5-upper[0])*10,
              marchio_mm=(lo[0]-upper[0])*10,marchio_fascia_mm=(lo[0]+107.5)*10,
              bordo_ocra_mm=(226-.63+lower[0])*10)
    assert min(gaps.values())>0
    wall_contacts(sc)
    (OUT/'setto.json').write_text(json.dumps({k:round(v,4) for k,v in gaps.items()},indent=2))
    picture_pair(sc,[])
    return sc


def picture_pair(sc,numbers,quick=False):
    for i in [*numbers,None]:
        label=next(k for k in PAIR if k.startswith(str(i or 14)))
        sc.camera=next(o for o in sc.objects if o.get('view')==label)
        sc.render.resolution_x,sc.render.resolution_y=PAIR[label][-2:]
        sc.render.resolution_percentage=36 if quick and i else 100
        sc.cycles.samples=4 if quick and i else 10
        sc.render.filepath=str(OUT/(('prova-' if quick and i else '')+label+'.png'))
        if i:
            bpy.context.window.scene=sc
            bpy.ops.render.render(write_still=True,scene=sc.name)


def run(views=()):
    previous=bpy.context.window.scene
    try:
        source,obj=STUDIO['assemble'](NAME,OUT,'094')
        studio(source)
        qa=runpy.run_path(str(HERE/'controllo_caffe.py'))
        info=qa['roundtrip'](source)
        fb=bpy.data.scenes[info['scena']]
        studio(fb,source)
        room=placement(fb)
        STUDIO['save'](OUT,'Caffe',[source,fb,room])
        pictures(fb,[i for i in views if i<14])
        picture_pair(room,[i for i in views if i>=14])
        return info
    finally:
        bpy.context.window.scene=previous
