"""086 · Inventario e totali prima della costruzione, una voce per sessione, fotografie e
brief, sempre Blender tramite MCP. Riscontro d'insieme dei due FBX a qualità da primo piano.
Unreal e partita solo su richiesta esplicita a foyer ultimato.
"""
import json
from pathlib import Path
import runpy
from math import radians
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'Saved/085'
TABLE=OUT.parent/'086'
SOFA_NAME='SM_Salotto'
TABLE_NAME='SM_TavoloLettura'


def geometry(ob):
    pts=[(ob.matrix_world@v.co)*100 for v in ob.data.vertices]
    tri=[tuple(t.vertices) for t in ob.data.loop_triangles]
    return pts,BVHTree.FromPolygons(pts,tri,all_triangles=True)


def measure(sofa,table,legs,base):
    a,at=geometry(sofa)
    b,bt=geometry(table)
    def world(obs):
        return [(ob.matrix_world@v.co)*100 for ob in obs for v in ob.data.vertices]
    def margin(left,right):
        return min(p.y for p in left)-max(p.y for p in right)
    ac,bc=world(legs),world(base)
    # Separazione garantita lungo Y, inclusi i triangoli fra un campione e il successivo.
    distances=dict(arredi=margin(a,b),convessi=margin(ac,bc),tutti=margin(a+ac,b+bc))
    assert min(distances.values())>0 and not at.overlap(bt)
    # Viene misurata anche la distanza euclidea in entrambe le direzioni.
    distances['campione_3d']=min(min(at.find_nearest(p)[3] for p in b),
                                  min(bt.find_nearest(p)[3] for p in a))
    floor=[]
    for pts in (a,b):
        ground=[p for p in pts if abs(p.z)<.0002]
        assert abs(min(p.z for p in pts))<.0002
        # I due arredi sono nella tratta rettilinea del seminato a Y = -149,08.
        assert all(abs(p.x+107)<277 for p in ground)
        floor.append(dict(vertici=len(ground),scarto_mm=max(abs(p.z) for p in ground)*10,
                          dal_seminato_cm=round(min(265+p.y for p in ground)-149.08,4)))
    distances['piede_dal_seminato']=min(265+p.y for p in b if p.z<6)-149.08
    assert distances['piede_dal_seminato']>0 and all(f['dal_seminato_cm']>0 for f in floor)
    return dict(distanze_cm={k:round(v,5) for k,v in distances.items()},pavimento=floor,
                convessi=[len(legs),len(base)],intersezioni=0)


def assemble(studio):
    old=bpy.context.window.scene
    try:
        # Copie indipendenti delle riletture. Nessuno spostamento nei set di origine.
        s=bpy.data.scenes.new("086 · Salotto e calice dagli FBX")
        bpy.context.window.scene=s
        s['together']=True
        def copy_set(file,field,name,count,matrix):
            fb=bpy.data.scenes[json.loads(file.read_text(encoding="utf-8"))[field]]
            def duplicate(ob):
                clone=ob.copy()
                clone.data=ob.data.copy()
                s.collection.objects.link(clone)
                clone.matrix_world=matrix@ob.matrix_world
                return clone
            model,=[duplicate(ob) for ob in fb.objects if ob.name.startswith(name)]
            shapes=[duplicate(ob) for ob in fb.objects if ob.name.startswith("UCX_"+name)]
            assert len(shapes)==count
            return model,shapes
        sofa,legs=copy_set(OUT/"esportazione.json","scena",SOFA_NAME,4,Matrix.Identity(4))
        # VoxFoyer.cpp · Il cambio della direzione Y inverte il segno dell'imbardata.
        pose=Matrix.Translation((.35,-.94,0))@Matrix.Rotation(radians(12),4,'Z')
        table,base=copy_set(TABLE/"misure.json","scena_fbx",TABLE_NAME,3,pose)
        bpy.context.view_layer.update()
        stats=measure(sofa,table,legs,base)
        ref=next(ob for ob in bpy.data.scenes[studio].objects if ob.name.startswith(SOFA_NAME))
        for i,mat in enumerate(ref.data.materials):
            sofa.data.materials[i]=mat
        d=runpy.run_path(str(HERE/'salotto_blender.py'))
        d['setup'](s,sofa,False)
        d['select'](s,13,False,'')
        (OUT/'coppia.txt').write_text(s.name,encoding='utf-8')
        (OUT/'salotto-calice.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
        return dict(scena=s.name,**stats)
    finally:
        bpy.context.window.scene=old
