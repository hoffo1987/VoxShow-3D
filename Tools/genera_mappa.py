"""Costruisce la mappa grezza della casa a partire da Data/pianta.json.

La mappa (/Game/VoxShow/Mappa/L_Casa) non si tocca a mano: si cambia la pianta e si rilancia questo script.
Ogni pezzo generato ha il tag "VoxGenerato"; a ogni giro si tolgono i pezzi vecchi e si rifanno tutti.
Costruisce il corridoio con le finestre degli studi, le stanze dietro (pavimento, muri, soffitto, una luce), le porte
(AVoxDoor: anta, targhetta, tre stati), i luoghi (AVoxRoom: dove si sente la voce e con che riverbero), le luci del
corridoio e il punto di partenza.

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
# Anta e telaio di Astra (compito 007), se Tools/modelli.ps1 li ha importati.
DOOR_MODELS = {"leaf_model": "/Game/VoxShow/Modelli/Stanze/SM_Porta",
               "frame_model": "/Game/VoxShow/Modelli/Stanze/SM_Telaio"}
WINDOW_MODEL = "/Game/VoxShow/Modelli/Stanze/SM_Finestra"
FOLD_MODEL = "/Game/VoxShow/Modelli/Stanze/SM_Piega"
WINDOW_GLASS = "/Game/VoxShow/Materiali/M_VoxVetro"
WINDOW_OFFSET, WINDOW_WIDTH = 82, 262
WINDOW_SILL, WINDOW_TOP = 117, 239
TAG = "VoxGenerato"
SIDES = ("left", "right", "start", "end")
ENTRANCES = ("door", "opening")
OPENING_EXTRA_HEIGHT = 40  # un passaggio aperto è un po' più alto di una porta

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


def _kind(plan, room):
    """Le misure e il riverbero di una stanza: quelle del suo tipo, con le sue sopra."""
    base = dict(plan.get("kinds", {}).get(room.get("kind"), {}))
    for key in ("room_width", "depth", "reverb", "light"):
        if key in room:
            base[key] = room[key]
    return base


def _room_box(plan, room):
    """L'interno della stanza dietro l'apertura: (x0, x1, y0, y1), in cm. None se mancano le misure."""
    k = _kind(plan, room)
    w, d = k.get("room_width"), k.get("depth")
    if not isinstance(w, (int, float)) or not isinstance(d, (int, float)) or w <= 0 or d <= 0:
        return None
    t = plan["wall"]["thickness"]
    c = plan["corridor"]
    half, length = c["width"] / 2, c["length"]
    at, side = room["at"], room["side"]
    if side == "left":
        return (at - w / 2, at + w / 2, -(half + t) - d, -(half + t))
    if side == "right":
        return (at - w / 2, at + w / 2, half + t, half + t + d)
    if side == "start":
        return (-t - d, -t, at - w / 2, at + w / 2)
    return (length + t, length + t + d, at - w / 2, at + w / 2)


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
    door = plan["door"]
    boxes = []
    for room in plan["rooms"]:
        box = _room_box(plan, room)
        if box is None:
            errors.append(f"{room['id']}: mancano le misure della stanza (kinds.{room.get('kind')}: room_width e depth)")
            continue
        opening = room.get("width", door["width"])
        if box[1] - box[0] < opening and room["side"] in ("left", "right") or \
                box[3] - box[2] < opening and room["side"] in ("start", "end"):
            errors.append(f"{room['id']}: la stanza è più stretta della sua apertura")
        boxes.append((room["id"], box))
    for i, (ida, a) in enumerate(boxes):
        for idb, b in boxes[i + 1:]:
            if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]:
                errors.append(f"{ida} e {idb}: le stanze si sovrappongono")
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


def _add_window(pieces, plan, wall, opening):
    """Completa il tratto dopo la porta dello studio e restituisce la X da cui riprendere il muro."""
    room = opening["room"]
    start = opening["hi"]
    if room.get("kind") != "dubbing" or room["side"] not in ("left", "right"):
        return start
    lo = room["at"] + WINDOW_OFFSET
    hi = lo + WINDOW_WIDTH
    height, t = plan["wall"]["height"], plan["wall"]["thickness"]
    if start > lo or hi > min(_room_box(plan, room)[1], plan["corridor"]["length"]) or height < WINDOW_TOP:
        return start

    name = room["name"]
    if start < lo:
        pieces.append(_wall_box(wall, start, lo, 0, height, t, f"Spalla finestra {name}"))
    pieces.append(_wall_box(wall, lo, hi, 0, WINDOW_SILL, t, f"Sottofinestra {name}"))
    if height > WINDOW_TOP:
        pieces.append(_wall_box(wall, lo, hi, WINDOW_TOP, height, t, f"Architrave finestra {name}"))
    x, y = (lo + hi) / 2, wall["fixed"]
    glass = _box(f"Vetro {name}", "Generato/Finestre", "glass", (x, y, (WINDOW_SILL + WINDOW_TOP) / 2),
                 (WINDOW_WIDTH, 1.4, WINDOW_TOP - WINDOW_SILL))
    glass["room"] = room["id"]
    pieces.append(glass)
    pieces.append({"type": "window", "name": f"Finestra {name}", "folder": "Generato/Finestre",
                   "room": room["id"], "location": (*glass["center"][:2], WINDOW_SILL),
                   "yaw": 180 if room["side"] == "left" else 0})
    return hi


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
            room = o["room"]
            at = room["at"]
            # La porta (o il passaggio) è un AVoxDoor: anta, targhetta e stato li fa il gioco. L'origine è sul
            # pavimento al centro dell'apertura, a metà del muro; l'asse X guarda dentro la stanza.
            loc = (at, wall["fixed"], 0) if wall["axis"] == "x" else (wall["fixed"], at, 0)
            pieces.append({"type": "door", "name": f"Porta {room['name']}" if o["entrance"] == "door"
                           else f"Passaggio {room['name']}", "folder": "Generato/Porte", "room": room["id"],
                           "location": tuple(round(v, 3) for v in loc), "yaw": (yaw_inward[side] + 180) % 360,
                           "has_leaf": o["entrance"] == "door", "width": o["hi"] - o["lo"], "height": o["height"],
                           # Anta e telaio di Astra sono fatti per il vano della pianta: solo lì (compito 007).
                           "model": o["entrance"] == "door" and o["hi"] - o["lo"] == plan["door"]["width"]
                           and o["height"] == plan["door"]["height"],
                           "label": room["name"], "space_a": c.get("id", "corridoio"), "space_b": room["id"]})
            cursor = _add_window(pieces, plan, wall, o)
        if cursor < wall["to"]:
            n += 1
            pieces.append(_wall_box(wall, cursor, wall["to"], 0, height, t, f"Muro {side} {n}"))
    pieces += _rooms(plan)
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


def _rooms(plan):
    """Le stanze dietro le aperture e i luoghi della voce (corridoio compreso)."""
    t = plan["wall"]["thickness"]
    height = plan["wall"]["height"]
    c = plan["corridor"]
    length, half = c["length"], c["width"] / 2
    pieces = [{"type": "room", "name": f"Luogo {c.get('name', 'Corridoio')}", "folder": "Generato/Luoghi",
               "id": c.get("id", "corridoio"), "label": c.get("name", "Corridoio"), "kind": "corridor",
               "reverb": c.get("reverb", "corridoio"), "center": (length / 2, 0, height / 2),
               "size": (length, c["width"], height)}]
    # Due stanze vicine hanno un muro in comune: i muri sulla stessa linea che si toccano diventano uno solo, così
    # non ci sono due facce una sopra l'altra.
    lines = {}

    def wall_piece(name, x0, x1, y0, y1):
        along_x = (x1 - x0) > (y1 - y0)
        line = ("x", round(y0, 1), round(y1, 1)) if along_x else ("y", round(x0, 1), round(x1, 1))
        lo, hi = (x0, x1) if along_x else (y0, y1)
        for seg in lines.setdefault(line, []):
            if lo <= seg[1] and seg[0] <= hi:
                seg[0], seg[1] = min(seg[0], lo), max(seg[1], hi)
                return
        lines[line].append([lo, hi, name])

    for room in plan["rooms"]:
        x0, x1, y0, y1 = _room_box(plan, room)
        k = _kind(plan, room)
        name = room["name"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        pieces.append(_box(f"Pavimento {name}", "Generato/Stanze", "floor", (cx, cy, -5), (x1 - x0, y1 - y0, 10)))
        pieces.append(_box(f"Soffitto {name}", "Generato/Stanze", "ceiling", (cx, cy, height + 5),
                           (x1 - x0, y1 - y0, 10)))
        side = room["side"]
        # tre muri: quello verso il corridoio è già il muro del corridoio, con l'apertura
        if side in ("left", "right"):
            back = y0 - t if side == "left" else y1
            wall_piece(f"Muro in fondo {name}", x0 - t, x1 + t, back, back + t)
            ya, yb = (y0 - t, y1) if side == "left" else (y0, y1 + t)
            wall_piece(f"Muro {name} 1", x0 - t, x0, ya, yb)
            wall_piece(f"Muro {name} 2", x1, x1 + t, ya, yb)
        else:
            back = x0 - t if side == "start" else x1
            wall_piece(f"Muro in fondo {name}", back, back + t, y0 - t, y1 + t)
            xa, xb = (x0 - t, x1) if side == "start" else (x0, x1 + t)
            wall_piece(f"Muro {name} 1", xa, xb, y0 - t, y0)
            wall_piece(f"Muro {name} 2", xa, xb, y1, y1 + t)
        if side == "start" or side == "end":
            # la testata del corridoio è larga quanto il corridoio: dove la stanza è più larga serve il muro
            face = -t if side == "start" else length
            for lo, hi in ((y0, -half - t), (half + t, y1)):
                if hi > lo:
                    wall_piece(f"Muro {name} verso il corridoio", face, face + t, lo, hi)
        pieces.append({"type": "room", "name": f"Luogo {name}", "folder": "Generato/Luoghi", "id": room["id"],
                       "label": name, "kind": room.get("kind", ""), "reverb": k.get("reverb", ""),
                       "center": (cx, cy, height / 2), "size": (x1 - x0, y1 - y0, height), "room": room["id"]})
        light = c.get("light", {})
        pieces.append({"type": "light", "name": f"Luce {name}", "folder": "Generato/Luci",
                       "location": (round(cx, 3), round(cy, 3), height - 30), "intensity": k.get("light", 800),
                       "radius": max(x1 - x0, y1 - y0), "color": tuple(light.get("color", (255, 205, 160))),
                       "room": room["id"]})
    for (axis, a, b), segments in lines.items():
        for lo, hi, name in segments:
            x0, x1, y0, y1 = (lo, hi, a, b) if axis == "x" else (a, b, lo, hi)
            pieces.append(_box(name, "Generato/Stanze", "wall", ((x0 + x1) / 2, (y0 + y1) / 2, height / 2),
                               (x1 - x0, y1 - y0, height)))
    return pieces


def summary(pieces):
    count = {}
    for p in pieces:
        key = {"box": "scatole", "door": "porte e passaggi", "room": "luoghi", "light": "luci",
               "spawn": "partenze", "window": "finestre"}[p["type"]]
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
    materials["runner"] = materials["floor"]
    for kind, asset in (("floor", "MI_Parquet"), ("runner", "MI_Passatoia"),
                        ("wall", "MI_Fono"), ("ceiling", "MI_Cielo")):
        path = "/Game/VoxShow/Materiali/" + asset
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            materials[kind] = unreal.load_asset(path)
            if not materials[kind]:
                raise RuntimeError(f"materiale illeggibile {path}")
        else:
            warnings.append(f"manca {asset}, finitura provvisoria per {kind}")
    window_model = fold_model = None
    if any(p["type"] == "window" for p in pieces):
        if unreal.EditorAssetLibrary.does_asset_exist(WINDOW_MODEL):
            window_model = unreal.load_asset(WINDOW_MODEL)
        else:
            warnings.append(f"{WINDOW_MODEL} non c'è (Tools/modelli.ps1), finestre senza telaio")
        if unreal.EditorAssetLibrary.does_asset_exist(FOLD_MODEL):
            fold_model = unreal.load_asset(FOLD_MODEL)
        else:
            warnings.append(f"{FOLD_MODEL} non c'è (Tools/modelli.ps1), finestre senza tenda")
        if unreal.EditorAssetLibrary.does_asset_exist(WINDOW_GLASS):
            materials["glass"] = unreal.load_asset(WINDOW_GLASS)
        else:
            warnings.append(f"{WINDOW_GLASS} non c'è, vetri invisibili in gioco con collisione attiva")
    door_models = {}
    for prop, path in DOOR_MODELS.items():
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            door_models[prop] = unreal.load_asset(path)
        else:
            warnings.append(f"{path} non c'è (Tools/modelli.ps1): le porte restano provvisorie")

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
            kind = "runner" if p["material"] == "floor" and p["folder"] == "Generato/Corridoio" else p["material"]
            if materials.get(kind):
                comp.set_material(0, materials[kind])
                if comp.get_material(0) != materials[kind]:
                    raise RuntimeError(f"finitura mancante su {p['name']}")
            actor.set_actor_scale3d(unreal.Vector(*(s / 100 for s in p["size"])))
            if p["material"] == "glass":
                comp.set_cast_shadow(False)
                comp.set_collision_profile_name("BlockAll")
                if not materials.get("glass"):
                    comp.set_hidden_in_game(True)
        elif p["type"] == "window":
            if not window_model:
                continue
            actor = eas.spawn_actor_from_class(unreal.VoxStudioWindow, unreal.Vector(*p["location"]),
                                               unreal.Rotator(0, 0, p["yaw"]))
            actor.set_editor_property("frame_model", window_model)
            if fold_model:
                actor.set_editor_property("fold_model", fold_model)
        elif p["type"] == "door":
            actor = eas.spawn_actor_from_class(unreal.VoxDoor, unreal.Vector(*p["location"]),
                                               unreal.Rotator(0, 0, p["yaw"]))
            actor.set_editor_property("door_id", unreal.Name(p["room"]))
            actor.set_editor_property("space_a", unreal.Name(p["space_a"]))
            actor.set_editor_property("space_b", unreal.Name(p["space_b"]))
            actor.set_editor_property("has_leaf", p["has_leaf"])
            actor.set_editor_property("opening_width", float(p["width"]))
            actor.set_editor_property("opening_height", float(p["height"]))
            actor.set_editor_property("label", p["label"])
            if p.get("model"):
                # set_editor_property rifà la porta (OnConstruction), con il modello.
                for prop, mesh in door_models.items():
                    actor.set_editor_property(prop, mesh)
        elif p["type"] == "room":
            actor = eas.spawn_actor_from_class(unreal.VoxRoom, unreal.Vector(*p["center"]))
            actor.set_editor_property("room_id", unreal.Name(p["id"]))
            actor.set_editor_property("display_name", p["label"])
            actor.set_editor_property("kind", unreal.Name(p["kind"]))
            actor.set_editor_property("reverb", unreal.Name(p["reverb"]))
            actor.set_editor_property("size", unreal.Vector(*p["size"]))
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
