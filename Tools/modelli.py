"""Porta in Unreal i modelli esportati da Blender (compito 007). Gira dentro l'editor, lanciato da Tools/modelli.ps1:

    UnrealEditor-Cmd VoxShow.uproject "-ExecutePythonScript=Tools/modelli.py --lista <lista.json> --esito <esito.json> --esci"

La lista è [{"nome": "SM_Porta", "area": "Stanze", "fbx": "C:/.../SM_Porta.fbx"}, ...]. Ogni modello va in
/Game/VoxShow/Modelli/<area>/<nome>. Gli slot di materiale si chiamano come i materiali di Unreal (CONTRATTI.md,
«Modelli»): se /Game/VoxShow/Materiali/<slot> c'è, lo slot prende quello; se no resta il materiale provvisorio che
l'importazione fa dal colore di Blender, nella cartella del modello.

Per i personaggi (SK_*) c'è di più, se il manichino di UE5 è nel progetto (Tools/modelli.ps1 lo copia dal motore in
/Game/Characters/Mannequins):
- le animazioni del manichino (ferma, cammina, corre) riportate sul suo scheletro con un IK Retargeter fatto da
  Unreal, in /Game/VoxShow/Modelli/Personaggi/Animazioni/<nome>/<nome>_Fermo, _Cammina, _Corsa;
- il confronto dello scheletro con quello del manichino (Saved/Modelli/scheletri.json, per Astra);
- il livello di prova /Game/VoxShow/Modelli/Prova/L_ProvaPersonaggio: il personaggio cammina e apre la bocca col
  volume di un file audio di prova (Saved/Modelli/prova-voce.wav, una voce finta fatta qui);
- i suoi materiali pronti per ossa e morph target (flag «Used with Skeletal Mesh» e «Used with Morph Targets»): senza,
  in gioco la faccia diventa grigia appena la bocca si apre. I materiali provvisori dell'importazione passano a una
  copia del loro materiale di base in /Game/VoxShow/Modelli/Materiali, con gli stessi colori.

L'esito va in un file JSON, un oggetto per modello: nome, ok, errore, triangoli, collisioni, misure, slot, forme e,
per i personaggi, animazioni, scheletro e avvisi.
"""

import json
import math
import os
import random
import struct
import sys
import wave

ROOT = "/Game/VoxShow/Modelli"
MATERIALS = "/Game/VoxShow/Materiali"
MANNEQUIN = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
MANNEQUIN_ANIMS = {
    "Fermo": "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle",
    "Cammina": "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd",
    "Corsa": "/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd",
}
# Le copie dei materiali di base che non stanno nel progetto (quello che l'importazione FBX usa per i colori di
# Blender sta nel plugin Interchange del motore): servono per accendere i flag dei personaggi.
BASE_COPIES = f"{ROOT}/Materiali"
# Un materiale senza questi flag, su un personaggio che apre la bocca (morph target), in gioco diventa grigio.
SKIN_FLAGS = ("used_with_skeletal_mesh", "used_with_morph_targets")
TEST_FOLDER = f"{ROOT}/Prova"
TEST_LEVEL = f"{TEST_FOLDER}/L_ProvaPersonaggio"
TEST_SOUND = "S_ProvaVoce"


def _arg(argv, name):
    if name in argv and argv.index(name) + 1 < len(argv):
        return argv[argv.index(name) + 1]
    return None


def _options(skeletal):
    import unreal

    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", skeletal)
    ui.set_editor_property("mesh_type_to_import",
                           unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH)
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("import_materials", True)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", skeletal)
    if skeletal:
        data = ui.get_editor_property("skeletal_mesh_import_data")
        data.set_editor_property("import_morph_targets", True)
    else:
        data = ui.get_editor_property("static_mesh_import_data")
        data.set_editor_property("combine_meshes", True)
        # Le UCX_ del modello vincono; senza, la scatola automatica (CONTRATTI.md, «Modelli»).
        data.set_editor_property("auto_generate_collision", True)
        data.set_editor_property("generate_lightmap_u_vs", True)
    # Unità e assi li dichiara l'FBX: 1 m di Blender diventa 100 cm, Z in alto.
    data.set_editor_property("convert_scene", True)
    data.set_editor_property("force_front_x_axis", False)
    data.set_editor_property("convert_scene_unit", True)
    data.set_editor_property("import_uniform_scale", 1.0)
    return ui


