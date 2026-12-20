"""Porta in Unreal i modelli esportati da Blender (compito 007). Gira dentro l'editor, lanciato da Tools/modelli.ps1:

    UnrealEditor-Cmd VoxShow.uproject "-ExecutePythonScript=Tools/modelli.py --lista <lista.json> --esito <esito.json> --esci"

La lista contiene nome, area, percorso fbx e triangoli_fonte contati in Blender prima della riduzione. Ogni modello va in
/Game/VoxShow/Modelli/<area>/<nome>. Gli slot di materiale si chiamano come i materiali di Unreal (CONTRATTI.md,
«Modelli»): li genera Tools/materiali.py. Per la stoffa del doppiatore si usa il suffisso _03.

Per i personaggi (SK_*) c'è di più, se il manichino di UE5 è nel progetto (Tools/modelli.ps1 lo copia dal motore in
/Game/Characters/Mannequins):
- le animazioni del manichino (ferma, cammina, corre) riportate sul suo scheletro con un IK Retargeter fatto da
  Unreal, in /Game/VoxShow/Modelli/Personaggi/Animazioni/<nome>/<nome>_Fermo, _Cammina, _Corsa;
- il confronto dello scheletro con quello del manichino (Saved/Modelli/scheletri.json, per Astra);
- il livello di prova /Game/VoxShow/Modelli/Prova/L_ProvaPersonaggio: il personaggio cammina e apre la bocca col
  volume di un file audio di prova (Saved/Modelli/prova-voce.wav, una voce finta fatta qui);
- i suoi materiali pronti per ossa e morph target (flag «Used with Skeletal Mesh» e «Used with Morph Targets»): senza,
  in gioco la faccia diventa grigia appena la bocca si apre.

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
from pathlib import Path

ROOT = "/Game/VoxShow/Modelli"
MATERIALS = "/Game/VoxShow/Materiali"
MANNEQUIN = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
MANNEQUIN_ANIMS = {
    "Fermo": "/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle",
    "Cammina": "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd",
    "Corsa": "/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd",
    "Destra": "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Right",
    "Sinistra": "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Left",
    "Indietro": "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Bwd",
    "CorsaDestra": "/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Right",
    "CorsaSinistra": "/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Left",
    "CorsaIndietro": "/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Bwd",
    "Salto": "/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Jump",
    "Caduta": "/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Fall_Loop",
    "Atterraggio": "/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Land",
}
TEST_FOLDER = f"{ROOT}/Prova"
TEST_LEVEL = f"{TEST_FOLDER}/L_ProvaPersonaggio"
TEST_SOUND = "S_ProvaVoce"

CINEMA_MODELS = (
    "SM_CieloSala", "SM_Rosone", "SM_DiffusoreSala", "SM_PannelloSala", "SM_AppliqueSala", "SM_PortaleSala",
    "SM_TendaSala", "SM_Ribalta", "SM_Fauteuil", "SM_Popcorn", "SM_Corsia", "SM_FilaSala", "SM_FronteFila",
    "SM_PortaSala", "SM_LanternaSala", "SM_MascheraSala", "SM_PassatoiaSala", "SM_ScalaCabina", "SM_VanoScala",
    "SM_Proiettore", "SM_Rullo", "SM_BancoCabina", "SM_ArchivioCabina", "SM_SoffittoCabina", "SM_ConsolleCabina",
    "SM_ParquetCabina", "SM_BoiserieCabina", "SM_FoderaCabina", "SM_PareteBanco",
)


TABLE_FINISHES = {
    "SM_Tavolino": ("Radica",), "SM_Frollino": ("Frolla",),
    "SM_Rivista": ("Carta", "Rivista"), "SM_Libro": ("Carta", "Libro"),
    "SM_Tazza": ("Smalti",), "SM_Piattino": ("Smalti",),
}
STUDIO_FINISHES = ("Officina", "NoceLeggio")
ROOM_NUMBERS = tuple(f"SM_NumeroStudio{i:02}" for i in range(1,9))
LECTERN_FINISHES = {
    "SM_PannelloLuce": (*STUDIO_FINISHES, "ScrittaNicchia"),
    "SM_ManopolaLuce": ("Officina", "ScrittaNicchia"),
    "SM_NicchiaStudio": (*STUDIO_FINISHES, "FeltroNicchia", "ScrittaNicchia"),
    **{name: ("Officina", "ScrittaNicchia") for name in ROOM_NUMBERS},
    "SM_BaseLeggio": STUDIO_FINISHES, "SM_SteloLeggio": STUDIO_FINISHES,
    "SM_Asta": STUDIO_FINISHES, "SM_Morsetto": STUDIO_FINISHES,
    "SM_Bilanciere": STUDIO_FINISHES, "SM_Avambraccio": STUDIO_FINISHES,
    "SM_Microfono": STUDIO_FINISHES, "SM_SupportoCuffie": STUDIO_FINISHES,
    "SM_Rack": (*STUDIO_FINISHES, "Serigrafia", "Quadrante", "CalzaRack"),
    "SM_Bobina": ("Officina", "Cartellino", "Flangia", "Nastro"),
    "SM_Faro": ("Officina", "TargaFaro", "GuscioFaro", "TrecciaFaro"),
    "SM_Nuvola": ("Officina", "FaldaNuvola", "TrecciaNuvola", "MarcaNuvola"),
    "SM_Porta": ("Officina", "NoceLeggio", "OttonePorta", "RoverePorta"),
    "SM_Telaio": ("Officina", "OttonePorta"),
    "SM_Sedia": (*STUDIO_FINISHES, "PelleSedia"),
    "SM_Diffusore": (*STUDIO_FINISHES, "LinoDiffusore", "PiastraDiffusore", "CalzaRack"),
    "SM_Banco": (*STUDIO_FINISHES, "Canali", "Ingressi", "Quadrante", "CalzaRack", "PelleLeggio"),
    "SM_Cursore": ("Officina",),
    "SM_Stampe": ("Officina", "Cartone", "NoceCornice", "Edizione"),
    "SM_ParetiStudio": ("Officina", "TramaPareti", "NocePareti"),
    "SM_Archivio": ("Officina", "Canaletto", "Catalogo", "TelaArchivio", "Sughero"),
    "SM_Scrivania": (*STUDIO_FINISHES, "Canaletto", "CuoioOttanio", "Ascolto", "Quadrante", "CalzaRack"),
    "SM_Occhiali": ("Officina", "Acetato"),
    "SM_Computer": (*STUDIO_FINISHES, "CuoioOttanio", "Terminale", "CalzaRack"),
    "SM_Tastiera": (*STUDIO_FINISHES, "Tasti"),
    "SM_Mouse": STUDIO_FINISHES,
    "SM_Diffrazione": (*STUDIO_FINISHES, "TestaTasselli", "VenaTasselli", "TargaDiffusore"),
    "SM_Listelli": ("Officina", "TestaDoghe", "FeltroCosta"),
    "SM_Finestra": ("Officina", "CimosaSala"),
    "SM_Piega": ("CimosaSala",),
    "SM_Schermo": ("Officina", "TramaTelo", "TargaTelo"),
    "SM_SoffittoStudio": ("Officina", "NoceLeggio", "ForiStudio"),
    "SM_OnAir": ("Officina", "OpalinaSpia", "TargaSpia"),
    "SM_Pannello": ("Officina", "BordoPannello", "FibraPannello", "TarghettaPannello"),
    "SM_Vetrata": ("Officina", "PiumaNoce"),
    "SM_ParquetStudio": ("Officina", "RovereStudio"),
    "SM_Leggio": ("Officina", "NoceLeggio", "PelleLeggio", "Copione"),
    "SM_Fogli": ("Officina", "NoceLeggio", "PelleLeggio", "Copione"),
}
STUDIO_PLANTS = {"SM_Pianta"+key: key for key in ("Ficus", "Monstera", "Palma", "Sansevieria")}
STUDIO_POTS = {name: "Gres"+key for name,key in STUDIO_PLANTS.items()}
AUTHORED_NORMALS = {*STUDIO_PLANTS, "SM_Pianta", "SM_Lettura", "SM_Divano", "SM_Seduta", "SM_Cuscino", "SM_Guanciale",
                    "SM_Tappeto", "SM_Cuffie", "SM_LastraRegia", *TABLE_FINISHES, *LECTERN_FINISHES}


def use_explicit_tangents(name, fraction):
    # In UE 5.9 NaniteBuilder azzera X e Y nella riserva ridotta. Solo
    # con tangenti implicite chiama CalcTangents (MikkTSpace) dopo il taglio.
    # La riserva integrale conserva invece i vettori della mesh originale.
    return fraction >= 1. or (name not in CINEMA_MODELS and name not in AUTHORED_NORMALS)

# Oggetti separati dallo stesso mobile nel 014. I collaudi usano anche questi conteggi
# per distinguere una collisione nuova da una scatola rimasta dall'importazione precedente.
STUDIO_UCX = {
    **dict.fromkeys(STUDIO_PLANTS, 1),
    "SM_Vetrata": 7, "SM_LastraRegia": 1,
    "SM_Porta": 1, "SM_Telaio": 3,
    "SM_ParquetStudio": 1,
    "SM_SoffittoStudio": 1,
    "SM_NicchiaStudio": 1, "SM_PannelloLuce": 1, "SM_ManopolaLuce": 1,
    "SM_PareteBanco": 1,
    "SM_ParetiStudio": 9,
    "SM_ParquetCabina": 1, "SM_BoiserieCabina": 1, "SM_PassatoiaSala": 1, "SM_FoderaCabina": 1,
    "SM_Ribalta": 1,
    "SM_ScalaCabina": 1, "SM_VanoScala": 1, "SM_ConsolleCabina": 2, "SM_BancoCabina": 51,
    "SM_ArchivioCabina": 1, "SM_SoffittoCabina": 1, "SM_Rullo": 1, "SM_Proiettore": 12,
    "SM_Fauteuil": 4, "SM_Corsia": 1, "SM_FilaSala": 1, "SM_FronteFila": 1, "SM_PortaleSala": 1, "SM_TendaSala": 1, "SM_Popcorn": 1,
    "SM_Rosone": 1, "SM_CieloSala": 1, "SM_AppliqueSala": 1, "SM_PannelloSala": 1,
    "SM_DiffusoreSala": 1, "SM_PortaSala": 1, "SM_LanternaSala": 1, "SM_MascheraSala": 1,
    "SM_Nastro": 3, "SM_Diffrazione": 1, "SM_Listelli": 1,
    "SM_AntaIngresso": 1, "SM_BancoIngresso": 2, "SM_Salotto": 4, "SM_TavoloLettura": 3,
    "SM_Felce": 2, "SM_Ficus": 1,
    "SM_Computer": 6, "SM_Cuffie": 3, "SM_SupportoCuffie": 3, "SM_Microfono": 4, "SM_Tavolino": 5,
    "SM_Asta": 3, "SM_Bilanciere": 6, "SM_Avambraccio": 5, "SM_Morsetto": 6,
    "SM_BaseLeggio": 4, "SM_SteloLeggio": 2, "SM_Leggio": 7, "SM_Fogli": 2,
    "SM_Archivio": 12, "SM_Divano": 10, "SM_Seduta": 1, "SM_Scrivania": 6, "SM_Banco": 3,
    "SM_Rack": 1,
    "SM_Sedia": 2,
    "SM_Diffusore": 1,
    "SM_Guanciale": 1, "SM_Cuscino": 1, "SM_Bobina": 1, "SM_Rivista": 1,
    "SM_Libro": 1, "SM_Piattino": 1, "SM_Tazza": 2, "SM_Frollino": 1,
    "SM_Occhiali": 1, "SM_Tastiera": 1, "SM_Mouse": 1, "SM_Pianta": 1,
    "SM_Lettura": 2,
}


# Obiettivi per istanza nel percorso senza Nanite. Sono triangoli della riserva,
# calcolati sulla sorgente Blender senza le collisioni UCX, mai sul LOD già ridotto.
FALLBACK_BUDGET = {
    "SM_Vetrata": 24000,
    "SM_ParquetStudio": 32000,
    "SM_SoffittoStudio": 32000,
    "SM_NicchiaStudio": 30000, "SM_PannelloLuce": 26000, "SM_ManopolaLuce": 12000,
    **{name: 19000 for name in ROOM_NUMBERS},
    "SM_ParquetCabina": 36000, "SM_BoiserieCabina": 41000, "SM_PassatoiaSala": 47600, "SM_FoderaCabina": 17080,
    "SM_Ribalta": 24000, "SM_DiffusoreSala": 24400,
    "SM_ScalaCabina": 98700, "SM_VanoScala": 73500, "SM_ConsolleCabina": 103500,
    "SM_BancoCabina": 179800, "SM_ArchivioCabina": 124300, "SM_SoffittoCabina": 195800,
    "SM_Rullo": 24500, "SM_Proiettore": 171058, "SM_PareteBanco": 109000,
    # Otto studi e quattro falde per vano. Le lettere ON AIR sono geometria.
    "SM_Listelli": 11000, "SM_Finestra": 17500, "SM_Piega": 12500, "SM_OnAir": 18400,
    "SM_Pannello": 5000, "SM_Diffrazione": 22500, "SM_Nuvola": 5000,
    # Dieci fari per studio. Verificare i due anelli antiriflesso alla prossima importazione.
    "SM_Faro": 16800,
    # Arredi che si ripetono anche nel foyer e al ristoro.
    "SM_Scrivania": 84000, "SM_Sedia": 116000, "SM_Archivio": 114000, "SM_Tavolino": 38000,
    "SM_Tappeto": 64000, "SM_Lettura": 44000, "SM_Divano": 62000, "SM_Tazza": 28000,
    "SM_Piattino": 15000, "SM_Frollino": 9000,
    "SM_Stampe": 14500,
    "SM_Banco": 125000, "SM_Rack": 128000,
    "SM_Diffusore": 94000,
    "SM_ParetiStudio": 36000,
    # Da vicino si devono distinguere le cerniere, gli snodi e la griglia del microfono.
    "SM_Leggio": 62000, "SM_BaseLeggio": 32000, "SM_SteloLeggio": 25000, "SM_Fogli": 22000,
    "SM_Fauteuil": 35600, "SM_FronteFila": 11000, "SM_Corsia": 14800, "SM_FilaSala": 8500, "SM_PortaSala": 48000,
    "SM_CieloSala": 25500, "SM_AppliqueSala": 23200,
    "SM_Porta": 32000, "SM_Telaio": 10000,
    "SM_Cuffie": 142000, "SM_SupportoCuffie": 38000, "SM_Asta": 44000,
    "SM_Avambraccio": 30000, "SM_Bilanciere": 32000, "SM_Morsetto": 24000,
    "SM_Computer": 78000, "SM_Tastiera": 101000, "SM_Mouse": 47000, "SM_Schermo": 64000,
}


def fallback_fraction(name, triangles):
    if triangles <= 0:
        raise ValueError(f"{name}: modello senza triangoli")
    if name in FALLBACK_BUDGET:
        return min(1., FALLBACK_BUDGET[name] / triangles)
    if name == "SM_Pianta" or name in STUDIO_PLANTS:
        # Le sonde sui 18 getti usano le UV1 e UV2 della riserva.
        return .15
    if name == "SM_Microfono":
        # 128 fili da 152 tratti a sezione pentagonale, oltre 194.000 triangoli sulla rete esterna.
        return .75
    # Fodere ricostruite sulla CPU e piccoli dettagli da leggere da vicino.
    if name in {"SM_Cuscino", "SM_Guanciale", "SM_Seduta",
                "SM_Libro", "SM_LastraRegia",
                "SM_Rivista", "SM_Occhiali", "SM_Cursore", "SM_Bobina"}:
        return 1.
    return .62


def _arg(argv, name):
    if name in argv and argv.index(name) + 1 < len(argv):
        return argv[argv.index(name) + 1]
    return None


def _options(skeletal, name=None, *, from_entrance=False):
    import unreal

    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", skeletal)
    ui.set_editor_property("mesh_type_to_import",
                           unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH)
    ui.set_editor_property("automated_import_should_detect_type", False)
    ui.set_editor_property("import_materials", False)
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
        # Illuminazione dinamica. Conservare anche UV1 e UV2 delle foglie.
        data.set_editor_property("generate_lightmap_u_vs", False)
        if from_entrance or name in AUTHORED_NORMALS:
            # Sulle chiusure sottili di guaine, fiori e orli il ricalcolo per
            # triangolo può annullare la normale continua prodotta da Blender.
            data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    # Unità e assi li dichiara l'FBX: 1 m di Blender diventa 100 cm, Z in alto.
    data.set_editor_property("convert_scene", True)
    data.set_editor_property("force_front_x_axis", False)
    data.set_editor_property("convert_scene_unit", True)
    data.set_editor_property("import_uniform_scale", 1.0)
    return ui


def _hook_materials(mesh, skeletal):
    from materiali import instance_name
    import unreal

    slots, hooked = [], []
    materials = list(mesh.get_editor_property("materials" if skeletal else "static_materials"))
    changed = False
    for slot in materials:
        name = str(slot.get_editor_property("material_slot_name"))
        slots.append(name)
        path = f"{MATERIALS}/{instance_name(name, mesh.get_name())}"
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            material = unreal.load_asset(path)
            if slot.get_editor_property("material_interface") != material:
                slot.set_editor_property("material_interface", material)
                changed = True
            if skeletal:
                base = material.get_base_material()
                for flag in ("used_with_skeletal_mesh", "used_with_morph_targets"):
                    if not base.get_editor_property(flag):
                        raise RuntimeError(f"{path} senza {flag}")
            hooked.append(name)
        else:
            raise RuntimeError(f"manca il materiale {path}")
    if changed:
        mesh.set_editor_property("materials" if skeletal else "static_materials", materials)
    return slots, hooked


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


# Questi FBX conservano le normali di Blender. MikkTSpace lascia alcuni assi
# degeneri su dettagli sottili. La funzione dell'editor completa solo tali basi.
ENTRANCE_BASES = {
    "SM_BancoIngresso", "SM_TavoloLettura", "SM_Tramonto", "SM_Accordo",
    "SM_Partitura", "SM_VoxShow", "SM_Caffe", "SM_Pellicola", "SM_Portone",
    "SM_AntaIngresso", "SM_Imbotte", "SM_Seminato", "SM_NuvolaIngresso", "SM_Plafone",
}


def prepare_entrance_basis(mesh):
    import unreal

    count = unreal.VoxModelLibrary.prepare_entrance_tangents(mesh)
    if count < 0:
        raise RuntimeError(f"{mesh.get_name()}: dati non adatti al calcolo delle tangenti")
    return count


def import_one(item):
    import unreal

    name, area, fbx = item["nome"], item["area"], item["fbx"]
    skeletal = name.startswith("SK_")
    source = item["triangoli_fonte"]
    if source <= 0:
        raise ValueError(f"{name}: modello senza triangoli")
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", fbx)
    task.set_editor_property("destination_path", f"{ROOT}/{area}")
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    entrance = area == "Ingresso"
    task.set_editor_property("options", _options(skeletal, name, from_entrance=entrance))
    path = f"{ROOT}/{area}/{name}"
    if name in STUDIO_UCX and unreal.EditorAssetLibrary.does_asset_exist(path):
        # Interchange può mantenere il vecchio convesso automatico oltre alle nuove UCX.
        # Svuotare in memoria solo il corpo del modello rigenerato. Si salva dopo la verifica.
        old = unreal.load_asset(path)
        if _measure(old, False)["collisioni"]:
            unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(old)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    if not skeletal and area in {"Stanze", "Ingresso", "Ali", "Ristoro"}:
        paths = {str(p).split(".")[0] for p in task.get_editor_property("imported_object_paths")}
        if path not in paths:
            raise RuntimeError(f"Nessun nuovo oggetto importato per {name}")
    mesh = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    wanted = unreal.SkeletalMesh if skeletal else unreal.StaticMesh
    if not isinstance(mesh, wanted):
        return {"nome": name, "ok": False, "errore": f"l'importazione non ha fatto {path}"}
    slots, hooked = _hook_materials(mesh, skeletal)
    result = {"nome": name, "ok": True, "asset": path, "slot": slots, "agganciati": hooked,
              "triangoli_fonte": source}
    if not skeletal and area in {"Stanze", "Ingresso", "Ali", "Ristoro"}:
        # Interchange può mantenere l'opzione di costruzione della mesh
        # precedente anche se l'importatore FBX ha ricevuto False.
        editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        build = editor.get_lod_build_settings(mesh, 0)
        flag = "generate_lightmap_u_vs" if hasattr(build, "generate_lightmap_u_vs") else "generate_lightmap_uvs"
        # Sul banco e sulle minuterie del foyer il ricalcolo perde le normali dei biselli.
        keep_normals = (entrance or name in AUTHORED_NORMALS) and build.get_editor_property("recompute_normals")
        if build.get_editor_property(flag) or keep_normals:
            build.set_editor_property(flag, False)
            if keep_normals:
                build.set_editor_property("recompute_normals", False)
            editor.set_lod_build_settings(mesh, 0, build)
        build = editor.get_lod_build_settings(mesh, 0)
        if entrance:
            result["istanze_materiali"] = {
                str(slot.get_editor_property("material_slot_name")):
                    slot.get_editor_property("material_interface").get_name()
                for slot in mesh.get_editor_property("static_materials")
            }
            result["normali_fbx"] = not build.get_editor_property("recompute_normals")
            if not result["normali_fbx"]:
                raise RuntimeError(f"{name}: ricalcolo delle normali del foyer ancora attivo")
            expected = item.get("materiali")
            if expected and sorted(hooked) != sorted(expected):
                raise RuntimeError(f"{name}: slot dopo il rientro diversi dal rapporto Blender, {hooked}")
        if build.get_editor_property(flag):
            raise RuntimeError(f"{name}: generazione UV per lightmap ancora attiva")
        fraction = fallback_fraction(name, source) if area == "Stanze" else 1.
        result["obiettivo_riserva"] = round(source * fraction)
        settings = mesh.get_editor_property("nanite_settings")
        # La lastra traslucida deve usare la mesh integrale, senza Nanite.
        opaque = name != "SM_LastraRegia"
        settings.set_editor_property("enabled", opaque)
        settings.set_editor_property("explicit_tangents", use_explicit_tangents(name, fraction))
        settings.set_editor_property("fallback_target", unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
        if name in STUDIO_PLANTS or name in {"SM_Pianta", "SM_Cuscino", "SM_Guanciale"}:
            mesh.set_editor_property("allow_cpu_access", True)
        settings.set_editor_property("fallback_percent_triangles", fraction)
        mesh.set_editor_property("nanite_settings", settings)
        result["nanite"] = mesh.get_editor_property("nanite_settings").get_editor_property("enabled")
        if result["nanite"] != opaque:
            raise RuntimeError(f"Impostazione Nanite inattesa per {name}")
        if entrance and name in ENTRANCE_BASES:
            result["angoli_corretti"] = prepare_entrance_basis(mesh)
    result.update(_measure(mesh, skeletal))
    if "obiettivo_riserva" in result:
        if result["triangoli"] <= 0:
            raise RuntimeError(f"{name}: riserva senza triangoli")
        if result["triangoli"] > result["obiettivo_riserva"] * 1.1:
            unreal.log_warning(f"{name}: riserva di {result['triangoli']} triangoli, "
                               f"obiettivo {result['obiettivo_riserva']}")
    if name in STUDIO_UCX and result["collisioni"] != STUDIO_UCX[name]:
        raise RuntimeError(f"{name}: {result['collisioni']} collisioni, attese {STUDIO_UCX[name]}")
    # Si salva tutto quello che l'importazione ha toccato: il modello e lo scheletro.
    if not skeletal:
        # Un'importazione fallita nello stesso giro può avere lasciato un corpo incompleto in memoria.
        if not unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False):
            raise RuntimeError(f"Salvataggio non riuscito per {name}")
    elif not unreal.EditorAssetLibrary.save_directory(f"{ROOT}/{area}", only_if_is_dirty=True, recursive=True):
        raise RuntimeError(f"Salvataggio non riuscito dopo l'importazione di {name}")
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
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import materiali
        if "--riusa-materiali" not in argv:
            # Anche se nessuna mesh è cambiata, le finiture possono essere scadute.
            materiali.prepare(items, None if items else Path(folder_out) / "fbx")
            if not items:
                results.append({"nome": "Finiture", "ok": True})
        elif any(not item["nome"].startswith("SM_") for item in items):
            raise ValueError("Il riuso dei materiali è previsto solo per gli arredi")
        chenille_ready = False
        table_ready = set()
        lectern_ready = set()
        # La base può arrivare prima dei fogli. Preparare subito le istanze comuni a tutta la coda.
        # Il cedro e la grafite delle matite appartengono alla stessa serie dei copioni.
        with_pages = any(item.get("nome") == "SM_Scrivania" or
                         "Copione" in LECTERN_FINISHES.get(item.get("nome"), ()) for item in items)
        for item in items:
            try:
                # Un errore sulle finiture di un solo oggetto non ferma gli altri FBX.
                if item["nome"] == "SM_LastraRegia":
                    materiali.studio_glass()
                if item["nome"] == "SM_Microfono":
                    materiali.pop_screen()
                if item["nome"] == "SM_Cuffie":
                    materiali.headphones(Path(item["fbx"]).parent)
                elif item["nome"] == "SM_Pianta":
                    materiali.strelitzia(Path(item["fbx"]).parent)
                elif item["nome"] == "SM_Ficus":
                    # Interchange usa anche il nome del PNG. Dare ai tre file un
                    # nome esclusivo prima dell'importazione, fuori dal set degli studi.
                    from shutil import copyfile
                    maps = Path(__file__).resolve().parents[1] / "Saved" / "088" / "mappe"
                    for kind in ("Tinta", "Rilievo", "Ruvido"):
                        copyfile(maps / f"T_Ficus_{kind}.png", maps / f"T_FicusIngresso_{kind}.png")
                    materiali.foliage(maps, "FicusIngresso")
                elif item["nome"] in STUDIO_PLANTS:
                    surfaces = [STUDIO_PLANTS[item["nome"]]]
                    if item["nome"] in STUDIO_POTS:
                        surfaces.append(STUDIO_POTS[item["nome"]])
                    materiali.foliage(Path(item["fbx"]).parent, *surfaces)
                elif item["nome"] == "SM_Lettura":
                    materiali.piantana(Path(item["fbx"]).parent)
                elif item["nome"] == "SM_Tappeto":
                    materiali.rug(Path(item["fbx"]).parent)
                elif item["nome"] in LECTERN_FINISHES:
                    if item["nome"] == "SM_Stampe" and "--riusa-materiali" in argv:
                        materiali.prints(Path(item["fbx"]).parent)
                    if item["nome"] == "SM_SoffittoStudio" and "--riusa-materiali" in argv:
                        materiali.ceiling_finishes()
                    # Anche con un solo pezzo in coda, caricare ogni serie necessaria una volta.
                    # Sul dimmer si usano esclusivamente le finiture già presenti in sala.
                    surfaces = LECTERN_FINISHES[item["nome"]]
                    if "--riusa-materiali" in argv and item["nome"] in ("SM_PannelloLuce", "SM_ManopolaLuce"):
                        surfaces = ()
                    for surface in surfaces:
                        if surface not in lectern_ready:
                            materiali.lectern(Path(item["fbx"]).parent, surface, with_pages=with_pages)
                            lectern_ready.add(surface)
                elif item["nome"] in {"SM_Divano", "SM_Seduta"}:
                    # I due FBX possono arrivare in qualunque ordine o separatamente.
                    folder = Path(item["fbx"]).parent
                    if not chenille_ready:
                        materiali.upholstery(folder, "Ciniglia")
                        chenille_ready = True
                    if item["nome"] == "SM_Divano":
                        materiali.upholstery(folder, "Plaid")
                elif item["nome"] in TABLE_FINISHES:
                    # Anche con --riusa-materiali si preparano le finiture dedicate.
                    # Carta e smalti servono pure importando un solo pezzo della coppia.
                    for surface in TABLE_FINISHES[item["nome"]]:
                        if surface not in table_ready:
                            materiali.tabletop(Path(item["fbx"]).parent, surface)
                            table_ready.add(surface)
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
        import traceback
        unreal.log_error(traceback.format_exc())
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
    if "--finiture" in sys.argv:
        # Processo Blender indipendente dagli FBX, anche quando manca una sola texture.
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Modelli"))
        from finiture import generate
        generate(Path(_arg(sys.argv, "--finiture")))
    elif "--esporta" in sys.argv:
        # Blender esegue questo secondo script dopo quello del modello, nella stessa scena.
        import bpy
        count = 0
        for obj in bpy.context.scene.objects:
            if obj.type == "MESH" and not obj.name.startswith("UCX_"):
                obj.data.calc_loop_triangles()
                count += len(obj.data.loop_triangles)
        print(f"VOX_TRIANGOLI={count}", flush=True)
    else:
        main(sys.argv[1:])
