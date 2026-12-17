"""Da radice: blender -b --factory-startup --python-exit-code 1 --python Tools/prova_strelitzia.py"""

import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def read_array(items, name, columns, dtype=np.float32):
    data = np.empty(len(items)*columns, dtype=dtype)
    items.foreach_get(name, data)
    return data.reshape(-1, columns)


def check_uv(mesh, points):
    """Come in FVoxFoliage::Sample, con le V ribaltate all'importazione in Unreal."""
    assert len(mesh.uv_layers) >= 3, "Mancano i canali di deformazione"
    surface, stem, blade = [read_array(layer.data, "uv", 2) for layer in mesh.uv_layers[:3]]
    assert all(np.isfinite(uv).all() for uv in (surface, stem, blade)), "Coordinate UV non finite"
    assert surface.min() > 0 and surface.max() < 1, "UV fuori atlante o sul bordo"
    triangles = surface[read_array(mesh.loop_triangles, "loops", 3, np.int32)]
    u, v = triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0]
    assert np.all(u[:, 0]*v[:, 1] != u[:, 1]*v[:, 0]), "Triangolo con UV0 schiacciate"
    normals = read_array(mesh.corner_normals, "vector", 3)
    assert np.allclose(np.linalg.norm(normals, axis=1), 1.), "Normali della sorgente non unitarie"
    corners = read_array(mesh.loops, "vertex_index", 1, np.int32).ravel()
    fields = np.column_stack((stem[:, 0], 1-stem[:, 1], blade[:, 0], 1-blade[:, 1]))
    values = np.empty((len(points), 4), dtype=np.float32)
    values[corners] = fields
    assert np.array_equal(values[corners], fields), "Pesi diversi sullo stesso vertice"
    group, weight, tip, side = values.T
    assert set(np.unique(group)) == set(range(19)), "Attesi vaso e 18 getti con indice intero"
    assert np.all((0 <= weight) & (weight <= 1)), "Peso UV1 fuori scala"
    assert np.all((0 <= tip) & (tip <= 1) & (abs(side) <= 1)), "Coordinate UV2 fuori scala"
    assert not weight[(group == 0) | (points[:, 2] <= 36)].any(), "Vaso o piede mobile"

    counts = []
    # Escludi la costa: con la sola UV0 del gambo la prova potrebbe passare anche
    # se la texture di una lamina fosse ridotta a una singola riga.
    wings = (abs(side[corners]) > .1) & (tip[corners] > .1) & (tip[corners] < .9)
    for index in range(1, 19):
        mask = group == index
        root = points[mask & (points[:, 2] <= 32.5)]
        assert len(root) and np.hypot(*root[:, :2].T).max() < 17, f"Getto {index} fuori terra"
        sample = points[mask & (weight >= .045) & (points[:, 2] > 36)]
        cells = np.floor(sample * (.5, -.5, .5))
        counts.append(len(np.unique(cells, axis=0)))
        assert counts[-1] >= 12, f"Getto {index} con meno di 12 sonde"
        if index <= 16:
            middle = side[mask & (tip > .25) & (tip < .75)]
            assert tip[mask].max() > .99 and len(middle) and middle.min() < -.9 and middle.max() > .9, (
                f"Getto {index} senza punta o con un solo lembo")
            page = surface[wings & mask[corners]]
            assert np.ptp(page, axis=0).min() > .01, f"UV0 della lamina {index} schiacciate"
    print(f"18 getti, {sum(counts)} sonde sulla sorgente, minimo {min(counts)} per getto")
    return group


def check_flowers(mesh, group):
    """Separa spata, sepali e nettario in base all'atlante. Si uniscono nel ricettacolo."""
    from regina import FIELDS, SIZE

    corners = read_array(mesh.loops, "vertex_index", 1, np.int32).ravel()
    u, v = (read_array(mesh.uv_layers[0].data, "uv", 2)*SIZE).T
    parts = np.zeros(len(group), dtype=np.int8)
    for label, name in enumerate(("spathe", "orange", "blue"), 1):
        x, y, w, h = FIELDS[name]
        selected = corners[(u > x) & (u < x+w) & (v > y) & (v < y+h)]
        for index in (17, 18):
            assert index in group[selected], f"Fiore {index} senza {name}"
        parts[selected] = label
    return parts


