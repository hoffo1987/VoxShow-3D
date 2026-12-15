"""Misure della casa e costruzione dei modelli statici in metri."""

import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix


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
    color, metallic = {
        "MI_Legno": ((0.50, 0.225, 0.076), 0.0),
        "MI_Metallo": ((0.052, 0.065, 0.075), 0.6),
    }[name]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.metallic = metallic
    mat.roughness = 0.48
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
    """Da riga di comando, con un processo di Blender dedicato al singolo modello."""
    if not bpy.app.background:
        raise RuntimeError("Per esportare il modello avvia Blender con -b")
    parser = argparse.ArgumentParser()
    parser.add_argument("--esporta", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    name = Path(script).stem
    path = args.esporta.resolve() / f"{name}.fbx"
    path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    units = bpy.context.scene.unit_settings
    units.system = "METRIC"
    units.scale_length = 1.0
    build(name)
    bpy.context.view_layer.update()
    result = bpy.ops.export_scene.fbx(
        filepath=str(path), object_types={"MESH"}, bake_anim=False,
        # Assi nativi di Blender. L'FBX dichiara fronte −Y, Z in alto e 100 cm per unità.
        axis_forward="Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        use_mesh_modifiers=True, use_triangles=True, mesh_smooth_type="FACE",
    )
    if "FINISHED" not in result:
        raise RuntimeError(f"Esportazione fallita per {name}")
    print(f"{name} esportato in {path}")
