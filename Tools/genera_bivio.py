"""Prova 036. Compone due ali della pianta 031 senza riscrivere L_Casa."""

import copy
import os
from pathlib import Path
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genera_mappa as house  # noqa: E402

LEVEL = "/Game/VoxShow/Mappa/L_Bivio"
AXIS = 460
LENGTH = 3700
PORTAL = -418
BACK = -1140
ENTRY = BACK - 250
VESTIBULE = 211
SPAWN = -935
FRONT = 310
OPEN = 260
CLEAR = 266


def wing(plan, sign):
    """I vani, le porte e gli studi restano quelli del generatore comune."""
    side, suffix, end = ("left", "sx", "ristoro") if sign < 0 else ("right", "dx", "proiettore")
    hall = "corridoio_" + suffix
    data = copy.deepcopy(plan)
    data["corridor"].update(id=hall, name="Ala " + suffix, length=LENGTH)
    rooms = {r["id"]: r for r in data["rooms"]}
    bays = [rooms[f"stanza_{i + (1 if sign < 0 else 5)}"] for i in range(4)]
    for i, room in enumerate(bays):
        room.update(side=side, at=500 + i * 900)
    target = rooms[end]
    target.update(side="end", at=0)
    if end == "ristoro":
        target.update(width=280)
    data["rooms"] = bays + [target]
    # Il varco iniziale è a tutta altezza, senza traversa né soglia.
    width = data["corridor"]["width"]
    height = plan["wall"]["height"]
    yield dict(type="door", name="Imbocco " + suffix, folder="Generato/Porte", room=hall, space_a="foyer",
               space_b=hall, label="", has_leaf=False, width=width, height=height, yaw=0, location=(0, AXIS * sign, 0))
    for p in house.build_layout(data):
        if p["type"] == "spawn" or (p["type"] == "light" and "room" not in p):
            continue
        if p["name"].startswith("Muro start "):
            continue
        if p["type"] == "door":
            p["label"] = ""  # la targa in rilievo prende il posto del segnaposto
        key = "center" if "center" in p else "location"
        x, y, z = p[key]
        if p["folder"] == "Generato/Corridoio" or p["name"].startswith(("Muro left ", "Muro right ")):
            # Il bordo iniziale del modulo 031 sporge di un muro. Tagliarlo
            # al filo del setto evita facce sovrapposte al pavimento del bivio.
            dx, dy, dz = p["size"]
            if x - dx / 2 < 0:
                cut = dx / 2 - x
                x += cut / 2
                p["size"] = dx - cut, dy, dz
        p[key] = x, y + sign * AXIS, z
        yield p


def layout(plan):
    t, h, width = plan["wall"]["thickness"], plan["wall"]["height"], plan["corridor"]["width"]
    if (t, h, width, plan["door"]["width"], plan["door"]["height"]) != (20, 320, 360, 110, 220):
        raise house.PlanError("Il raccordo 036 richiede le quote dei vani del 031.")
    outer, inner = AXIS + width / 2, AXIS - width / 2
    pieces = [p for sign in (-1, 1) for p in wing(plan, sign)]

    def box(name, x0, x1, y0, y1, z0=0, z1=h, mat="wall"):
        pieces.append(house._box(name, "Generato/Bivio", mat,
                                ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                                (x1 - x0, y1 - y0, z1 - z0)))

    # Il vestibolo è più raccolto del disimpegno. Le due superfici sono
    # complanari ma disgiunte. Il pavimento cambia a metà del portale.
    for name, a, b, half in (("Ingresso", BACK, PORTAL, FRONT), ("Bivio", PORTAL, 0, outer)):
        box("Pavimento " + name, a, b, -half, half, -10, 0, "floor")
        box("Cielo " + name, a, b, -half, half, h, h + 10, "ceiling")
    # Il portone si apre verso un atrio riparato. I battenti sono mobili
    # nella visita locale. Il volume vocale del foyer si estende fino al vetro.
    box("Pavimento atrio", ENTRY, BACK, -VESTIBULE, VESTIBULE, -10, 0, "floor")
    box("Cielo atrio", ENTRY, BACK, -VESTIBULE, VESTIBULE, h, h + 10, "ceiling")
    box("Fondo atrio", ENTRY-t, ENTRY, -VESTIBULE-t, VESTIBULE+t)
    box("Sopraluce", BACK-t, BACK, -104, 104, 222)
    for sign in (-1, 1):
        box(f"Vetrata atrio {sign}", ENTRY, BACK-t, *sorted((sign*VESTIBULE, sign*(VESTIBULE+t))))
        box(f"Spalla ingresso {sign}", BACK-t, BACK, *sorted((sign*104, sign*FRONT)))
    box("Architrave", PORTAL - t / 2, PORTAL + t / 2, -OPEN, OPEN, CLEAR)
    box("Setto", 0, t, -inner + t, inner - t)
    for s in (-1, 1):
        for name, a, b, lo, hi in (
            ("Fianco ingresso", BACK - t, PORTAL - t / 2, FRONT, FRONT + t),
            ("Spalla portale", PORTAL - t / 2, PORTAL + t / 2, OPEN, outer),
            ("Fianco bivio", PORTAL - t / 2, 0, outer, outer + t),
        ):
            box(f"{name} {s}", a, b, *sorted((s * lo, s * hi)))
    # Il volume segue la cabina e comprende platea, schermo e scala fino al fianco esterno.
    # Il passaggio senza anta cade sulla rampa dove gli occhi raggiungono Z 0.
    booth = next(p for p in pieces if p.get("id") == "proiettore")
    x, y, _ = booth["center"]
    pieces.extend([
        dict(type="room", id="cinema", name="Luogo Cinema", folder="Generato/Luoghi", label="Cinema",
             kind="cinema", reverb="cinema", center=(x-1265, y, -418), size=(3130, 2080, 836)),
        dict(type="door", room="cinema", name="Scala per la platea", folder="Generato/Porte", label="",
             has_leaf=False, width=144, height=220, space_a="proiettore", space_b="cinema", yaw=270,
             location=(x+228, y+24, -110)),
        dict(type="room", id="foyer", name="Luogo Foyer", folder="Generato/Luoghi", label="Foyer",
             kind="foyer", reverb=plan["kinds"]["foyer"]["reverb"], center=(ENTRY / 2, 0, h / 2),
             size=(-ENTRY, outer * 2, h)),
        dict(type="spawn", name="Partenza", folder="Generato", location=(SPAWN, 0, 100), yaw=0)
    ])
    return pieces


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
        house.MAP_PATH = LEVEL
        for warning in house._spawn_in_editor(pieces):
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