def _hook_materials(mesh, skeletal):
    """Lo slot prende /Game/VoxShow/Materiali/<slot> se c'è. Restituisce gli slot e quali sono stati agganciati."""
    import unreal

    slots, hooked = [], []
    materials = list(mesh.get_editor_property("materials" if skeletal else "static_materials"))
    changed = False
    for slot in materials:
        name = str(slot.get_editor_property("material_slot_name"))
        slots.append(name)
        path = f"{MATERIALS}/{name}"
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            material = unreal.load_asset(path)
            if slot.get_editor_property("material_interface") != material:
                slot.set_editor_property("material_interface", material)
                changed = True
            hooked.append(name)
    if changed:
        mesh.set_editor_property("materials" if skeletal else "static_materials", materials)
    return slots, hooked


def _ready_for_skin(material):
    """Accende i flag di SKIN_FLAGS su un materiale di base del progetto. True se ha dovuto cambiarlo."""
    import unreal

    missing = [flag for flag in SKIN_FLAGS if not material.get_editor_property(flag)]
    for flag in missing:
        material.set_editor_property(flag, True)
    if missing:
        # Basta salvarlo: gli shader nuovi si fanno quando l'editor o il gioco lo caricano (qui non c'è renderer).
        unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False)
    return bool(missing)


def _materials_for_skin(mesh):
    """I materiali di un personaggio devono poter seguire ossa e morph target. Quelli che l'importazione fa sono
    istanze di un materiale del motore, che non si tocca: si riattaccano a una sua copia nel progetto, coi flag accesi
    e gli stessi parametri (i colori restano). Un materiale di base del progetto (quelli di Materiali/) prende i flag
    e basta. Restituisce i nomi dei materiali cambiati."""
    import unreal

    changed = []
    for slot in mesh.get_editor_property("materials"):
        material = slot.get_editor_property("material_interface")
        if material is None:
            continue
        base = material.get_base_material()
        if base is None:
            continue
        if base.get_path_name().startswith("/Game/"):
            if _ready_for_skin(base):
                changed.append(base.get_name())
            continue
        if not isinstance(material, unreal.MaterialInstanceConstant) or not material.get_path_name().startswith("/Game/"):
            continue  # un materiale del motore usato così com'è: niente da fare qui (e in gioco resterebbe grigio)
        copy_path = f"{BASE_COPIES}/{base.get_name()}"
        if unreal.EditorAssetLibrary.does_asset_exist(copy_path):
            copy = unreal.load_asset(copy_path)
        else:
            copy = unreal.EditorAssetLibrary.duplicate_asset(base.get_path_name().split(".")[0], copy_path)
            if copy is None:
                raise RuntimeError(f"non riesco a copiare {base.get_path_name()} in {copy_path}")
        _ready_for_skin(copy)
        if material.get_editor_property("parent") != copy:
            unreal.MaterialEditingLibrary.set_material_instance_parent(material, copy)
            unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False)
            changed.append(material.get_name())
    return changed


def _measure(mesh, skeletal):
    import unreal

    out = {}
    if skeletal:
        box = mesh.get_bounds().box_extent
        origin = mesh.get_bounds().origin
        out["misure"] = [round(2 * v, 2) for v in (box.x, box.y, box.z)]
        out["centro"] = [round(v, 2) for v in (origin.x, origin.y, origin.z)]
        out["forme"] = [str(n) for n in mesh.get_all_morph_target_names()]
        skeleton = mesh.get_editor_property("skeleton")
        out["ossa"] = len(skeleton.get_editor_property("bone_tree")) if skeleton else 0
    else:
        box = mesh.get_bounding_box()
        out["min"] = [round(v, 2) for v in (box.min.x, box.min.y, box.min.z)]
        out["max"] = [round(v, 2) for v in (box.max.x, box.max.y, box.max.z)]
        out["triangoli"] = mesh.get_num_triangles(0)
        # get_simple_collision_count risponde 0 anche con le UCX importate: si contano i volumi del corpo.
        body = mesh.get_editor_property("body_setup")
        agg = body.get_editor_property("agg_geom") if body else None
        out["collisioni"] = sum(len(agg.get_editor_property(k)) for k in
                                ("box_elems", "convex_elems", "sphere_elems", "sphyl_elems")) if agg else 0
    return out


