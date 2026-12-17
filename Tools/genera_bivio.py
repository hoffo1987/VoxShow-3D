"""Visita locale della pianta condivisa. La generazione delle finiture rimane separata da L_Casa."""

import os
from pathlib import Path
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genera_mappa as house  # noqa: E402

LEVEL = "/Game/VoxShow/Mappa/L_Bivio"


def layout(plan):
    return house.build_layout(plan)


def terrazzo():
    """Le mappe hanno la stessa scala e lo stesso seme anche sul banco."""
    import materiali
    import seminato

    folder = Path(house.project_dir()) / "Saved" / "Modelli"
    seminato.generate(folder, size=2048, span=2)
    maps = tuple(materiali.texture(folder, "T_Graniglia_"+k, k=="Rilievo")
                 for k in ("Tinta","Rilievo","Ruvido"))
    materiali.master("M_VoxGraniglia", maps, tiling=True)
    for finish in ("Radica", "Brunito", "Opalina", "Saia", "Verde", "Rosso", "Onice"):
        maps = tuple(materiali.texture(folder, f"T_Foyer{finish}_{k}", k=="Rilievo")
                     for k in ("Tinta","Rilievo","Ruvido"))
        materiali.master(f"M_VoxFoyer{finish}", maps, tiling=True)


def wing_finishes():
    import materiali
    folder = Path(house.project_dir()) / "Saved" / "Modelli"
    for finish in ("Ristoro","Cabina","Feltro","Rovere","Frassino","Maglia","Anodizzato","Lino","Lacca"):
        maps = tuple(materiali.texture(folder,f"T_Ali{finish}_{k}",k=="Rilievo")
                     for k in ("Tinta","Rilievo","Ruvido"))
        materiali.master(f"M_VoxAli{finish}",maps,tiling=True)


def main():
    if "--conti" in sys.argv:
        print(house.summary(layout(house.load_plan())))
        return
    import unreal

    try:
        pieces = layout(house.load_plan())
        if "--solo-livello" not in sys.argv:
            from genera_ristoro import lounge_finishes
            wing_finishes()
            lounge_finishes()
            terrazzo()
        for warning in house._spawn_in_editor(pieces, LEVEL):
            unreal.log_warning(f"genera_bivio: {warning}")
        unreal.log(f"genera_bivio: OK, {LEVEL} salvata, {house.summary(pieces)}")
    except Exception as error:
        unreal.log_error(f"genera_bivio: ERRORE {error}")
        raise
    finally:
        if "--esci" in sys.argv:
            unreal.SystemLibrary.quit_editor()


if __name__ == "__main__":
    main()
