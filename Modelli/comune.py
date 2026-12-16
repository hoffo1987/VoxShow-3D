"""Misure della casa e costruzione dei modelli in metri."""

import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


ROOT = Path(__file__).resolve().parents[1]
PANEL_DEPTH = 0.04
BOTTOM_GAP = 0.005


def door_dimensions():
    """Vano, muro e anta. Stessi giochi del modello provvisorio in Tools/genera_mappa.py."""
    plan = json.loads((ROOT / "Data/pianta.json").read_text(encoding="utf-8"))
    if plan["units"] != "cm":
        raise ValueError("La pianta deve essere in centimetri")
    width = plan["door"]["width"] / 100
    height = plan["door"]["height"] / 100
    depth = plan["wall"]["thickness"] / 100
    if not all(math.isfinite(v) for v in (width, height, depth)) or min(width, height, depth) <= 0:
        raise ValueError("Misure della porta o del muro non valide")
    return width, height, depth, width - 0.04, height - 2 * BOTTOM_GAP


def material(name):
    """Colori lineari per l'anteprima. In Unreal conta il nome dello slot."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    color, metallic = {
        "MI_Legno": ((0.50, 0.225, 0.076), 0.0),
        "MI_Foglia": ((0.082, 0.37, 0.147), 0.0),
        "MI_Lamina": ((0.035, 0.199, 0.092), 0.0),
        "MI_Germoglio": ((0.236, 0.476, 0.084), 0.0),
        "MI_Stelo": ((0.099, 0.28, 0.058), 0.0),
        "MI_Costa": ((0.283, 0.48, 0.104), 0.0),
        "MI_Sepalo": ((0.96, 0.233, 0.02), 0.0),
        "MI_Indaco": ((0.115, 0.049, 0.46), 0.0),
        "MI_Ceramica": ((0.853, 0.704, 0.492), 0.0),
        "MI_Smalto": ((0.02, 0.178, 0.188), 0.0),
        "MI_Miele": ((0.87, 0.337, 0.044), 0.0),
        "MI_Argilla": ((0.411, 0.118, 0.043), 0.0),
        "MI_Terra": ((0.106, 0.037, 0.012), 0.0),
        "MI_Torba": ((.041, .018, .009), 0.0),
        "MI_FibraSecca": ((.405, .199, .078), 0.0),
        "MI_Corteccia": ((0.301, 0.116, 0.032), 0.0),
        "MI_Metallo": ((0.052, 0.065, 0.075), 0.6),
        "MI_Ottone": ((0.75, 0.39, 0.10), 0.68),
        "MI_Alluminio": ((0.49, 0.52, 0.53), 0.75),
        "MI_Avorio": ((0.89, 0.79, 0.60), 0.0),
        "MI_Petrolio": ((0.036, 0.17, 0.185), 0.0),
        "MI_Ocra": ((0.89, 0.43, 0.058), 0.0),
        "MI_LED": ((0.48, 0.29, 1.0), 0.0),
        "MI_Opale": ((1.0, 0.68, 0.36), 0.0),
        "MI_InOnda": ((0.74, 0.026, 0.013), 0.0),
        "MI_Schermo": ((0.009, 0.023, 0.035), 0.0),
        "MI_Parete": ((0.061, 0.091, 0.184), 0.0),
        "MI_Pelle": ((0.60, 0.27, 0.15), 0.0),
        "MI_Labbra": ((0.44, 0.145, 0.082), 0.0),
        "MI_Bocca": ((0.052, 0.009, 0.012), 0.0),
        "MI_Capelli": ((0.048, 0.027, 0.022), 0.0),
        "MI_Tela": ((0.047, 0.046, 0.053), 0.0),
        "MI_Risvolto": ((.094, .09, .101), 0.0),
        "MI_Toppa": ((.088, .078, .067), 0.0),
        "MI_Noce": ((.132, .058, .026), 0.0),
        "MI_Camoscio": ((.419, .272, .151), 0.0),
        "MI_Suola": ((0.19, 0.108, 0.068), 0.0),
    }[name]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.metallic = metallic
    mat.roughness = 0.48 if metallic else 0.72
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = mat.metallic
    shader.inputs["Roughness"].default_value = mat.roughness
    return mat


def mesh(name, parts, materials=(), bevel=0):
    """Un solo oggetto con origine in (0, 0, 0). Ogni parte ha centro, dimensioni e indice dello slot."""
    data = bpy.data.meshes.new(name)
    for mat in materials:
        data.materials.append(mat)
    bm = bmesh.new()
    for center, size, slot in parts:
        if min(size) <= 0:
            raise ValueError(f"{name} ha una dimensione non positiva")
        transform = Matrix.Translation(center) @ Matrix.Diagonal((*size, 1.0))
        vertices = bmesh.ops.create_cube(bm, size=1, matrix=transform)["verts"]
        for face in {face for vertex in vertices for face in vertex.link_faces}:
            face.material_index = slot
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    if bevel:
        modifier = obj.modifiers.new("Bevel", "BEVEL")
        modifier.width = bevel
        modifier.segments = 1
    return obj


def export_static(script, build):
    export_model(script, build)


def _bones_in_centimetres():
    """Per Unreal lo scheletro va in centimetri e senza scala (compito 007). In metri, l'FBX porta la scala 100
    sull'armatura, Unreal la mette sull'osso root e le animazioni riportate dal manichino spostano il corpo 100
    volte tanto. Qui la scena passa in centimetri e la scala 100 si applica a ossa e maglie: misure uguali."""
    scene = bpy.context.scene
    scene.unit_settings.scale_length = 0.01
    roots = [obj for obj in scene.objects if obj.parent is None]
    for obj in roots:
        obj.location *= 100
        obj.scale *= 100
    bpy.context.view_layer.update()
    objects = [obj for obj in scene.objects if obj.type in {"MESH", "ARMATURE"}]
    with bpy.context.temp_override(selected_editable_objects=objects, selected_objects=objects,
                                   active_object=objects[0] if objects else None):
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.context.view_layer.update()


def export_model(script, build, *, character=False, with_textures=False):
    """Da riga di comando, con un processo di Blender dedicato al singolo modello."""
    if not bpy.app.background:
        raise RuntimeError("Per esportare il modello avvia Blender con -b")
    parser = argparse.ArgumentParser()
    parser.add_argument("--esporta", required=True, type=Path)
    parser.add_argument("--finiture", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    name = Path(script).stem
    path = args.esporta.resolve() / f"{name}.fbx"
    path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    units = bpy.context.scene.unit_settings
    units.system = "METRIC"
    units.scale_length = 1.0
    if args.finiture:
        from finiture import generate
        generate(path.parent)
    if with_textures:
        build(name, fabric_folder=path.parent)
    else:
        build(name)
    bpy.context.view_layer.update()
    if character:
        _bones_in_centimetres()
    result = bpy.ops.export_scene.fbx(
        filepath=str(path), object_types={"MESH", "ARMATURE"} if character else {"MESH"}, bake_anim=False,
        # Assi nativi di Blender. L'FBX dichiara fronte −Y, Z in alto e 100 cm per unità.
        axis_forward="Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        use_mesh_modifiers=not character, use_triangles=not character, mesh_smooth_type="FACE",
        add_leaf_bones=False,
    )
    if "FINISHED" not in result:
        raise RuntimeError(f"Esportazione fallita per {name}")
    print(f"{name} esportato in {path}")


class Model:
    """Profili quotati in cm come la pianta. Una sola conversione in metri, in finish."""

    def __init__(self):
        self.vertices = []
        self.faces = []
        self.surface = []
        self.boxes = []

    def face(self, indices, slot, smooth=False):
        self.faces.append(tuple(indices))
        self.surface.append((slot, smooth))

    def loft(self, slot, rings, smooth=True, *, closed=False):
        """Unisci sezioni antiorarie. Se chiuso, congiungi il profilo su se stesso (foro passante)."""
        start = len(self.vertices)
        n = len(rings[0])
        for ring in rings:
            if len(ring) != n:
                raise ValueError("Sezioni con numeri diversi di vertici")
            self.vertices.extend(Vector(v) for v in ring)
        for k in range(len(rings) if closed else len(rings) - 1):
            a = start + k * n
            b = start + ((k + 1) % len(rings)) * n
            for i in range(n):
                j = (i + 1) % n
                self.face((a+i, a+j, b+j, b+i), slot, smooth)
        if not closed:
            self.face(reversed(range(start, start + n)), slot)
            self.face(range(len(self.vertices) - n, len(self.vertices)), slot)

    def box(self, slot, center, size, radius=0, roll=0, steps=2, rotation=(0, 0, 0)):
        """Rettangolo raccordato nel piano XY. Roll arrotonda anche i bordi in altezza."""
        x, y, z = (s / 2 for s in size)
        rot = Euler(tuple(math.radians(a) for a in rotation)).to_matrix()
        if min(x, y, z) <= 0 or radius >= min(x, y) or roll >= z or (roll and roll >= radius):
            raise ValueError(f"Raccordo troppo grande su {size}")
        levels = [(-z, 0), (z, 0)]
        if roll:
            levels = [(-z, roll), (-z+.3*roll, .29*roll), (-z+roll, 0),
                      (z-roll, 0), (z-.3*roll, .29*roll), (z, roll)]
        rings = []
        for h, inset in levels:
            ring = []
            for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for j in range(steps + 1 if radius else 1):
                    a = (i + j / steps) * math.pi / 2
                    p = (sx*(x-radius) + (radius-inset)*math.cos(a),
                         sy*(y-radius) + (radius-inset)*math.sin(a), h)
                    ring.append(Vector(center) + rot @ Vector(p))
            rings.append(ring)
        self.loft(slot, rings, bool(radius))

    def tube(self, slot, path, sides=10, *, smooth=True):
        """Sezioni ortogonali alla traiettoria, con raggio diverso a ogni punto."""
        points = [Vector(p[:3]) for p in path]
        rings = []
        u = None
        for i, p in enumerate(points):
            direction = points[min(i+1, len(points)-1)] - points[max(i-1, 0)]
            # Due cerchi concentrici sullo stesso piano chiudono un risvolto.
            if direction.length_squared > 1e-10:
                tangent = direction.normalized()
            elif u is None or i != len(points)-1:
                raise ValueError("Direzione del tubo indeterminata")
            if u is None:
                # Per le ruote, uno dei vertici deve toccare il pavimento.
                u = Vector((0, 0, 1)) if abs(tangent.z) < 1e-6 else tangent.orthogonal().normalized()
            v = tangent.cross(u).normalized()
            u = v.cross(tangent)
            rings.append([p + path[i][3]*(u*math.cos(j*math.tau/sides) + v*math.sin(j*math.tau/sides))
                          for j in range(sides)])
        self.loft(slot, rings, smooth)

    def rod(self, slot, a, b, radius, sides=12):
        self.tube(slot, [(*a, radius), (*b, radius)], sides)

    def collar(self, slot, center, axis, outer, inner, length, sides=24):
        """Anello con foro assiale, adatto anche a un rullo che si deve infilare sul perno."""
        w = Vector(axis).normalized()
        u = w.orthogonal().normalized()
        v = w.cross(u)
        profiles = [(outer, -1), (outer, 1), (inner, 1), (inner, -1)]
        rings = [[Vector(center) + w*(sign*length/2) +
                  r*(u*math.cos(i*math.tau/sides) + v*math.sin(i*math.tau/sides))
                  for i in range(sides)] for r, sign in profiles]
        start = len(self.faces)
        self.loft(slot, rings, closed=True)
        for offset in (sides, 3*sides):
            for i in range(sides):
                self.surface[start+offset+i] = (slot, False)

    def collision(self, center, size):
        self.boxes.append((tuple(v/100 for v in center), tuple(v/100 for v in size), 0))

    def finish(self, name, limit):
        data = bpy.data.meshes.new(name)
        data.from_pydata([v/100 for v in self.vertices], [], self.faces)
        slots = list(dict.fromkeys(slot for slot, _ in self.surface))
        for slot in slots:
            data.materials.append(material(slot))
        for polygon, (slot, smooth) in zip(data.polygons, self.surface):
            polygon.material_index = slots.index(slot)
            polygon.use_smooth = smooth
        data.update()
        if name.startswith("SM_"):
            # Proiezione in metri sulle facce dominanti. Il fronte degli schermi mantiene le UV video.
            uv = data.uv_layers.new(name="Superficie")
            for face in data.polygons:
                slot = slots[face.material_index]
                axis = max(range(3), key=lambda k: abs(face.normal[k]))
                u, v = ((1, 2), (0, 2), (0, 1))[axis]
                if slot == "MI_Legno" and axis != 2:
                    u, v = v, u
                size = .24 if slot in {"MI_Ocra", "MI_Petrolio", "MI_Parete"} else 1.
                for i in face.loop_indices:
                    co = data.vertices[data.loops[i].vertex_index].co
                    uv.data[i].uv = (co[u]/size, co[v]/size)
        if name in {"SM_TV", "SM_Schermo", "SM_Computer"}:
            # La superficie video copre 0..1, con l'angolo inferiore sinistro in (0,0).
            video = slots.index("MI_Schermo")
            # Sui bordi dello schermo la proiezione XZ schiaccerebbe le UV in una linea.
            corners = [i for p in data.polygons if p.material_index == video and abs(p.normal.y) > .99
                       for i in p.loop_indices]
            coords = {i: data.vertices[data.loops[i].vertex_index].co for i in corners}
            x = min(v.x for v in coords.values())
            z = min(v.z for v in coords.values())
            width = max(v.x for v in coords.values()) - x
            height = max(v.z for v in coords.values()) - z
            uv.name = "Video"
            for i, v in coords.items():
                uv.data[i].uv = ((v.x-x)/width, (v.z-z)/height)
        data.calc_loop_triangles()
        count = len(data.loop_triangles)
        if (limit is not None and count > limit) or any(t.area < 1e-12 for t in data.loop_triangles) or data.validate():
            raise ValueError(f"{name} da controllare, {count} triangoli su {limit}")
        obj = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(obj)
        for i, part in enumerate(self.boxes):
            mesh(f"UCX_{name}_{i:02}", [part])
        return obj
