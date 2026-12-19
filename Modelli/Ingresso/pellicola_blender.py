"""095 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.

Usare da runpy nella sessione collegata. Nessuna scena esistente viene azzerata.
"""
from pathlib import Path
import runpy
import json
from mathutils import Vector
import bpy

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'Saved/095'
OUT.mkdir(exist_ok=True,parents=True)
NAME = 'SM_Pellicola'
STUDIO = runpy.run_path(str(HERE/'studio_setto.py'))

# Posizioni in metri, focale e dimensioni finali in pixel.
VIEWS={
    '01-cinema': ((-.134,-3.844,.231),(0,-.013,0),62,1728,1280),
    '02-retro': ((-.466,3.669,.245),(-.012,.0,0),60,1632,1224),
    '03-bobina': ((-.285,-2.36,0),(-.285,-.029,0),62.7,1392,1392),
    '04-mozzo': ((-.061,-.89,.273),(-.328,-.039,.014),65,1264,1216),
    '05-pellicola': ((.141,-.883,-.379),(.123,-.026,-.528),61,1584,868),
    '06-fotogrammi': ((.341,-.442,-.62),(.238,-.016,-.542),70,1480,914),
    '07-apertura': ((.492,-.798,.536),(-.01,-.033,.11),61,1280,1176),
    '08-costa': ((.684,-.165,.143),(.194,-.025,.067),64,1196,1340),
    '09-freccia': ((.457,-1.218,.238),(.661,-.028,0),68,1232,1072),
    '10-distanziali': ((-.919,.29,-.561),(-.741,.007,.008-.132),63,1224,1080),
    '11-rovescio': ((.20,.792,-.801),(-.113,.011,-.447),60,1480,1004),
    '12-raggio': ((-.515,-.614,.572),(-.54,-.04,.278),62,1196,1312),
    '16-bronzina': ((-.142,.828,.145),(-.33,.012,.007),63,1224,1148),
    '13-taglio': ((-1.42,-2.67,-1.318),(-.112,-.013,-.089),46,1568,1064)
}
REAR={2,10,11,16}
WALL=.19/.571


def lighting(sc):
    for ob in sc.objects:
        if ob.type!='LIGHT':
            continue
        if ob.name.startswith('Setto · Schiarita'):
            ob.data.energy=66
        if ob.name.startswith('Setto · Lama'):
            ob.data.energy=76
        if ob.name.startswith('Setto · Pannello') and sc.get('bivio'):
            ob.location=(0,-2.36,-.012)
            STUDIO['STUDIO']['aim'](ob,(0,0,0))
            ob.data.size=6.4
            ob.data.size_y=1.28
            ob.data.energy=124


def studio(s,original=None):
    STUDIO['setup'](s,NAME,WALL,VIEWS,original)
    for o in s.objects:
        if o.name.startswith('Setto · Pannello'):
            o.location=(1.03,-1.77,-.085)
            o.data.energy=19
            o.data.size_y=.72
            STUDIO['STUDIO']['aim'](o,Vector((.661,-.022,0)))
            o.rotation_euler.rotate_axis('Z',.58)
    lighting(s)
    pictures(s,[])


def pictures(s,views,quick=False):
    STUDIO['pictures'](s,views,VIEWS,REAR,OUT,quick)


PAIR={
    '14-bivio': ((0,-7.55,.105),(0,-.015,0),57,2416,1024),
    '15-limite': ((2.723,-1.921,.167),(1.857,-.021,.001),62,1620,1120)
}


def placement(source):
    """Ripartire dalle mesh rientrate, nel riferimento frontale di 094."""
    from mathutils.bvhtree import BVHTree
    saved=OUT.parent/'094'
    name=json.loads((saved/'set.json').read_text(encoding="utf-8"))[2]
    base=bpy.data.scenes[name]
    sc=bpy.data.scenes.new('095 · Bivio')
    bpy.context.window.scene=sc
    sc['readback']=True
    for ob in base.objects:
        if ob.type=='MESH' and not ob.get('wall'):
            sc.collection.objects.link(ob.copy())
    reel=next(o for o in source.objects if o.name.startswith(NAME)).copy()
    sc.collection.objects.link(reel)
    reel.location=(1.69,-.0019,.01)
    reel.scale=(.571,)*3
    STUDIO['stage'](sc,0,PAIR)
    for o in sc.objects:
        if o.type=='LIGHT':
            o.data.energy*=1.34
            if o.name.startswith('Setto · Pannello'):
                o.location.y=-2.36
                o.data.size=5.1
                o.data.size_y=1.11
                o.data.energy=94
        if o.get('wall'):
            o.location.z=-.06
            o.scale=(.223,1,.141)
    sc['bivio']=True
    lighting(sc)
    bpy.context.view_layer.update()
    def tree(o):
        mesh=o.data
        mesh.calc_loop_triangles()
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
                    [tuple(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
    bodies=[o for o in sc.objects if o.type=='MESH' and not o.get('wall')]
    assert len(bodies)==5
    trees=list(map(tree,bodies))
    for i,bvh in enumerate(trees):
        assert not any(bvh.overlap(t) for t in trees[:i])
    def span(tag):
        ob=next(o for o in bodies if o.name.startswith(tag))
        xx=[(ob.matrix_world@v.co).x*1000 for v in ob.data.vertices]
        return min(xx),max(xx)
    lo,hi=span(NAME)
    other=span('SM_VoxShow')
    cup=span('SM_Caffe')
    assert abs(cup[0]+hi)<.002
    # Confrontare i due dardi, compresi i quattro fissaggi di ciascuno.
    def arrow_points(ob,folder):
        start=0
        for key,end,_ in json.loads((folder/'parti.json').read_text(encoding="utf-8")):
            if key=='arrow.post.0.wall':
                break
            start=end
        vertices=list(ob.data.vertices)
        return [ob.matrix_world@v.co for v in vertices[start:start+arrow_count]]
    table=json.loads((OUT/'parti.json').read_text(encoding="utf-8"))
    arrow_count=next(end for key,end,_ in table if key=='arrow.face')
    lhs=arrow_points(next(o for o in bodies if o.name.startswith('SM_Caffe')),saved)
    rhs=arrow_points(reel,OUT)
    assert len(rhs)==len(lhs)==arrow_count
    delta=max((Vector((-u.x,u.y,u.z))-v).length for u,v in zip(lhs,rhs))*1000
    assert delta<.001,delta
    gaps=dict(punta_mm=2230-hi,listello_mm=lo-1085,marchio_mm=lo-other[1],
              ocra_mm=2253.7-hi)
    assert min(gaps.values())>0
    gaps['scarto_frecce_mm']=delta
    (OUT/'setto.json').write_text(json.dumps({k:round(v,5) for k,v in gaps.items()},indent=2))
    cupstudio=runpy.run_path(str(HERE/'caffe_blender.py'))
    cupstudio['wall_contacts'](sc,(('SM_VoxShow','093',58),('SM_Caffe','094',15),
                                    (NAME,'095',11)),OUT)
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
        source,obj=STUDIO['assemble'](NAME,OUT,'095')
        studio(source)
        qa=runpy.run_path(str(HERE/'controllo_pellicola.py'))
        info=qa['roundtrip'](source)
        fb=bpy.data.scenes[info['scena']]
        studio(fb,source)
        room=placement(fb)
        STUDIO['save'](OUT,'Pellicola',[source,fb,room])
        pictures(fb,[i for i in views if i not in (14,15)])
        picture_pair(room,[i for i in views if i in (14,15)])
        return info
    finally:
        bpy.context.window.scene=previous
