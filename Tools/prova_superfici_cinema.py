"""Controllo in sola lettura di materiali, texture e basi tangenti del cinema in Unreal."""
import json
import sys
from pathlib import Path
from math import isfinite

import unreal as ue


sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelli import CINEMA_MODELS
from materiali import BOOTH_FINISHES


def inspect_vectors(values):
    vectors = ue.GeometryScript_List.convert_vector_list_to_array(values)
    invalid = 0
    for v in vectors:
        x, y, z = v.x, v.y, v.z
        if not isfinite(x + y + z) or max(abs(x), abs(y), abs(z)) <= .0001:
            invalid += 1
    return {"elementi": len(vectors), "non_validi": invalid}


def inspect_mesh(asset, rendered, *, source_tangents=False):
    level = ue.GeometryScriptMeshReadLOD()
    level.set_editor_property("lod_type", ue.GeometryScriptLODType.RENDER_DATA if rendered
                              else ue.GeometryScriptLODType.SOURCE_MODEL)
    options = ue.GeometryScriptCopyMeshFromAssetOptions()
    options.set_editor_property("request_tangents", True)
    mesh, outcome = ue.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(
        asset, ue.DynamicMesh(), options, level)
    if outcome != ue.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError(f"Lettura impossibile per {asset.get_name()}")
    box = ue.GeometryScript_MeshQueries.get_mesh_bounding_box(mesh)
    ue.log(f"Ingombro {asset.get_name()} {'riserva' if rendered else 'fonte'} {box.min} {box.max}")
    # I valori sono per angolo e non mediati ai vertici. Una discontinuità
    # degli indici introdurrebbe zeri estranei alla geometria nel vettore.
    if hasattr(mesh, "get_mesh_normal_element_values"):
        normals, valid, gaps = mesh.get_mesh_normal_element_values()[-3:]
    else:
        normals, valid, gaps = ue.GeometryScript_Normals.get_mesh_normal_element_values(mesh)[-3:]
    if not valid or gaps:
        raise RuntimeError(f"Indici delle normali non continui per {asset.get_name()}")
    row = {"normali": inspect_vectors(normals)}
    if rendered or source_tangents:
        if hasattr(mesh, "get_mesh_tangent_element_values"):
            tangent, bitangent, valid, gaps = mesh.get_mesh_tangent_element_values()[-4:]
        else:
            tangent, bitangent, valid, gaps = ue.GeometryScript_Normals.get_mesh_tangent_element_values(mesh)[-4:]
        if not valid or gaps:
            raise RuntimeError(f"Indici delle tangenti non continui per {asset.get_name()}")
        row["tangenti"] = inspect_vectors(tangent)
        row["binormali"] = inspect_vectors(bitangent)
    return row


def verify_finishes():
    root = "/Game/VoxShow/Materiali/"
    compression = ue.TextureCompressionSettings
    settings = (("Tinta", compression.TC_DEFAULT, True),
                ("Rilievo", compression.TC_NORMALMAP, False),
                ("Ruvido", compression.TC_MASKS, False))
    finishes = ("Velluto", "Damasco", "MoquetteCinema", "FonoCinema", "NoceCinema", "SmaltoCinema") + BOOTH_FINISHES
    for finish in finishes:
        material = ue.load_asset(root + "M_Vox" + finish)
        if not isinstance(material, ue.Material):
            raise RuntimeError(f"Manca il materiale M_Vox{finish}")
        for flag in ("used_with_nanite", "used_with_instanced_static_meshes"):
            if not material.get_editor_property(flag):
                raise RuntimeError(f"Manca {flag} per {material.get_name()}")
        for suffix, mode, srgb in settings:
            name = f"T_{finish}_{suffix}"
            texture = ue.load_asset(root + name)
            if not isinstance(texture, ue.Texture2D):
                raise RuntimeError(f"Manca la texture {name}")
            if texture.get_editor_property("compression_settings") != mode or texture.get_editor_property("srgb") != srgb:
                raise RuntimeError(f"Compressione o spazio colore errati per {name}")
            if suffix == "Rilievo" and texture.get_editor_property("flip_green_channel"):
                raise RuntimeError(f"Canale verde invertito per {name}")
    return len(finishes)


def verify():
    report = {}
    for model in CINEMA_MODELS:
        asset = ue.load_asset("/Game/VoxShow/Modelli/Stanze/" + model)
        if not isinstance(asset, ue.StaticMesh):
            raise RuntimeError(f"Manca {model}")
        report[model] = {"sorgente": inspect_mesh(asset, False), "riserva": inspect_mesh(asset, True)}
    path = Path(__file__).resolve().parents[1] / "Saved" / "superfici-cinema.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    failures = [model for model, levels in report.items()
                if any(not entry["elementi"] or entry["non_validi"]
                       for values in levels.values() for entry in values.values())]
    if failures:
        raise RuntimeError("Controllare le basi tangenti in " + ", ".join(failures))
    count = verify_finishes()
    ue.log(f"superfici cinema: OK, {len(report)} modelli, {count} materiali, {count*3} texture")


if __name__ == "__main__":
    try:
        verify()
    finally:
        ue.SystemLibrary.quit_editor()
