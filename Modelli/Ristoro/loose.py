"""Esporta i pezzi del ristoro separatamente, conservando esattamente le UV della collezione."""
from itertools import product
import json
from math import cos, sin, tau, pi
from pathlib import Path
import sys


def mark(model, start, label, matter, kg, shape, *, end=None, group=None, surface=None,
         radius=None, boxes=None, pull=(0, 0, 0)):
    """Gli intervalli sono indici di vertici prima della triangolazione. Quote in cm."""
    if not hasattr(model, "loose_parts"):
        model.loose_parts = {}
    parts = model.loose_parts
    key = group if group is not None else len(parts)
    stop = len(model.vertices) if end is None else end
    if not 0 <= start < stop <= len(model.vertices) or kg <= 0:
        raise ValueError(f"{label}: intervallo o massa non validi")
    item = parts.setdefault(key, dict(label=label, matter=matter, kg=kg, shape=shape,
                                      surface=surface, radius=radius, boxes=boxes, pull=pull, ranges=[]))
    item["ranges"].append((start, stop))
    # La raccolta e i singoli modelli restano utilizzabili come tavole complete in Blender.
    if _capture is not None and not any(m is model for m in _capture):
        _capture.append(model)


_capture = None


def collision(name, points, item, pivot):
    """Convessi UCX a costo limitato. Le bottiglie hanno spalla e collo separati."""
    import bpy
    import bmesh
    from mathutils import Vector

    low = Vector(min(v[i] for v in points) for i in range(3))
    high = Vector(max(v[i] for v in points) for i in range(3))
    middle = (low+high)*.5
    radii = (high-low)*.5
    base = low.z
    top = item["surface"] if item["surface"] is not None else high.z
    if top <= base:
        raise ValueError(f"{name}: superficie {top} sotto la base {base}")
    shape = item["shape"]
    hulls = []

    def box(center, size):
        hulls.append([Vector(center) + Vector(size)*Vector(sign)*.494 for sign in product((-1,1), repeat=3)])

    def ring(x, y, z, r, count=12):
        return [Vector((x+r*cos(a*tau/count), y+r*sin(a*tau/count), z)) for a in range(count)]

    if item["boxes"]:
        for center, size in item["boxes"]:
            box(center, size)
    elif shape in ("plate", "cylinder", "bottle"):
        r = item["radius"] or min(radii.x, radii.y)*.975
        x, y = middle.x, middle.y
        if shape == "bottle":
            shoulder = base + (top-base)*.63
            neck = base + (top-base)*.79
            bottom = [v for v in points if v.z < shoulder]
            x, y = [(min(v[i] for v in bottom)+max(v[i] for v in bottom))*.5 for i in range(2)]
            r = item["radius"] or .49*min(max(v[i] for v in bottom)-min(v[i] for v in bottom) for i in range(2))
            hulls.append(ring(x,y,base,r*.93)+ring(x,y,shoulder,r)+ring(x,y,neck,r*.46))
            hulls.append(ring(x,y,neck,r*.46,8)+ring(x,y,top,r*.44,8))
        else:
            hulls.append(ring(x,y,base,r)+ring(x,y,top,r))
    elif shape == "ellipsoid":
        hulls.append([middle + radii*Vector((cos(a*tau/10)*cos(b*pi/6),
                                          sin(a*tau/10)*cos(b*pi/6), sin(b*pi/6)))*.977
                      for b in range(-3,4) for a in range(1 if abs(b)==3 else 10)])
    elif shape in ("hull", "box", "tray"):
        # I punti estremi nelle direzioni principali seguono anche gli oggetti inclinati.
        directions = [Vector(s) for s in product((-1,0,1), repeat=3) if any(s)]
        if shape == "tray":
            box((middle.x, middle.y, (base+top)*.5), (radii.x*2, radii.y*2, top-base))
        else:
            hulls.append([middle+(max(points, key=d.dot)-middle)*.986 for d in directions])
    else:
        raise ValueError(f"{name}: forma {shape} sconosciuta")

    for i, coords in enumerate(hulls):
        part = f"UCX_{name}_{i:02}"
        bm = bmesh.new()
        try:
            for v in coords:
                bm.verts.new((v-pivot)/100)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000001)
            bmesh.ops.convex_hull(bm, input=list(bm.verts), use_existing_faces=False)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            if len(bm.faces)<4 or abs(bm.calc_volume()) < 1e-10:
                raise ValueError(f"{part}: volume di collisione nullo")
            data = bpy.data.meshes.new(part)
            bm.to_mesh(data)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(part, data))
        finally:
            bm.free()
    return len(hulls)


