"""Genera soltanto le finiture del 037 nella prova locale."""
from pathlib import Path
import sys


def lounge_finishes():
    import genera_mappa
    import materiali
    folder=Path(genera_mappa.project_dir()) / "Saved" / "Modelli"
    for surface in ("Velluto","Lana","Botanica","Maiolica","Breccia","Listoni","Noce","Olmo","Satinato","Canapa","Griglia","Panno","Alabastro","Serpentino","Corallo","Lacca","Vetreria","Opalino","Sfoglia","Frutta","Chantilly","Glassa","Bibite","Dispensa"):
        layers=tuple(materiali.texture(folder,f"T_Ristoro{surface}_{key}",key=="Rilievo")
                     for key in ("Tinta","Rilievo","Ruvido"))
        materiali.master(f"M_VoxRistoro{surface}",layers,tiling=True)


if __name__=="__main__":
    import unreal
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    try:
        lounge_finishes()
        unreal.log("genera_ristoro: OK, 24 finiture del ristoro")
    except Exception as error:
        unreal.log_error(f"genera_ristoro: ERRORE {error}")
        raise
    finally:
        if "--esci" in sys.argv:
            unreal.SystemLibrary.quit_editor()
