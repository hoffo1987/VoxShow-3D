"""Prova 036. Compone due ali della pianta 031 senza riscrivere L_Casa."""

import copy
import os
from pathlib import Path
import random
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genera_mappa as house  # noqa: E402

LEVEL = "/Game/VoxShow/Mappa/L_Bivio"
AXIS = 460
LENGTH = 3700
PORTAL = -418
BACK = -1140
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
    box("Fondo ingresso", BACK - t, BACK, -FRONT, FRONT)
    box("Architrave", PORTAL - t / 2, PORTAL + t / 2, -OPEN, OPEN, CLEAR)
    box("Setto", 0, t, -inner + t, inner - t)
    for s in (-1, 1):
        for name, a, b, lo, hi in (
            ("Fianco ingresso", BACK - t, PORTAL - t / 2, FRONT, FRONT + t),
            ("Spalla portale", PORTAL - t / 2, PORTAL + t / 2, OPEN, outer),
            ("Fianco bivio", PORTAL - t / 2, 0, outer, outer + t),
        ):
            box(f"{name} {s}", a, b, *sorted((s * lo, s * hi)))
    # Il 031 costruisce i venti gradini e la platea sotto la cabina all'avvio.
    # Il passaggio senza anta cade sulla rampa dove gli occhi raggiungono Z 0.
    booth = next(p for p in pieces if p.get("id") == "proiettore")
    x, y, _ = booth["center"]
    pieces.extend([
        dict(type="room", id="cinema", name="Luogo Cinema", folder="Generato/Luoghi", label="Cinema",
             kind="cinema", reverb="cinema", center=(x, y, -180), size=(*booth["size"][:2], 360)),
        dict(type="door", room="cinema", name="Scala per la platea", folder="Generato/Porte", label="",
             has_leaf=False, width=144, height=220, space_a="proiettore", space_b="cinema", yaw=270,
             location=(x+228, y+24, -110)),
        dict(type="room", id="foyer", name="Luogo Foyer", folder="Generato/Luoghi", label="Foyer",
             kind="foyer", reverb=plan["kinds"]["foyer"]["reverb"], center=(BACK / 2, 0, h / 2),
             size=(-BACK, outer * 2, h)),
        dict(type="spawn", name="Partenza", folder="Generato", location=(SPAWN, 0, 100), yaw=0)
    ])
    return pieces


def terrazzo():
    """Graniglia raccordabile da un metro. Ogni scaglia è una sezione irregolare."""
    import unreal
    import materiali

    size = 1024
    rng = random.Random(33)
    colors = [(208, 183, 142), (243, 230, 211), (179, 150, 128),
              (129, 116, 105), (203, 198, 185), (246, 239, 218)]
    pixels = bytearray()
    for noise in rng.choices(range(-9, 10), k=size*size):
        pixels.extend((229 + noise, 219 + noise, 200 + noise))
    for _ in range(14500):
        x, y = rng.randrange(size), rng.randrange(size)
        chip = bytes(rng.choice(colors))
        radius = rng.uniform(.7, 4.)
        slope = rng.uniform(-.6, .6)
        aspect = rng.uniform(.38, 1.1)
        for dy in range(-int(radius), int(radius)+1):
            span = (radius**2-dy**2)**.5*aspect
            center = x + dy*slope
            for dx in range(round(center-span), round(center+span)):
                index = 3*((y+dy) % size*size + dx % size)
                pixels[index:index+3] = chip

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))

    rows = b"".join(b"\0"+pixels[i:i+size*3] for i in range(0, len(pixels), size*3))
    folder = Path(house.project_dir()) / "Saved" / "Modelli"
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"T_Graniglia_Tinta.png").write_bytes(
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    tint = materiali.texture(folder, "T_Graniglia_Tinta", False)
    grain = [unreal.load_asset(materiali.ROOT+"/T_Smalto_"+kind) for kind in ("Rilievo", "Ruvido")]
    materiali.master("M_VoxGraniglia", (tint, *grain), tiling=True)


def main():
    if "--conti" in sys.argv:
        print(house.summary(layout(house.load_plan())))
        return
    import unreal

    try:
        pieces = layout(house.load_plan())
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
