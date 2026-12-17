"""Audit grafico in sola lettura dei pacchetti /Game con Unreal 5.9.

Eseguire con UnrealEditor-Cmd VoxShow.uproject -RenderOffscreen
-ExecutePythonScript=Tools/audit_grafica.py -unattended -nop4 -nosound.
L'unica scrittura dello script è Saved/audit_grafica.json.
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys

import unreal as ue


PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "Saved" / "audit_grafica.json"


def memory():
    """Memoria dell'editor durante l'audit, distinta dalle stime per risorsa."""
    if sys.platform != "win32":
        return None
    import ctypes as c

    class Counters(c.Structure):
        _fields_ = [("cb", c.c_uint32), ("faults", c.c_uint32)] + [
            (key, c.c_size_t) for key in ("peak_ws", "ws", "peak_paged", "paged",
                                         "peak_nonpaged", "nonpaged", "pagefile",
                                         "peak_pagefile", "private")]

    current = c.WinDLL("kernel32").GetCurrentProcess
    current.restype = c.c_void_p
    query = c.WinDLL("psapi").GetProcessMemoryInfo
    query.argtypes = [c.c_void_p, c.POINTER(Counters), c.c_uint32]
    values = Counters()
    values.cb = c.sizeof(values)
    if query(current(), c.byref(values), values.cb):
        return {"residenti_byte": values.ws, "picco_residenti_byte": values.peak_ws,
                "privati_impegnati_byte": values.private}
    return None


def prop(obj, key):
    # Le proprietà non riflesse dal modulo Python sollevano anche Exception
    # senza sottotipo. Nel rapporto si distinguono i null dai valori falsi.
    if obj is None:
        return None
    try:
        return obj.get_editor_property(key)
    except Exception:
        return None


def tag(data, key):
    value = data.get_tag_value(key)
    return str(value) if value is not None else None


def number(data, key):
    value = tag(data, key)
    return int(value) if value and value.isdigit() else None


def asset_path(obj):
    return obj.get_path_name() if obj else None


def mesh_info(asset, data, subsystem):
    nanite = prop(asset, "nanite_settings")
    body = prop(asset, "body_setup")
    agg = prop(body, "agg_geom")
    shapes = {}
    for key in ("box", "sphere", "convex", "sphyl", "tapered_capsule"):
        elements = prop(agg, key + "_elems")
        if elements is not None:
            shapes[key] = len(elements)
    build = subsystem.get_lod_build_settings(asset, 0)
    lightmap = prop(build, "generate_lightmap_u_vs")
    if lightmap is None:
        lightmap = prop(build, "generate_lightmap_uvs")
    row = {
        "nanite": prop(nanite, "enabled"),
        "triangoli_nanite": number(data, "NaniteTriangles"),
        "triangoli_lod0": asset.get_num_triangles(0),
        "vertici_lod0": number(data, "Vertices"),
        "lod": number(data, "LODs"),
        "canali_uv": number(data, "UVChannels"),
        "genera_uv_lightmap_lod0": lightmap,
        "indice_lightmap": prop(asset, "light_map_coordinate_index"),
        "risoluzione_lightmap": prop(asset, "light_map_resolution"),
        "accesso_cpu": prop(asset, "allow_cpu_access"),
        "collisioni_per_tipo": shapes,
        "primitive_collisione": number(data, "CollisionPrims"),
        "collisione": tag(data, "CollisionComplexity"),
        "sezioni_collisione": number(data, "SectionsWithCollision"),
        "fisica_stima_ue_byte": number(data, "PhysicsSize"),
        "campo_distanza_byte": number(data, "DistanceFieldSize"),
        "compresso_stima_ue_byte": number(data, "EstTotalCompressedSize"),
        "nanite_compresso_stima_ue_byte": number(data, "EstNaniteCompressedSize"),
        "slot": [asset_path(prop(slot, "material_interface"))
                 for slot in asset.get_editor_property("static_materials")],
    }
    # Posizioni, tangenti, UV e indici del solo primo LOD. Non include
    # colori, buffer aggiuntivi, collisioni, copie CPU o pagine Nanite.
    verts, uv = row["vertici_lod0"], row["canali_uv"]
    wide_uv = prop(build, "use_full_precision_u_vs")
    if wide_uv is None:
        wide_uv = prop(build, "use_full_precision_uvs")
    wide_tangent = prop(build, "use_high_precision_tangent_basis")
    if verts and uv is not None and wide_uv is not None and wide_tangent is not None:
        stride = 12 + (16 if wide_tangent else 8) + uv*(8 if wide_uv else 4)
        row["buffer_lod0_stima_byte"] = verts*stride + row["triangoli_lod0"]*3*(4 if verts>65535 else 2)
    return row


def material_info(asset):
    base = asset if isinstance(asset, ue.Material) else asset.get_base_material()
    if not base:
        raise ValueError("Materiale di base assente")
    lib = ue.MaterialEditingLibrary
    blend = prop(base, "blend_mode")
    overrides = prop(asset, "base_property_overrides") if asset != base else None
    if prop(overrides, "override_blend_mode"):
        blend = prop(overrides, "blend_mode")
    attributes = prop(base, "use_material_attributes")
    wpo = lib.get_material_property_input_node(base, ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    limit = prop(base, "max_world_position_offset_displacement")
    if prop(overrides, "override_max_world_position_offset_displacement"):
        limit = prop(overrides, "max_world_position_offset_displacement")
    return {"base": asset_path(base), "blend": str(blend) if blend is not None else None,
            "masked": blend == ue.BlendMode.BLEND_MASKED if blend is not None else None,
            "due_lati_base": prop(base, "two_sided"),
            "attributi_materiale_base": attributes,
            "espressioni_base": lib.get_num_material_expressions(base),
            "wpo_diretto_base": bool(wpo), "nodo_wpo": asset_path(wpo),
            "limite_wpo_cm": limit, "nanite_base": prop(base, "used_with_nanite"),
            "istanze_base": prop(base, "used_with_instanced_static_meshes")}


def texture_bytes(width, height, fmt, mipmaps):
    """Stima per una singola superficie 2D al formato dichiarato nel registro."""
    block_bytes = {"DXT1": 8, "BC4": 8, "DXT3": 16, "DXT5": 16,
                   "BC5": 16, "BC6H": 16, "BC7": 16}
    pixel_bytes = {"G8": 1, "G16": 2, "B8G8R8A8": 4, "R8G8B8A8": 4, "FLOATRGBA": 8}
    fmt = (fmt or "").upper().removeprefix("PF_")
    total = 0
    while width and height:
        if fmt in block_bytes:
            total += ((width+3)//4)*((height+3)//4)*block_bytes[fmt]
        elif fmt in pixel_bytes:
            total += width*height*pixel_bytes[fmt]
        else:
            return None
        if not mipmaps or (width==1 and height==1):
            return total
        width, height = max(1, width//2), max(1, height//2)
    return None


def texture_info(asset, data):
    size = tag(data, "Dimensions")
    fmt = tag(data, "Format")
    vt = prop(asset, "virtual_texture_streaming")
    mip = str(asset.get_editor_property("mip_gen_settings"))
    estimate = None
    match = re.fullmatch(r"(\d+)\s*x\s*(\d+)", size or "", re.I)
    if match and vt is False:
        estimate = texture_bytes(*map(int, match.groups()), fmt, "NOMIPMAPS" not in mip.upper().replace("_", ""))
    return {"dimensioni_fonte": size, "formato": fmt, "vt_richiesto": vt,
            "senza_streaming": prop(asset, "never_stream"), "mip": mip,
            "compressione": str(asset.get_editor_property("compression_settings")),
            "srgb": prop(asset, "srgb"), "mip_completi_stima_byte": estimate}


def disk_size(package):
    # Dimensione dei file effettivamente presenti nella copia di lavoro,
    # non la dimensione dopo la cottura.
    base = PROJECT / "Content" / package.removeprefix("/Game/")
    paths = [base.with_suffix(ext) for ext in (".uasset", ".umap", ".uexp", ".ubulk", ".uptnl")]
    sizes = [p.stat().st_size for p in paths if p.is_file()]
    return sum(sizes) if sizes else None


def dependencies(registry, packages):
    options = ue.AssetRegistryDependencyOptions()
    for key, enabled in (("soft_package", False), ("hard_package", True),
                         ("game_package", True), ("editor_only_package", False),
                         ("soft_management", False), ("hard_management", False)):
        options.set_editor_property("include_" + key + "_references", enabled)
    options.set_editor_property("include_searchable_names", False)
    for path, row in packages.items():
        targets = {str(item) for item in registry.get_dependencies(path, options) or []}
        row["hard"] = sorted(targets - {path})
        for item in targets & packages.keys():
            if item != path:
                packages[item]["richiesto_da"].append(path)
    for path, row in packages.items():
        seen = set()
        queue = [path]
        while queue:
            current = queue.pop()
            if current in packages and current not in seen:
                seen.add(current)
                queue.extend(packages[current]["hard"])
        row["pacchetti_raggiunti"] = len(seen)-1
        row["disco_con_dipendenze_byte"] = sum(packages[p]["disco_byte"] or 0 for p in seen)


def ranking(rows, key):
    items = sorted(((row[key], path) for path, row in rows.items() if row.get(key)), reverse=True)
    return [{"percorso": path, key: value} for value, path in items[:12]]


def run():
    report = {
        "unreal": ue.SystemLibrary.get_engine_version(),
        "python": sys.version,
        "supporto_svt": {
            "dimensioni": all(hasattr(ue.Texture2D, "blueprint_get_size_" + axis) for axis in ("x", "y")),
            "sampler": all(hasattr(ue.MaterialSamplerType, "SAMPLERTYPE_VIRTUAL_" + kind)
                           for kind in ("COLOR", "NORMAL", "MASKS")),
        },
        "limiti": [
            "I riferimenti hard sono quelli dei pacchetti di gioco nel registro. La chiusura include la radice una volta e si ferma fuori da /Game.",
            "I caricamenti dinamici in C++ e le istanze create in partita restano fuori. Le classifiche non sono sommabili.",
            "Le misure Windows includono editor e cache. Per la partita e la VRAM residente servono misure a parte.",
            "I byte dei buffer LOD0 sono stimati per singola mesh. Le texture usano dimensioni importate e catena completa senza bias o streaming. VT escluso.",
            "I tag di dimensione UE sono quelli salvati nel registro. Un valore nullo indica dati non disponibili.",
            "WPO indica il collegamento diretto sulla base, non il codice compilato. Con attributi o interruttori statici verificare il grafo."
        ],
        "processo": {"inizio": memory()}, "pacchetti": {}, "asset": {}, "errori": {},
    }
    registry = ue.AssetRegistryHelpers.get_asset_registry()
    registry.scan_paths_synchronous(["/Game"])
    registry.wait_for_completion()
    records = sorted(registry.get_assets_by_path("/Game", True, True) or [],
                     key=lambda a: (str(a.package_name), str(a.asset_name)))
    if not records:
        raise RuntimeError("Il registro non ha trovato asset salvati in /Game")
    packages = report["pacchetti"]
    assets = report["asset"]
    for data in records:
        package = str(data.package_name)
        kind = str(data.asset_class_path.asset_name)
        if package not in packages:
            packages[package] = {"disco_byte": disk_size(package), "richiesto_da": [], "classi": []}
        packages[package]["classi"].append(kind)
    dependencies(registry, packages)
    report["processo"]["dopo_registro"] = memory()
    subsystem = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    if not subsystem:
        raise RuntimeError("Avviare l'editor completo con -ExecutePythonScript per i dati LOD")
    for data in records:
        package = str(data.package_name)
        path = package + "." + str(data.asset_name)
        kind = str(data.asset_class_path.asset_name)
        row = assets[path] = {"classe": kind}
        try:
            if kind == "StaticMesh":
                row.update(mesh_info(data.get_asset(), data, subsystem))
            elif kind in ("Material", "MaterialInstanceConstant"):
                row.update(material_info(data.get_asset()))
            elif kind == "Texture2D":
                row.update(texture_info(data.get_asset(), data))
        except Exception as exc:
            report["errori"][path] = str(exc)
    report["processo"]["fine"] = memory()
    blueprints = {key: row for key, row in packages.items()
                  if any("Blueprint" in kind for kind in row["classi"])}
    report["blueprint"] = sorted(blueprints)
    report["classi"] = dict(Counter(row["classe"] for row in assets.values()))
    report["riepilogo"] = {
        "pacchetti": len(packages),
        "riferimenti_hard": sum(len(row["hard"]) for row in packages.values()),
        "disco_byte": sum(row["disco_byte"] or 0 for row in packages.values()),
        "pacchetti_senza_dimensione": [p for p, row in packages.items() if row["disco_byte"] is None],
        "campi_assenti": {
            key: sum(row.get(key) is None for row in assets.values() if row["classe"] in kinds)
            for kinds, keys in [
                (("StaticMesh",), ("nanite", "primitive_collisione", "genera_uv_lightmap_lod0",
                                   "buffer_lod0_stima_byte", "fisica_stima_ue_byte")),
                (("Texture2D",), ("vt_richiesto", "mip_completi_stima_byte")),
                (("Material", "MaterialInstanceConstant"), ("masked", "wpo_diretto_base", "limite_wpo_cm")),
            ] for key in keys
        },
    }
    report["classifiche"] = {
        key: ranking(assets, key) for key in ("triangoli_lod0", "triangoli_nanite",
            "buffer_lod0_stima_byte", "fisica_stima_ue_byte", "campo_distanza_byte",
            "primitive_collisione", "mip_completi_stima_byte", "espressioni_base")}
    report["classifiche"]["pacchetti"] = ranking(packages, "disco_byte")
    report["classifiche"]["dipendenze"] = ranking(packages, "disco_con_dipendenze_byte")
    report["classifiche"]["blueprint"] = ranking(blueprints, "disco_con_dipendenze_byte")
    rules = {
        "senza_nanite": lambda r: r.get("nanite") is False,
        "uv_lightmap": lambda r: r.get("genera_uv_lightmap_lod0") is True,
        "senza_collisioni_semplici": lambda r: r.get("primitive_collisione")==0,
        "masked": lambda r: r.get("masked"),
        "wpo_senza_limite": lambda r: r.get("wpo_diretto_base") and r.get("limite_wpo_cm")==0,
        "vt": lambda r: r.get("vt_richiesto"),
        "texture_senza_streaming": lambda r: r.get("senza_streaming"),
    }
    report["da_esaminare"] = {name: [path for path, row in assets.items() if check(row)]
                              for name, check in rules.items()}
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    ue.log(f"Audit grafica | {len(assets)} asset, {len(packages)} pacchetti, {len(blueprints)} Blueprint")
    ue.log(f"Audit grafica | {report['riepilogo']}")
    ue.log("Audit grafica | " + ", ".join(f"{key}={len(items)}" for key, items in report["da_esaminare"].items()))
    for name, rows in report["classifiche"].items():
        if rows:
            ue.log(f"Audit grafica | {name} | {rows[0]}")
    ue.log(f"Audit grafica | {OUTPUT} | memoria processo {report['processo']['fine']}")
    if report["errori"]:
        raise RuntimeError(f"Audit parziale, {len(report['errori'])} errori nel rapporto")


if __name__ == "__main__":
    run()
