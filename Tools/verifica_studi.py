"""Controllo in lettura delle sale. Avviare da UnrealEditor-Cmd con
-ExecutePythonScript="Tools/verifica_studi.py --esci" -unattended -nullrhi.
"""
from collections import Counter
from pathlib import Path
import sys

import unreal as ue

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import genera_bivio
import genera_mappa as house
import materiali
import modelli

PLANTS = {"SM_Pianta": "Strelitzia", **modelli.STUDIO_PLANTS}


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def check_plant_maps(material, slot):
    # Il vaso comprende il terriccio. Entrambi gli atlanti devono portare
    # nel gioco tutte e tre le mappe anche quando il livello nasce vuoto.
    surface = slot.removeprefix("MI_")
    base = material.get_base_material()
    package = f"{materiali.ROOT}/M_Vox{surface}"
    check(base and base.get_path_name() == f"{package}.M_Vox{surface}", f"Base inattesa su {slot}")
    options = ue.AssetRegistryDependencyOptions()
    options.set_editor_property("include_hard_package_references", True)
    options.set_editor_property("include_game_package_references", True)
    options.set_editor_property("include_editor_only_package_references", False)
    registry = ue.AssetRegistryHelpers.get_asset_registry()
    used = {str(item) for item in registry.get_dependencies(package, options) or []}
    for channel in ("Tinta", "Rilievo", "Ruvido"):
        texture = f"{materiali.ROOT}/T_{surface}_{channel}"
        check(texture in used and isinstance(ue.load_asset(texture), ue.Texture2D), f"{slot} senza {texture}")


def check_model(name):
    mesh = ue.load_asset(f"/Game/VoxShow/Modelli/Stanze/{name}")
    check(isinstance(mesh, ue.StaticMesh), f"Mesh mancante {name}")
    measured = modelli._measure(mesh, False)
    check(measured["triangoli"] > 0, f"Mesh vuota {name}")
    if name in modelli.STUDIO_UCX:
        check(measured["collisioni"] == modelli.STUDIO_UCX[name], f"UCX errate su {name}")
    glass = name == "SM_LastraRegia"
    nanite = mesh.get_editor_property("nanite_settings").get_editor_property("enabled")
    check(nanite != glass, f"Nanite errato su {name}")
    slots = set()
    for part in mesh.get_editor_property("static_materials"):
        slot = str(part.get_editor_property("material_slot_name"))
        mat = part.get_editor_property("material_interface")
        expected = materiali.instance_name(slot, name)
        check(mat and mat.get_path_name() == f"{materiali.ROOT}/{expected}.{expected}", f"{name}, materiale {slot}")
        if name in PLANTS:
            check_plant_maps(mat, slot)
        if glass:
            base = mat.get_base_material()
            check(base.get_editor_property("blend_mode") == ue.BlendMode.BLEND_TRANSLUCENT, "Lastra opaca")
        slots.add(slot)
    check(slots, f"{name} senza materiali")
    dynamic = {"SM_SoffittoStudio": {"MI_GolaStudio", "MI_LED"}, "SM_ParetiStudio": {"MI_TramaPareti"},
               "SM_PannelloLuce": {"MI_LuceNicchia", "MI_SmaltoPetrolio", "MI_NoceLeggio", "MI_Tornito"},
               "SM_ManopolaLuce": {"MI_LuceNicchia", "MI_Tornito"},
               "SM_NicchiaStudio": {"MI_LuceNicchia"}, "SM_LastraRegia": {"MI_VetroRegia"},
               "SM_Stampe": {"MI_Schermo"}, "SM_Vetrata": {"MI_Opale"}}
    required = {"MI_LuceNicchia"} if name.startswith("SM_NumeroStudio") else dynamic.get(name, set())
    if name in PLANTS:
        required = {"MI_"+modelli.STUDIO_POTS.get(name, "Gres"), "MI_"+PLANTS[name]}
        check(mesh.get_editor_property("allow_cpu_access"), f"{name}, mancano le sonde sulla riserva")
        check(slots == required, f"{name}, materiali inattesi {slots} invece di {required}")
        ue.log(f"verifica_studi: {name}, {sorted(slots)}, {measured['triangoli']} triangoli di riserva")
    check(required <= slots, f"{name}, slot mancanti {required - slots}")
    return len(slots)


def check_level(path, plan):
    check(ue.get_editor_subsystem(ue.LevelEditorSubsystem).load_level(path), f"Apertura fallita {path}")
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
    houses = [a for a in actors if isinstance(a, ue.VoxHouse)]
    check(len(houses) == int(path == house.MAP_PATH), f"Gestore della casa errato in {path}")
    rooms = {f"stanza_{i}" for i in range(1, 9)}
    found = [str(a.get_editor_property("room_id")) for a in actors if isinstance(a, ue.VoxRoom)]
    check(all(found.count(r) == 1 for r in rooms), f"Sale mancanti o doppie in {path}")
    counts = Counter()
    for piece in plan:
        kind, room = piece["type"], piece.get("room")
        if kind not in ("window", "door") or room not in rooms:
            continue
        cls = ue.VoxStudioWindow if kind == "window" else ue.VoxDoor
        matches = [a for a in actors if isinstance(a, cls) and f"Stanza:{room}" in map(str, a.tags)]
        label = f"{path} / {piece['name']}"
        check(len(matches) == 1, f"{label} assente o duplicata")
        actor = matches[0]
        loc = actor.get_actor_location()
        check(max(abs(a-b) for a, b in zip((loc.x, loc.y, loc.z), piece["location"])) < .01, f"Posizione {label}")
        check(abs((actor.get_actor_rotation().yaw-piece["yaw"]+180) % 360-180) < .01, f"Rotazione {label}")
        parts = actor.get_components_by_class(ue.StaticMeshComponent)
        meshes = Counter(c.static_mesh.get_name() for c in parts if c.static_mesh)
        expected = {"SM_Finestra": 1, "SM_Piega": 4} if kind == "window" else {"SM_Porta": 1, "SM_Telaio": 1}
        check(meshes == expected, f"{label} incompleta, {meshes}")
        counts.update(meshes)
    check(counts == {"SM_Porta": 8, "SM_Telaio": 8, "SM_Finestra": 8, "SM_Piega": 32}, f"{path} {counts}")
    ue.log(f"verifica_studi: {path} {dict(counts)}")


def main():
    names = (TOOLS / "studi.txt").read_text(encoding="utf-8-sig").splitlines()
    # Il 049 consegna anche il supporto opzionale. Le cuffie partono sul rack.
    names.append("SM_SupportoCuffie")
    check(len(set(names)) == len(names), "Modello ripetuto")
    check(PLANTS.keys() <= set(names), "Mancano piante in studi.txt")
    registry = ue.AssetRegistryHelpers.get_asset_registry()
    registry.scan_paths_synchronous([materiali.ROOT])
    registry.wait_for_completion()
    slots = sum(check_model(n) for n in names)
    plan = house.build_layout(house.load_plan())
    for path in (house.MAP_PATH, genera_bivio.LEVEL):
        check_level(path, plan)
    ue.log(f"verifica_studi: OK, {len(names)} mesh, {slots} slot e 8 studi su ogni mappa")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        ue.log_error(f"verifica_studi: ERRORE {error}")
        raise
    finally:
        if "--esci" in sys.argv:
            ue.SystemLibrary.quit_editor()
