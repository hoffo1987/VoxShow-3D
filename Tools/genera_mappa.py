"""Costruisce la mappa grezza della casa a partire da Data/pianta.json.

La mappa (/Game/VoxShow/Mappa/L_Casa) non si tocca a mano: si cambia la pianta e si rilancia questo script.
Ogni pezzo generato ha il tag "VoxGenerato"; a ogni giro si tolgono i pezzi vecchi e si rifanno tutti.
Per ora costruisce solo il corridoio, con le aperture verso le stanze, le ante delle porte, le targhette,
le luci e il punto di partenza.

Come si lancia:
- nell'editor: menu File > Execute Python Script, oppure nella console Python  py "<progetto>/Tools/genera_mappa.py";
- senza finestra: Tools/genera_mappa.ps1 (apre l'editor senza grafica, genera, salva e chiude);
- solo i conti, senza Unreal:  python Tools/genera_mappa.py --conti  (stampa i pezzi e controlla la pianta);
  con --pianta <file> si prova un'altra pianta. Le prove della pianta: python Tools/prova_pianta.py
"""

import json
import math
import os
import sys

MAP_PATH = "/Game/VoxShow/Mappa/L_Casa"
TAG = "VoxGenerato"
SIDES = ("left", "right", "start", "end")
ENTRANCES = ("door", "opening")
OPENING_EXTRA_HEIGHT = 40  # un passaggio aperto è un po' più alto di una porta
PLATE_SIZE = 18  # altezza delle lettere della targhetta, in cm

MATERIALS = {
    "floor": "/Engine/EngineMaterials/WorldGridMaterial.WorldGridMaterial",
    "wall": "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial",
    "ceiling": "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial",
    "door": "/Engine/MapTemplates/Materials/BasicAsset03.BasicAsset03",
}


class PlanError(Exception):
    pass