def import_one(item):
    import unreal

    name, area, fbx = item["nome"], item["area"], item["fbx"]
    skeletal = name.startswith("SK_")
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", fbx)
    task.set_editor_property("destination_path", f"{ROOT}/{area}")
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    task.set_editor_property("options", _options(skeletal))
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    path = f"{ROOT}/{area}/{name}"
    mesh = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    wanted = unreal.SkeletalMesh if skeletal else unreal.StaticMesh
    if not isinstance(mesh, wanted):
        return {"nome": name, "ok": False, "errore": f"l'importazione non ha fatto {path}"}
    slots, hooked = _hook_materials(mesh, skeletal)
    result = {"nome": name, "ok": True, "asset": path, "slot": slots, "agganciati": hooked}
    if skeletal:
        result["materiali_per_personaggi"] = _materials_for_skin(mesh)
    result.update(_measure(mesh, skeletal))
    # Si salva tutto quello che l'importazione ha toccato: il modello, i materiali provvisori, lo scheletro.
    unreal.EditorAssetLibrary.save_directory(f"{ROOT}/{area}", only_if_is_dirty=True, recursive=True)
    return result


def fake_voice(path, seconds=8.0, rate=48000):
    """Una voce finta ma che parla: sillabe di 0,1-0,3 s su una nota che oscilla, frasi con pause, a -3 dB.
    Sempre uguale (seme fisso), per le prove della bocca."""
    rng = random.Random(7)
    samples = [0.0] * int(seconds * rate)
    t = 0.4
    while t < seconds - 0.6:
        phrase_end = min(seconds - 0.5, t + rng.uniform(1.2, 2.4))
        while t < phrase_end:
            length = rng.uniform(0.1, 0.3)
            loud = rng.uniform(0.35, 1.0)
            pitch = rng.uniform(120, 190)
            start, count = int(t * rate), int(length * rate)
            phase = 0.0
            for i in range(count):
                if start + i >= len(samples):
                    break
                x = i / count
                envelope = loud * math.sin(math.pi * x) ** 0.6
                f0 = pitch * (1 + 0.04 * math.sin(2 * math.pi * 5 * x))
                phase += 2 * math.pi * f0 / rate
                # Le armoniche più forti verso i 700 Hz, come una vocale aperta.
                value = sum(math.sin(k * phase) / k * (1.5 if 500 < k * f0 < 1100 else 1.0) for k in range(1, 12))
                samples[start + i] = envelope * value
            t += length + rng.uniform(0.03, 0.1)
        t = phrase_end + rng.uniform(0.4, 0.8)
    peak = max(abs(v) for v in samples) or 1.0
    scale = 10 ** (-3 / 20) / peak
    with wave.open(path, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v * scale)) * 32767)) for v in samples))


def _compare_skeletons(mannequin, model):
    """Cosa ha lo scheletro del modello che il manichino non ha, o ha diverso: per Astra."""
    known = {b["nome"]: b for b in mannequin["ossa"]}
    missing, parents, far = [], [], []
    for bone in model["ossa"]:
        twin = known.get(bone["nome"])
        if not twin:
            missing.append(bone["nome"])
            continue
        if twin["padre"] != bone["padre"]:
            parents.append(f"{bone['nome']}: padre {bone['padre'] or '-'}, nel manichino {twin['padre'] or '-'}")
        gap = math.dist(twin["nel_modello"], bone["nel_modello"])
        far.append((round(gap, 1), bone["nome"]))
    far.sort(reverse=True)
    names = {b["nome"] for b in model["ossa"]}
    return {
        "ossa": len(model["ossa"]),
        "ossa_del_manichino": len(mannequin["ossa"]),
        "non_nel_manichino": missing,
        "padri_diversi": parents,
        "del_manichino_che_mancano": [b["nome"] for b in mannequin["ossa"] if b["nome"] not in names],
        "piu_lontane_dal_manichino_cm": far[:8],
    }


