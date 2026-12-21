"""Collaudo del foyer in sola lettura. Eseguire con -ExecutePythonScript in UE."""
import gc
import json
from pathlib import Path
import re
import sys

import unreal as ue

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
from prova_superfici_cinema import inspect_mesh
from modelli import ENTRANCE_BASES, STUDIO_UCX, _measure
from materiali import instance_name


def inspect_saved(name, original):
    path = "/Game/VoxShow/Modelli/Ingresso/" + name
    asset = ue.load_asset(path)
    if not isinstance(asset, ue.StaticMesh):
        raise RuntimeError(f"Manca {path}")
    errors = []
    actual = _measure(asset, False)
    if name in STUDIO_UCX and actual["collisioni"] != STUDIO_UCX[name]:
        errors.append("collisioni UCX")
    settings = asset.get_editor_property("nanite_settings")
    if not all(settings.get_editor_property(flag) for flag in ("enabled", "explicit_tangents")):
        errors.append("Nanite o tangenti esplicite")
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    build = editor.get_lod_build_settings(asset, 0)
    if build.get_editor_property("recompute_normals"):
        errors.append("ricalcolo delle normali attivo")
    if name in ENTRANCE_BASES and build.get_editor_property("recompute_tangents"):
        errors.append("ricalcolo delle tangenti attivo sulle basi già corrette")
    assignments = {}
    for slot in asset.get_editor_property("static_materials"):
        key = str(slot.get_editor_property("material_slot_name"))
        mat = slot.get_editor_property("material_interface")
        assignments[key] = mat.get_name() if mat else None
        if not mat or mat.get_path_name().split(".")[0] != "/Game/VoxShow/Materiali/" + instance_name(key, name):
            errors.append("materiale " + key)
    if original:
        for field in ("min", "max", "collisioni", "triangoli"):
            if actual[field] != original[field]:
                errors.append("divergenza dal riferimento su " + field)
        if assignments != original["istanze_materiali"]:
            errors.append("assegnazioni diverse dal riferimento")
    actual["materiali"] = assignments
    if name == "SM_Ficus":
        base = "/Game/VoxShow/Materiali/"
        parent = ue.load_asset(base + "M_VoxFicusIngresso")
        instance = ue.load_asset(base + "MI_FicusIngresso")
        if (not parent or not parent.get_editor_property("used_with_nanite") or
                not instance or instance.get_editor_property("parent") != parent):
            errors.append("materiale del ficus")
        modes = ue.TextureCompressionSettings
        for kind, mode in (("Tinta", modes.TC_DEFAULT), ("Rilievo", modes.TC_NORMALMAP), ("Ruvido", modes.TC_MASKS)):
            tex = ue.load_asset(base + "T_FicusIngresso_" + kind)
            if (not tex or tex.get_editor_property("compression_settings") != mode or
                    tex.get_editor_property("srgb") != (kind == "Tinta")):
                errors.append("texture " + kind)
    for level, rendered in (("sorgente", False), ("riserva", True)):
        vectors = inspect_mesh(asset, rendered, source_tangents=name in ENTRANCE_BASES)
        actual[level] = vectors
        for axis, counts in vectors.items():
            if not counts["elementi"] or counts["non_validi"]:
                errors.append(f"{level} {axis}, {counts['non_validi']} non validi")
    actual["errori"] = errors
    return actual


def verify():
    inventory = (ROOT / "docs/arte/inventario-ingresso.md").read_text(encoding="utf-8-sig")
    names = re.findall(r"^\| \d\d \| `(SM_\w+)` \|", inventory, re.M)
    if len(names) != 21 or len(set(names)) != 21:
        raise RuntimeError("Inventario del foyer incompleto o duplicato")
    source = ROOT / "Saved/104/riepilogo.json"
    initial = {}
    if source.is_file():
        initial = {r["nome"]: r for r in json.loads(source.read_text(encoding="utf-8"))["modelli"]}
        if set(initial) != set(names):
            raise RuntimeError("Lotto 104 diverso dal foyer")
    # La testata 107 ora è parte dell'imbotte. I limiti e il numero di triangoli
    # vengono dall'FBX rientrato in Blender, indipendente dal pacchetto da testare.
    portal = "SM_Imbotte"
    slots = ["MI_Noce", "MI_Legno", "MI_Ottone", "MI_Metallo", "MI_Opale", "MI_Petrolio"]
    initial[portal] = {
        "min": [-310., -16., 0.], "max": [310., 16., 320.],
        "triangoli": 218108, "collisioni": 1,
        "istanze_materiali": {s: instance_name(s, portal) for s in slots},
    }
    # La trave frontale e il rivestimento interno del 108 fanno parte del portone.
    door = "SM_Portone"
    door_slots = ["MI_Noce", "MI_Ottone", "MI_Metallo", "MI_Schermo", "MI_Opale", "MI_Ocra",
                  "MI_Smalto", "MI_Avorio", "MI_InOnda", "MI_Miele", "MI_Petrolio"]
    initial[door] = {
        "min": [-310., -29.18, 0.], "max": [310., 12.97, 316.1],
        "triangoli": 173150, "collisioni": 1,
        "istanze_materiali": {s: instance_name(s, door) for s in door_slots},
    }
    out = ROOT / "Saved/108/superfici.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    results = {}
    for name in names:
        try:
            row = inspect_saved(name, initial.get(name))
        except Exception as exc:
            row = {"errori": [str(exc)]}
        results[name] = row
        ue.log(f"foyer: {name} {row['errori'] or 'OK'}")
        out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        gc.collect()
        ue.SystemLibrary.collect_garbage()
    failures = [model for model, row in results.items() if row["errori"]]
    if failures:
        raise RuntimeError("Controllare " + ", ".join(failures))
    ue.log(f"foyer: OK, {len(results)} modelli")


if __name__ == "__main__":
    try:
        verify()
    finally:
        ue.SystemLibrary.quit_editor()
