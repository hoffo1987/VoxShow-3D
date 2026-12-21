"""Da radice: blender -b --factory-startup --python-exit-code 1 --python Tools/prova_piantana.py"""

import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def check_contacts(mesh, points):
    """Ogni pezzo deve avere una catena di contatti fino al feltro sotto il piede."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    labels = [-1]*len(points)
    try:
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges), "Bordo aperto o facce discordi"
        assert all(v.is_manifold for v in bm.verts), "Superficie aperta o vertice isolato"
        for start in bm.verts:
            if labels[start.index] != -1:
                continue
            labels[start.index] = start.index
            pending = [start]
            while pending:
                v = pending.pop()
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if labels[w.index] == -1:
                        labels[w.index] = start.index
                        pending.append(w)
    finally:
        bm.free()
    triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
    tree = BVHTree.FromPolygons(points.tolist(), triangles, all_triangles=True)
    links = {k: set() for k in labels}
    count = len(links)
    for i, j in tree.overlap(tree):
        a, b = labels[triangles[i][0]], labels[triangles[j][0]]
        if a != b:
            links[a].add(b)
            links[b].add(a)
    visit = {labels[points[:,2].argmin()]}
    while visit:
        visit.update(links.pop(visit.pop(), ()))
    assert not links, f"Parti senza appoggio presso {points[list(links)[:12]]}"
    return count


def main():
    if not bpy.app.background:
        raise RuntimeError("Avviare la prova in un processo Blender senza finestra")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Modelli/Stanze"))
    from SM_Lettura import build
    from cordone import FLOOR
    from paralume import atlas_uv

    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build("SM_Lettura")
    bpy.context.view_layer.update()
    mesh = obj.data
    assert {m.name for m in mesh.materials} == {"MI_Piantana", "MI_Paralume", "MI_OttoneLettura"}
    points = 100*np.array([v.co[:] for v in mesh.vertices])
    assert obj.matrix_world.is_identity and np.isfinite(points).all()
    assert np.allclose(points[:,2].max(), 165) and np.isclose(points[:,1].min(), -83.715)
    assert np.isclose(points[points[:,1]>-18,2].min(), 0), "Il feltro non è in piano"
    assert np.isclose(points[:,2].min(), FLOOR, atol=.001), "Il cordone penetra nel parquet"
    for i, (center, size) in enumerate((((0,0,62),(27,27,124)), ((0,0,141),(40,40,39)))):
        hull = bpy.data.objects[f"UCX_SM_Lettura_{i:02}"]
        coords = 100*np.array([(hull.matrix_world @ v.co)[:] for v in hull.data.vertices])
        assert np.allclose(coords.mean(axis=0), center) and np.allclose(np.ptp(coords,axis=0), size)
    mesh.calc_loop_triangles()
    uv = np.array([loop.uv[:] for loop in mesh.uv_layers.active.data])
    assert np.isfinite(uv).all() and uv.min() > 0 and uv.max() < 1, "UV fuori atlante"
    tri = uv[np.array([t.loops[:] for t in mesh.loop_triangles])]
    a, b = tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]
    assert np.all(a[:,0]*b[:,1] != a[:,1]*b[:,0]), "Triangolo UV degenere"
    assert np.allclose([n.vector.length for n in mesh.corner_normals], 1.), "Normale non unitaria"
    # Verifica l'appoggio lungo il tratto centrale della treccia, senza includere i raccordi.
    mask = ((uv >= atlas_uv("braid", -.001, .2)) & (uv <= atlas_uv("braid", 1.001, .8))).all(axis=1)
    cord = points[np.array([loop.vertex_index for loop in mesh.loops])[mask]]
    assert np.ptp(cord[np.isclose(cord[:,2], FLOOR, atol=.002),1]) > 30, "Cavo sospeso"
    count = check_contacts(mesh, points)
    print(f"SM_Lettura verificata, {len(mesh.loop_triangles)} triangoli, {count} parti a contatto, 2 UCX")


if __name__ == "__main__":
    main()
