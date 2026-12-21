"""Rilettura dell'FBX, verifica di quote, UV, tagli della cornice e appoggi."""
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils.bvhtree import BVHTree

if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base/'Stanze')]
from SM_SoffittoStudio import COATS, COLUMNS, ROWS, TRACKS, SPOTS, PALETTE

out=base.parent/'Saved'/'070'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(out/'Modello'/'SM_SoffittoStudio.fbx'))
obj=bpy.data.objects['SM_SoffittoStudio']
mesh=obj.data
print(obj.name,'vertici',len(mesh.vertices),'triangoli',len(mesh.loop_triangles))
assert len(mesh.materials)==11
assert {mat.name for mat in mesh.materials}<=set(COATS)
assert sum(o.name.startswith('UCX_') for o in bpy.context.scene.objects)==1
assert abs(max(v.co.z for v in mesh.vertices)-3.195)<.000001
assert abs(obj.dimensions.x-8.759)<.0001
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
print('UV degeneri',len(bad),bad[:8])
assert not bad
tree=BVHTree.FromBMesh(bm)
hits=[(i,j) for i,j in tree.overlap(tree) if i<j and
      not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
print('Intersezioni senza vertici in comune',len(hits),hits[:8])
for i,j in hits[:6]:
    print([(mesh.materials[mesh.polygons[k].material_index].name,tuple(round(q*100,4) for q in mesh.polygons[k].center)) for k in (i,j)])
assert not hits

def underside(x,y,z):
    hit,n,_,_=tree.ray_cast((x/100,y/100,2.88),(0,0,1))
    assert hit and abs(hit.z*100-z)<.002 and n.z<-.999,(x,y,z,hit,n)

for cx in COLUMNS:
    for cy in ROWS:
        for x,y in ((87,42),(-87,42),(87,-42),(-87,-42),(74,-31)):
            underside(cx+x,cy+y,316)
for y in TRACKS:
    for x in SPOTS:
        for delta in (-1.84,1.84):
            underside(x,y+delta,311.5)
        underside(x,y,315.664)
for x,y in ((0,1),(0,-1),(-1,0),(1,0)):
    p,n,k,_=tree.ray_cast((.013,.61,3.07),(x,y,0))
    assert p and mesh.materials[mesh.polygons[k].material_index].name=='MI_LED'
print('Appoggi, passacavi, asole e luce perimetrale verificati')
bm.free()


if 'scene' in sys.argv:
    for label in ('soffitto','lavanda'):
        bpy.ops.wm.open_mainfile(filepath=str(out/(label+'.blend')),load_ui=False)
        s=bpy.context.scene
        root=s.objects['SM_SoffittoStudio']
        slabs=[o for o in root.children if o.name.startswith('Lastra ')]
        assert len(slabs)==64 and len({o.data for o in slabs})==1
        maps=[im for im in bpy.data.images if im.source=='FILE' and im.users]
        assert maps and all(im.packed_file for im in maps)
        for k,rgb in enumerate(PALETTE):
            root['Luce']=k
            root['Intensità']=.75
            root.update_tag()
            s.frame_set(1)
            for slot,factor in (('MI_LED',6.4),('MI_GolaStudio',29.)):
                shader=bpy.data.materials[slot].node_tree.nodes['Principled BSDF']
                assert abs(shader.inputs['Emission Strength'].default_value-.75*factor)<1e-4
                assert all(abs(a-b)<1e-5 for a,b in zip(rgb,shader.inputs['Emission Color'].default_value))
            if label=='lavanda':
                sign=s.objects['SM_NicchiaStudio'].evaluated_get(bpy.context.evaluated_depsgraph_get())
                assert sign['Luce']==k,(sign['Luce'],k)
                lens=sign.data.materials['MI_LuceNicchia'].evaluated_get(bpy.context.evaluated_depsgraph_get())
                color=lens.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value
                assert all(abs(a-b)<1e-5 for a,b in zip(rgb,color)),(color[:],rgb)
        if label=='lavanda':
            assert sum(o.name.startswith('SM_Faro') for o in s.objects)==10
            assert sum(o.name.startswith('SM_Nuvola') for o in s.objects)==12
            niche=s.objects['SM_NicchiaStudio']
            for n in range(1,9):
                niche['Sala']=n
                niche.update_tag()
                s.frame_set(1)
                visible=[o.name for o in niche.children if not o.hide_render]
                assert visible==[f'SM_NumeroStudio{n:02}'],visible
        print(label,len(s.objects),'oggetti',len(maps),'mappe incorporate e comandi verificati')
