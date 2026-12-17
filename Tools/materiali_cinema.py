"""Aggiornamento mirato del cinema per chi ha già le finiture del 031."""
import sys
from pathlib import Path

import unreal as ue


try:
    here = Path(__file__).resolve().parent
    sys.path.insert(0,str(here))
    from materiali import cinema_finishes
    cinema_finishes(here.parent / "Saved" / "Modelli" / "fbx")
    ue.log("cinema: velluto, damasco e telo pronti")
    for name in ("M_VoxSuperficie", "M_VoxSatinato", "M_VoxLegno", "M_VoxPanno"):
        material = ue.load_asset("/Game/VoxShow/Materiali/" + name)
        if not isinstance(material, ue.Material):
            raise RuntimeError(f"Manca il materiale {name}")
        setting = "used_with_instanced_static_meshes"
        if not material.get_editor_property(setting):
            material.set_editor_property(setting, True)
            if not ue.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False):
                raise RuntimeError(f"Impossibile salvare {name}")
        ue.log(f"cinema: istanze pronte per {name}")
finally:
    ue.SystemLibrary.quit_editor()