def prepare_character(name, mesh_path, folder_out):
    """Animazioni del manichino sul personaggio e confronto degli scheletri. Dà (animazioni, scheletro, avvisi)."""
    import unreal

    warnings = []
    if not unreal.EditorAssetLibrary.does_asset_exist(MANNEQUIN):
        return {}, {}, [f"il manichino {MANNEQUIN} non c'è: niente animazioni (Tools/modelli.ps1 lo copia dal motore)"]
    source, target = unreal.load_asset(MANNEQUIN), unreal.load_asset(mesh_path)

    mannequin = json.loads(unreal.VoxModelLibrary.describe_skeleton(source))
    model = json.loads(unreal.VoxModelLibrary.describe_skeleton(target))
    with open(os.path.join(folder_out, "scheletri.json"), "w", encoding="utf-8") as f:
        json.dump({"manichino": mannequin, name: model}, f, ensure_ascii=False, indent=1)
    skeleton = _compare_skeletons(mannequin, model)

    # IK Rig e retargeter li prepara Unreal, come «Auto Generate Retargeter» della finestra Retarget Animations.
    # Servono solo a fare le animazioni: restano in memoria (un asset cancellato resta in memoria fino alla fine e
    # non se ne può creare uno nuovo con lo stesso nome, così il passo si può ripetere).
    folder = f"{ROOT}/Personaggi/Animazioni/{name}"
    rig_source = unreal.new_object(unreal.IKRigDefinition)
    rig_target = unreal.new_object(unreal.IKRigDefinition)
    retargeter = unreal.new_object(unreal.IKRetargeter)
    made = unreal.IKRetargetBatchOperation.auto_generate_retarget_assets(source, target, rig_source, rig_target, retargeter)
    skeleton["modello_di_unreal"] = {"manichino": str(made.get_editor_property("source_template_name")),
                                     name: str(made.get_editor_property("target_template_name"))}

    done = {}
    for label, path in MANNEQUIN_ANIMS.items():
        # Una per volta, col nome finale già giusto: <nome>_Cammina, sovrascritta se c'era.
        inputs = unreal.IKRetargetBatchOperationInputs()
        inputs.set_editor_property("assets_to_retarget", [unreal.EditorAssetLibrary.find_asset_data(path)])
        inputs.set_editor_property("source_mesh", source)
        inputs.set_editor_property("target_mesh", target)
        inputs.set_editor_property("ik_retarget_asset", retargeter)
        inputs.set_editor_property("target_path", folder)
        inputs.set_editor_property("search", path.rsplit("/", 1)[-1])
        inputs.set_editor_property("replace", f"{name}_{label}")
        inputs.set_editor_property("include_referenced_assets", False)
        inputs.set_editor_property("overwrite_existing_files", True)
        results = unreal.IKRetargetBatchOperation.run_batch_retarget_with_results(inputs)
        ok = [r for r in results if r.get_editor_property("status") == unreal.IKRetargetBatchAssetStatus.RETARGETED]
        if not ok:
            reasons = "; ".join(str(r.get_editor_property("reason")) for r in results) or "nessun risultato"
            warnings.append(f"{label}: non riportata ({reasons})")
            continue
        done[label] = str(ok[0].get_editor_property("retargeted_asset").package_name)
    unreal.EditorAssetLibrary.save_directory(folder, only_if_is_dirty=False, recursive=True)
    return done, skeleton, warnings


