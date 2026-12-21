"""Rilettura dell'FBX, verifica di quote, UV, sfalsamento e incastri."""
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils.bvhtree import BVHTree

if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base/'Stanze')]
from SM_ParquetStudio import courses,OAK,GOLD,RUBBER

out=base.parent/'Saved'/'068'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(out/'Modello'/'SM_ParquetStudio.fbx'))
obj=bpy.data.objects['SM_ParquetStudio']
mesh=obj.data
print(obj.name,'vertici',len(mesh.vertices),'triangoli',len(mesh.loop_triangles))
assert {mat.name for mat in mesh.materials}=={OAK,GOLD,RUBBER}
assert sum(o.name.startswith('UCX_') for o in bpy.context.scene.objects)==1
assert abs(max(v.co.z for v in mesh.vertices)-.00285)<.000001
assert abs(obj.dimensions.x-8.73974)<.0001
bm=bmesh.new()
bm.from_mesh(mesh)
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
assert all(f.calc_area()>1e-12 for f in bm.faces)
assert bm.calc_volume(signed=True)>0
uv=mesh.uv_layers.active.data
bad=[]
for f in mesh.polygons:
    a,b,c=[uv[k].uv.copy() for k in f.loop_indices]
    if abs((b-a).cross(c-a))<1e-14:
        bad.append(f.index)
    if mesh.materials[f.material_index].name==OAK:
        assert all(0<u<1 and 0<v<1 for u,v in (a,b,c))
print('UV degeneri',len(bad),bad[:8])
assert not bad
tree=BVHTree.FromBMesh(bm)
hits=[(i,j) for i,j in tree.overlap(tree) if i<j and
      not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
print('Intersezioni senza vertici in comune',len(hits),hits[:8])
assert not hits
# Accanto alle spalle il traverso deve coprire lo scarto fra anta e coprifilo.
for x in (-.551,-.54,.54,.551):
    for y in (-3.898,-3.882,-3.872):
        hit,normal,_,_=tree.ray_cast((x,y,.05),(0,0,-1))
        assert hit and abs(hit.z-.00285)<1e-6 and normal.z>.999
for x in (-.51,0,.51):
    for y in (-4.006,-4.,-3.994):
        hit,_,_,_=tree.ray_cast((x,y,.05),(0,0,-1))
        assert hit and .00269<hit.z<.00286
rows=list(courses())
lengths=[b-a for _,row in rows for a,b in zip(row,row[1:])]
print(len(rows),'file',len(lengths),'doghe',min(lengths),max(lengths),'cm')
assert len(rows)==39 and len(lengths)==198 and min(lengths)>=41
assert all(abs(a-b)>=41 for (_,row),(_,other) in zip(rows,rows[1:])
           for a in row[1:-1] for b in other[1:-1])
print('Esito positivo')

if '--scene' in sys.argv:
    for label in ('parquet','sala'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.open_mainfile(filepath=str(out/(label+'.blend')),load_ui=False)
        files=[im for im in bpy.data.images if im.source=='FILE' and im.users]
        assert all(im.packed_file for im in files),[im.name for im in files if not im.packed_file]
        scene=bpy.context.scene
        assert scene.camera and scene.render.engine=='CYCLES'
        parts=scene.objects['SM_ParquetStudio'].children
        assert sum(len(p.data.loop_triangles) for p in parts)==28320
        print(label,len(files),'immagini incorporate',len(parts),'parti')
        if label=='sala':
            door=scene.objects['SM_Porta']
            walls=scene.objects['SM_ParetiStudio']
            assert abs(walls.matrix_world.translation.length)<1e-6
            glass=scene.objects['Vetro del set']
            assert abs(glass.matrix_world.translation.y+4.)<1e-5
            lowest=min((door.matrix_world@v.co).z for v in door.data.vertices)
            highest=max((p.matrix_world@v.co).z for p in parts for v in p.data.vertices)
            print('Gioco sotto la porta in mm',round((lowest-highest)*1000,3))
            assert lowest-highest>.002
