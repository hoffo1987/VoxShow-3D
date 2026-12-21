from pathlib import Path
import sys
import bpy,bmesh
import collections
from mathutils import Vector
if not bpy.app.background:
    raise RuntimeError("Usare Blender in background")
out=Path(__file__).resolve().parents[1]/'Saved'/'066'
surfaces=[]
from mathutils.bvhtree import BVHTree
for name in ['SM_Vetrata','SM_LastraRegia']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(out/"Modello"/(name+".fbx")))
    ob=bpy.data.objects[name]
    data=ob.data
    surfaces.append(BVHTree.FromPolygons([v.co.copy() for v in data.vertices],
                                          [tuple(f.vertices) for f in data.polygons],all_triangles=True))
    if name=='SM_Vetrata':
        triangles=[(data.materials[t.material_index].name,tuple(t.center),
                    [tuple(data.vertices[i].co) for i in t.vertices]) for t in data.polygons]
    slots=len(data.materials)
    count=len(data.loop_triangles)
    cols=[m for m in bpy.context.scene.objects if m.name.startswith("UCX_")]
    print(name,ob.dimensions*100,"collisioni",len(cols))
    pane=name=='SM_LastraRegia'
    assert len(cols)==(1 if pane else 7)
    size=Vector((4.24,.014,1.53) if pane else (4.52,.26,3.2))
    assert (ob.dimensions-size).length<.0001
    print('Minimi e massimi', [tuple(round(fn(v.co[i] for v in data.vertices)*100,4) for i in range(3)) for fn in (min,max)])
    uv=data.uv_layers.active.data
    counts=collections.Counter()
    for f in data.polygons:
        material=data.materials[f.material_index].name
        a,b,c=[uv[k].uv.copy() for k in f.loop_indices]
        if abs((b-a).cross(c-a))<1e-14:
            counts[material]+=1
    print('UV degeneri',counts,flush=True)
    bm=bmesh.new()
    bm.from_mesh(data)
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    print('FBX', count, 'triangoli',slots,'materiali. Nessun bordo aperto.',flush=True)
    # Per ciascuna isola si usa un vertice della stessa come polo, anche sui dettagli sotto il mm.
    todo=set(bm.faces)
    bad=[]
    n=0
    while todo:
        seed=todo.pop()
        pt=seed.verts[0].co.copy()
        stack=[seed]
        volume=0
        while stack:
            f=stack.pop()
            v=[a.co-pt for a in f.verts]
            volume+=v[0].dot(v[1].cross(v[2]))
            for e in f.edges:
                for g in e.link_faces:
                    if g in todo:
                        stack.append(g)
                        todo.remove(g)
        n+=1
        if volume<=0:
            bad.append((data.materials[seed.material_index].name,tuple(round(p,4) for p in pt),volume))
    print('Solidi',n,'volumi da correggere',len(bad),bad[:6],flush=True)
    bm.free()
    assert not bad and not counts

hits=surfaces[0].overlap(surfaces[1])
# Un triangolo tangente al bordo esterno è un contatto previsto solo se di gomma.
# Tutti i suoi vertici devono stare dalla parte esterna del piano di appoggio.
pads=set()
for k,_ in hits:
    material,(x,y,z),vertices=triangles[k]
    assert material=="MI_Gomma"
    if abs(x)>2.11:
        d=[abs(p[0])-2.12 for p in vertices]
        pads.add(('fianco',x>0,z>1.77))
    else:
        d=[abs(p[2]-1.77)-.765 for p in vertices]
        pads.add(('traversa',x>0,z>1.77))
    assert min(d)>=-1e-6 and min(d)<=1e-6
print('Contatti tangenti',len(hits),'su',len(pads),'spessori di gomma')
assert len(pads)==8

if '--scene' in sys.argv:
    for label in ('vetrata','regia','esploso'):
        bpy.ops.wm.open_mainfile(filepath=str(out/(label+'.blend')),load_ui=False)
        scene=bpy.context.scene
        disc=[im for im in bpy.data.images if im.source=='FILE']
        print(label,len(scene.objects),'oggetti',len(disc),'mappe')
        missing=[im.name for im in disc if not im.packed_file]
        assert len(disc)>=15 and not missing,missing
        assert scene.render.engine=='CYCLES' and scene.camera
        glass=bpy.data.objects['SM_LastraRegia']
        assert glass.parent.name=='SM_Vetrata' and not glass.visible_shadow
        assert (glass.dimensions-Vector((4.24,.014,1.53))).length<.00001
        assert all(any(obj.type=='FONT' and obj.data.body==label+' / 01' for obj in scene.objects)
                   for label in ('REGIA','SALA'))
        if label=='esploso':
            last=0.
            for frame in range(1,62):
                scene.frame_set(frame)
                y=glass.location.y
                assert y<=last+.00001
                last=y
            assert abs(last+.213)<.00001
            scene.frame_set(1)
        assert abs(glass.location.y)<.00001
    print('Tre scene rilette e controllate in Blender.')