def build_test_level(name, mesh_path, animation, folder_out):
    """Il livello di prova: il personaggio cammina su un pavimento al sole e parla con la voce finta."""
    import unreal

    wav = os.path.join(folder_out, "prova-voce.wav")
    fake_voice(wav)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", wav)
    task.set_editor_property("destination_path", TEST_FOLDER)
    task.set_editor_property("destination_name", TEST_SOUND)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    sound = unreal.load_asset(f"{TEST_FOLDER}/{TEST_SOUND}")
    if not sound:
        raise RuntimeError("non riesco a importare la voce di prova")
    sound.set_editor_property("looping", True)
    unreal.EditorAssetLibrary.save_directory(TEST_FOLDER, only_if_is_dirty=True, recursive=False)

    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # Il livello c'era: si riapre e si svuota (cancellato, resterebbe in memoria col suo nome).
    if unreal.EditorAssetLibrary.does_asset_exist(TEST_LEVEL):
        if not les.load_level(TEST_LEVEL):
            raise RuntimeError(f"non riesco ad aprire {TEST_LEVEL}")
        eas.destroy_actors(eas.get_all_level_actors())
    elif not les.new_level(TEST_LEVEL, False):
        raise RuntimeError(f"non riesco a creare {TEST_LEVEL}")
    floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -5))
    floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube.Cube"))
    floor.set_actor_scale3d(unreal.Vector(20, 20, 0.1))
    floor.set_actor_label("Pavimento")
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500), unreal.Rotator(0, -45, 120))
    sun.set_actor_label("Sole")
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)).set_actor_label("Cielo")
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 300))
    sky.light_component.set_editor_property("real_time_capture", True)
    sky.set_actor_label("Luce del cielo")
    # Il personaggio guarda +Y (CONTRATTI.md, «Modelli»): chi entra gli sta davanti e lo guarda.
    puppet = eas.spawn_actor_from_class(unreal.VoxPuppet, unreal.Vector(0, 0, 0))
    puppet.set_editor_property("model", unreal.load_asset(mesh_path))
    if animation:
        puppet.set_editor_property("animation", unreal.load_asset(animation))
    puppet.set_editor_property("sound", sound)
    puppet.set_actor_label(name)
    eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 350, 100), unreal.Rotator(0, 0, -90))
    if not les.save_current_level():
        raise RuntimeError(f"non riesco a salvare {TEST_LEVEL}")
    return TEST_LEVEL


def main(argv):
    import unreal

    lista, esito = _arg(argv, "--lista"), _arg(argv, "--esito")
    folder_out = os.path.dirname(os.path.abspath(esito or lista))
    results = []
    code = 0
    try:
        with open(lista, encoding="utf-8") as f:
            items = json.load(f)
        for item in items:
            try:
                result = import_one(item)
                if result["ok"] and result["nome"].startswith("SK_"):
                    anims, skeleton, warnings = prepare_character(result["nome"], result["asset"], folder_out)
                    result.update({"animazioni": anims, "scheletro": skeleton, "avvisi": warnings})
                    if result["nome"] == "SK_Persona":
                        result["livello"] = build_test_level(result["nome"], result["asset"], anims.get("Cammina"),
                                                             folder_out)
            except Exception as err:  # noqa: BLE001 - un modello rotto non ferma gli altri
                result = {"nome": item.get("nome", "?"), "ok": False, "errore": str(err)}
            results.append(result)
            if result["ok"]:
                unreal.log(f"modelli: OK {result['nome']}")
            else:
                unreal.log_error(f"modelli: ERRORE {result['nome']}: {result['errore']}")
                code = 1
    except Exception as err:  # noqa: BLE001 - nell'editor l'errore va nel registro, non in una finestra
        unreal.log_error(f"modelli: ERRORE {err}")
        code = 1
    if esito:
        with open(esito, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
    unreal.log(f"modelli: FINE {sum(r['ok'] for r in results)} su {len(results)}")
    if "--esci" in argv:
        unreal.SystemLibrary.quit_editor()
    return code


if __name__ == "__main__":
    main(sys.argv[1:])