def project_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_plan(path=None):
    path = path or os.path.join(project_dir(), "Data", "pianta.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- i conti, senza Unreal

def _walls(plan):
    """I quattro muri del corridoio: dove stanno e lungo quale asse corrono."""
    t = plan["wall"]["thickness"]
    c = plan["corridor"]
    half = c["width"] / 2
    length = c["length"]
    return {
        # asse "x": il muro corre lungo x, a y fissa; asse "y": corre lungo y, a x fissa.
        "left": {"axis": "x", "fixed": -(half + t / 2), "from": -t, "to": length + t, "inward": 1},
        "right": {"axis": "x", "fixed": half + t / 2, "from": -t, "to": length + t, "inward": -1},
        "start": {"axis": "y", "fixed": -t / 2, "from": -half, "to": half, "inward": 1},
        "end": {"axis": "y", "fixed": length + t / 2, "from": -half, "to": half, "inward": -1},
    }


def _openings(plan):
    """Le aperture di ogni muro, con le stanze a cui portano."""
    door = plan["door"]
    height = plan["wall"]["height"]
    by_side = {s: [] for s in SIDES}
    for room in plan["rooms"]:
        entrance = room.get("entrance", "door")
        width = room.get("width", door["width"])
        if entrance == "door":
            h = door["height"]
        else:
            h = min(height, room.get("height", door["height"] + OPENING_EXTRA_HEIGHT))
        by_side[room["side"]].append({
            "room": room, "lo": room["at"] - width / 2, "hi": room["at"] + width / 2, "height": h,
            "entrance": entrance,
        })
    for side in by_side:
        by_side[side].sort(key=lambda o: o["lo"])
    return by_side


def check_plan(plan):
    """Gli errori della pianta, in italiano. Lista vuota se va bene."""
    errors = []
    for key in ("wall", "door", "corridor", "rooms"):
        if key not in plan:
            errors.append(f"manca «{key}»")
    if errors:
        return errors
    # Il passo delle luci deve essere un numero finito più grande di zero: con 0 o meno il ciclo delle luci non
    # finirebbe mai.
    spacing = plan["corridor"].get("light", {}).get("spacing", 600)
    if isinstance(spacing, bool) or not isinstance(spacing, (int, float)) or not math.isfinite(spacing) or spacing <= 0:
        errors.append(f"corridor.light.spacing deve essere un numero più grande di zero, non {spacing!r}")
    ids = set()
    for room in plan["rooms"]:
        rid = room.get("id", "?")
        if rid in ids:
            errors.append(f"la stanza «{rid}» compare due volte")
        ids.add(rid)
        if room.get("side") not in SIDES:
            errors.append(f"{rid}: side deve essere uno di {', '.join(SIDES)}")
        if room.get("entrance", "door") not in ENTRANCES:
            errors.append(f"{rid}: entrance deve essere door o opening")
        if not isinstance(room.get("at"), (int, float)):
            errors.append(f"{rid}: manca «at»")
    if errors:
        return errors
    walls = _walls(plan)
    t = plan["wall"]["thickness"]
    for side, items in _openings(plan).items():
        wall = walls[side]
        lo_limit = wall["from"] + (t if wall["axis"] == "x" else 0)
        hi_limit = wall["to"] - (t if wall["axis"] == "x" else 0)
        for o in items:
            if o["lo"] < lo_limit or o["hi"] > hi_limit:
                errors.append(f"{o['room']['id']}: l'apertura esce dal muro {side}")
        for a, b in zip(items, items[1:]):
            if b["lo"] < a["hi"]:
                errors.append(f"{a['room']['id']} e {b['room']['id']}: le aperture si sovrappongono sul muro {side}")
    return errors


def _box(name, folder, material, center, size):
    return {"type": "box", "name": name, "folder": folder, "material": material,
            "center": tuple(round(v, 3) for v in center), "size": tuple(round(v, 3) for v in size)}


def _wall_box(wall, lo, hi, z0, z1, t, name):
    mid = (lo + hi) / 2
    if wall["axis"] == "x":
        center, size = (mid, wall["fixed"], (z0 + z1) / 2), (hi - lo, t, z1 - z0)
    else:
        center, size = (wall["fixed"], mid, (z0 + z1) / 2), (t, hi - lo, z1 - z0)
    return _box(name, "Generato/Muri", "wall", center, size)


def build_layout(plan):
    """Tutti i pezzi della mappa, come dati: scatole, ante, targhette, luci, partenza."""
    errors = check_plan(plan)
    if errors:
        raise PlanError("pianta non valida: " + "; ".join(errors))
    t = plan["wall"]["thickness"]
    height = plan["wall"]["height"]
    c = plan["corridor"]
    length, width, half = c["length"], c["width"], c["width"] / 2
    pieces = [
        _box("Pavimento", "Generato/Corridoio", "floor", (length / 2, 0, -5), (length + 2 * t, width + 2 * t, 10)),
        _box("Soffitto", "Generato/Corridoio", "ceiling", (length / 2, 0, height + 5), (length + 2 * t, width + 2 * t, 10)),
    ]
    walls = _walls(plan)
    yaw_inward = {"left": 90, "right": -90, "start": 0, "end": 180}
    for side, items in _openings(plan).items():
        wall = walls[side]
        cursor, n = wall["from"], 0
        for o in items:
            if o["lo"] > cursor:
                n += 1
                pieces.append(_wall_box(wall, cursor, o["lo"], 0, height, t, f"Muro {side} {n}"))
            if o["height"] < height:
                pieces.append(_wall_box(wall, o["lo"], o["hi"], o["height"], height, t,
                                        f"Architrave {o['room']['name']}"))
            cursor = o["hi"]
            room = o["room"]
            at = room["at"]
            if o["entrance"] == "door":
                leaf_w, leaf_h, leaf_t = (o["hi"] - o["lo"]) - 4, o["height"] - 1, 4
                if wall["axis"] == "x":
                    center, size = (at, wall["fixed"], leaf_h / 2 + 0.5), (leaf_w, leaf_t, leaf_h)
                else:
                    center, size = (wall["fixed"], at, leaf_h / 2 + 0.5), (leaf_t, leaf_w, leaf_h)
                leaf = _box(f"Porta {room['name']}", "Generato/Porte", "door", center, size)
                leaf["room"] = room["id"]
                pieces.append(leaf)
            # la targhetta sta sulla faccia del muro verso il corridoio, sopra l'apertura
            face = wall["fixed"] + wall["inward"] * (t / 2 + 1)
            z = o["height"] + PLATE_SIZE + 8
            loc = (at, face, z) if wall["axis"] == "x" else (face, at, z)
            pieces.append({"type": "text", "name": f"Targhetta {room['name']}", "folder": "Generato/Targhette",
                           "text": room["name"], "location": tuple(round(v, 3) for v in loc),
                           "yaw": yaw_inward[side], "size": PLATE_SIZE, "room": room["id"]})
        if cursor < wall["to"]:
            n += 1
            pieces.append(_wall_box(wall, cursor, wall["to"], 0, height, t, f"Muro {side} {n}"))
    light = c.get("light", {})
    spacing = light.get("spacing", 600)
    x, n = spacing / 2, 0
    while x < length:
        n += 1
        pieces.append({"type": "light", "name": f"Luce corridoio {n}", "folder": "Generato/Luci",
                       "location": (round(x, 3), 0, height - 30), "intensity": light.get("intensity", 1200),
                       "radius": light.get("radius", 700), "color": tuple(light.get("color", (255, 205, 160)))})
        x += spacing
    spawn = plan.get("spawn", {"x": length / 2, "y": 0, "yaw": 0})
    pieces.append({"type": "spawn", "name": "Partenza", "folder": "Generato",
                   "location": (spawn["x"], spawn["y"], 100), "yaw": spawn.get("yaw", 0)})
    return pieces


def summary(pieces):
    count = {}
    for p in pieces:
        key = "porte" if p.get("folder") == "Generato/Porte" else {
            "box": "scatole", "text": "targhette", "light": "luci", "spawn": "partenze"}[p["type"]]
        count[key] = count.get(key, 0) + 1
    return ", ".join(f"{v} {k}" for k, v in sorted(count.items()))


# ---------------------------------------------------------------- dentro l'editor

def _spawn_in_editor(pieces):
    import unreal

    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
        if not les.load_level(MAP_PATH):
            raise RuntimeError(f"non riesco ad aprire {MAP_PATH}")
    elif not les.new_level(MAP_PATH, False):
        raise RuntimeError(f"non riesco a creare {MAP_PATH}")

    old = [a for a in eas.get_all_level_actors() if any(str(tag) == TAG for tag in a.tags)]
    if old:
        eas.destroy_actors(old)

    cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    materials = {key: unreal.load_asset(path) for key, path in MATERIALS.items()}
    warnings = []

    def mark(actor, piece):
        actor.set_actor_label(piece["name"])
        actor.set_folder_path(piece["folder"])
        tags = [unreal.Name(TAG)]
        if piece.get("room"):
            tags.append(unreal.Name("Stanza:" + piece["room"]))
        actor.set_editor_property("tags", tags)

    for p in pieces:
        if p["type"] == "box":
            actor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*p["center"]))
            comp = actor.static_mesh_component
            comp.set_static_mesh(cube)
            if materials.get(p["material"]):
                comp.set_material(0, materials[p["material"]])
            actor.set_actor_scale3d(unreal.Vector(*(s / 100 for s in p["size"])))
        elif p["type"] == "text":
            actor = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(*p["location"]),
                                               unreal.Rotator(0, 0, p["yaw"]))
            comp = actor.text_render
            comp.set_text(unreal.Text(p["text"]))
            comp.set_world_size(p["size"])
            comp.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
            # scura: i muri provvisori sono chiari, una scritta chiara non si leggerebbe
            comp.set_text_render_color(unreal.Color(r=40, g=30, b=24, a=255))
        elif p["type"] == "light":
            actor = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*p["location"]))
            comp = actor.point_light_component
            # mobili: la luce la calcola Lumen mentre si gioca, niente luce precalcolata da rifare
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)
            try:
                comp.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
            except Exception as err:  # noqa: BLE001 - un nome di proprietà cambiato non deve fermare la mappa
                warnings.append(f"unità della luce: {err}")
            comp.set_intensity(p["intensity"])
            comp.set_attenuation_radius(p["radius"])
            r, g, b = p["color"]
            comp.set_light_color(unreal.LinearColor(r / 255, g / 255, b / 255, 1.0))
        elif p["type"] == "spawn":
            actor = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(*p["location"]),
                                               unreal.Rotator(0, 0, p["yaw"]))
        else:
            continue
        mark(actor, p)

    if not les.save_current_level():
        raise RuntimeError(f"non riesco a salvare {MAP_PATH}")
    return warnings