def export_piece(data, name, faces, folder, item=None):
    import bpy
    from mathutils import Vector
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    index = {}
    polygons = []
    slots = {}
    for p in faces:
        polygons.append(tuple(index.setdefault(v, len(index)) for v in p.vertices))
        slots.setdefault(p.material_index, len(slots))
    points = [data.vertices[i].co*100 for i in index]
    pivot = Vector((0,0,0))
    if item:
        pivot = Vector((min(v[i] for v in points)+max(v[i] for v in points))*.5 for i in range(3))
        pivot.z = min(v.z for v in points)
    model = bpy.data.meshes.new(name)
    model.from_pydata([(v-pivot)/100 for v in points], [], polygons)
    for slot in slots:
        model.materials.append(data.materials[slot])
    for dest, src in zip(model.polygons, faces):
        dest.material_index = slots[src.material_index]
        dest.use_smooth = src.use_smooth
    for layer in data.uv_layers:
        uv = model.uv_layers.new(name=layer.name).data
        for dest, src in zip(model.polygons, faces):
            for i,j in zip(dest.loop_indices,src.loop_indices):
                uv[i].uv = layer.data[j].uv
    model.update()
    model.calc_loop_triangles()
    count = len(model.loop_triangles)
    if not count or model.validate():
        raise ValueError(f"{name}: geometria non valida")
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, model))
    volumes = collision(name, points, item, pivot) if item else 0
    bpy.context.view_layer.update()
    result = bpy.ops.export_scene.fbx(filepath=str(folder / (name+".fbx")), object_types={"MESH"},
        bake_anim=False, axis_forward="Y", axis_up="Z", apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", use_triangles=True, mesh_smooth_type="FACE")
    if "FINISHED" not in result:
        raise RuntimeError(f"Esportazione fallita per {name}")
    return dict(nome=name, triangoli_fonte=count, collisioni=volumes,
                base=[round(c,4) for c in (pivot.x,-pivot.y,pivot.z)])


def split(source, folder):
    import bpy
    import importlib
    global _capture
    _capture = []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.
    name = source.stem
    obj = importlib.import_module(name).build(name)
    data = obj.data
    if len(_capture) != 1 or len(data.vertices) != len(_capture[0].vertices):
        raise ValueError(f"{name}: verificare indici e modello")
    items = list(_capture[0].loose_parts.values())
    owners = [0]*len(data.vertices)
    for n,item in enumerate(items,1):
        for start,end in item["ranges"]:
            if any(owners[start:end]):
                raise ValueError(f"{name}: pezzo sovrapposto {n} {item['label']}")
            owners[start:end] = [n]*(end-start)
    groups = [[] for _ in range(len(items)+1)]
    for p in data.polygons:
        key = owners[p.vertices[0]]
        if any(owners[i] != key for i in p.vertices):
            raise ValueError(f"{name}: faccia {p.index} su due oggetti")
        groups[key].append(p)
    folder.mkdir(parents=True, exist_ok=True)
    records = []
    data.calc_loop_triangles()
    total = len(data.loop_triangles)
    # Il mobile vuoto resta l'ultimo nella scena per il controllo in Tools/modelli.py.
    for i,item in enumerate(items,1):
        part = f"{name}_P{i:03}"
        rec = export_piece(data, part, groups[i], folder, item)
        for k in ("label","matter","kg","pull","shape"):
            rec[k] = item[k]
        records.append(rec)
    fixed = export_piece(data, name, groups[0], folder)
    if sum(r["triangoli_fonte"] for r in records)+fixed["triangoli_fonte"] != total:
        raise ValueError(f"{name}: controllo triangoli non superato")
    (folder / (name+".pieces.json")).write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name}: {len(records)} pezzi, {total} triangoli conservati", flush=True)


if __name__ == "__main__":
    import argparse
    sys.modules["loose"] = sys.modules[__name__]
    here = Path(__file__).resolve().parent
    sys.path.insert(0,str(here))
    sys.path.insert(0,str(here.parent))
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--esporta", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    split(args.source.resolve(), args.esporta.resolve())