def check_joints(mesh, points, group):
    """I pezzi di un getto possono avere vertici distinti. Devono toccarsi fino alla radice."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    try:
        assert all(v.is_manifold for v in bm.verts), "Superficie aperta o vertice isolato"
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges), "Bordo aperto o facce discordi"
        # Una componente per ogni superficie continua, senza dipendere dai materiali.
        part = [-1]*len(points)
        for v in bm.verts:
            if part[v.index] != -1 or not group[v.index]:
                continue
            part[v.index] = v.index
            pending = [v]
            while pending:
                current = pending.pop()
                for edge in current.link_edges:
                    other = edge.other_vert(current)
                    if part[other.index] == -1:
                        part[other.index] = v.index
                        pending.append(other)
    finally:
        bm.free()

    faces = read_array(mesh.loop_triangles, "vertices", 3, np.int32)
    assert np.all(group[faces] == group[faces[:, :1]]), "Un triangolo appartiene a più getti"
    coords = points.tolist()
    parts = check_flowers(mesh, group)
    # Sopra le guaine non si devono attraversare due getti diversi.
    high = faces[points[faces, 2].min(axis=1) > 44.5]
    tree = BVHTree.FromPolygons(coords, high.tolist(), all_triangles=True)
    for a, b in tree.overlap(tree):
        i, j = group[high[a, 0]], group[high[b, 0]]
        assert i == j, f"Contatto a riposo tra getti {i} e {j}"
    for index in range(1, 19):
        triangles = faces[group[faces[:, 0]] == index].tolist()
        labels = [part[t[0]] for t in triangles]
        tree = BVHTree.FromPolygons(coords, triangles, all_triangles=True)
        links = {label: set() for label in labels}
        for a, b in tree.overlap(tree):
            if labels[a] != labels[b]:
                if index in (17, 18):
                    i, j = parts[triangles[a][0]], parts[triangles[b][0]]
                    assert not (i and j and i != j), f"Fiore {index}, spata, sepali o nettario si attraversano"
                links[labels[a]].add(labels[b])
                links[labels[b]].add(labels[a])
        pending = {labels[0]}
        while pending:
            label = pending.pop()
            pending.update(links.pop(label, ()))
        assert not links, f"Getto {index} con parti staccate, vertici {points[list(links)]}"


def main():
    if not bpy.app.background:
        raise RuntimeError("Avviare la prova in un processo Blender senza finestra")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Modelli/Stanze"))
    from SM_Pianta import build

    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = build("SM_Pianta")
    bpy.context.view_layer.update()
    mesh = obj.data
    assert {m.name for m in mesh.materials} == {"MI_Strelitzia", "MI_Gres"}, "Materiali inattesi"
    points = 100*read_array(mesh.vertices, "co", 3)
    assert obj.matrix_world.is_identity and np.isfinite(points).all(), "Origine o coordinate non valide"
    assert np.allclose([points[:, 2].min(), points[:, 2].max()], [0, 170], atol=.01), "Altezza o appoggio errati"
    hulls = [o for o in bpy.context.scene.objects if o.name.startswith("UCX_")]
    assert len(hulls) == 1 and hulls[0].name == "UCX_SM_Pianta_00", "Collisione rigida mancante o duplicata"
    assert hulls[0].matrix_world.is_identity, "Trasformazione UCX del vaso cambiata"
    hull = 100*read_array(hulls[0].data.vertices, "co", 3)
    assert np.allclose(hull.min(axis=0), [-15.5, -15.5, 0]) and np.allclose(hull.max(axis=0), [15.5, 15.5, 35]), (
        "Ingombro UCX del vaso cambiato")
    mesh.calc_loop_triangles()
    count = len(mesh.loop_triangles)
    assert 0 < count <= 310_000, f"{count} triangoli fuori limite"
    assert all(t.area >= 1e-12 for t in mesh.loop_triangles), "Triangolo degenere"
    group = check_uv(mesh, points)
    fixed = points[group == 0]
    assert np.isclose(fixed[:, 2].max(), 36., atol=.01), "Altezza del labbro errata"
    assert np.isclose(np.hypot(*fixed[:, :2].T).max(), 19.5, atol=.01), "Diametro del vaso errato"
    check_joints(mesh, points, group)
    print(f"SM_Pianta verificata, {count} triangoli e un volume UCX. Dimensioni in cm {np.ptp(points, axis=0)}")


if __name__ == "__main__":
    main()