def main(argv):
    path = argv[argv.index("--pianta") + 1] if "--pianta" in argv and argv.index("--pianta") + 1 < len(argv) else None
    if "--conti" in argv:
        try:
            pieces = build_layout(load_plan(path))
        except PlanError as err:
            print(f"genera_mappa: ERRORE {err}")
            return 1
        for p in pieces:
            print(p)
        print(f"genera_mappa: pianta valida, {summary(pieces)}")
        return 0

    import unreal

    exit_code = 0
    try:
        # anche la pianta sbagliata finisce nel registro e l'editor si chiude lo stesso (--esci)
        pieces = build_layout(load_plan(path))
        warnings = _spawn_in_editor(pieces)
        for w in warnings:
            unreal.log_warning(f"genera_mappa: {w}")
        unreal.log(f"genera_mappa: OK, {MAP_PATH} salvata: {summary(pieces)}")
    except Exception as err:  # noqa: BLE001 - nell'editor l'errore va nel registro, non in una finestra
        unreal.log_error(f"genera_mappa: ERRORE {err}")
        exit_code = 1
    if "--esci" in argv:
        unreal.SystemLibrary.quit_editor()
    return exit_code


if __name__ == "__main__":
    _code = main(sys.argv[1:])
    if "--conti" in sys.argv:  # nell'editor niente sys.exit: chiuderebbe solo lo script con un errore
        sys.exit(_code)
