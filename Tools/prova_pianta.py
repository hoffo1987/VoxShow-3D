"""Prove della pianta senza Unreal: controlli di genera_mappa.py sulla pianta vera e su piante sbagliate.

Uso:  python Tools/prova_pianta.py
Dice in una riga com'è andata; codice di uscita 0 se passano tutte. Tools/test.ps1 la lancia prima dei test di UE.
"""

import copy
import json
import os
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import genera_mappa as gm  # noqa: E402  (serve il percorso qui sopra)

falliti = []
prove = 0


def prova(nome, ok):
    global prove
    prove += 1
    if not ok:
        falliti.append(nome)


def pianta_con_passo(original, passo):
    plan = copy.deepcopy(original)
    plan["corridor"].setdefault("light", {})["spacing"] = passo
    return plan


def conti(plan):
    """Lancia genera_mappa.py --conti su una pianta scritta in un file: codice di uscita e ultima riga."""
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(plan, f)
    try:
        r = subprocess.run([sys.executable, os.path.join(QUI, "genera_mappa.py"), "--conti", "--pianta", f.name],
                           capture_output=True, text=True, encoding="utf-8", timeout=30,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    finally:
        os.remove(f.name)
    righe = r.stdout.strip().splitlines()
    return r.returncode, righe[-1] if righe else r.stderr.strip()


def wall_complete(plan, pieces, side, windows, *, open_start=False):
    """Muro e vani previsti devono coprire il rettangolo una sola volta, senza buchi né sovrapposizioni."""
    t, height = plan["wall"]["thickness"], plan["wall"]["height"]
    length, half = plan["corridor"]["length"], plan["corridor"]["width"] / 2
    along, fixed, start, end = {
        "left": (0, -half - t / 2, -t, length + t),
        "right": (0, half + t / 2, -t, length + t),
        "start": (1, -t / 2, -half, half),
        "end": (1, length + t / 2, -half, half),
    }[side]
    if open_start and side in ("left", "right"):
        start = 0
    rects = []
    for p in pieces:
        if p["folder"] != "Generato/Muri" or p["center"][1 - along] != fixed or p["size"][1 - along] != t:
            continue
        x, z = p["center"][along], p["center"][2]
        dx, dz = p["size"][along] / 2, p["size"][2] / 2
        rects.append((x - dx, x + dx, z - dz, z + dz))
    for room in plan["rooms"]:
        if room["side"] != side:
            continue
        x = room["at"]
        width = room.get("width", plan["door"]["width"])
        h = plan["door"]["height"]
        if room.get("entrance") == "opening":
            h = min(height, room.get("height", h + 40))
        rects.append((x - width / 2, x + width / 2, 0, h))
        if room["id"] in windows:
            rects.append((x + 82, x + 344, 117, 239))
    area = 0
    for i, (x0, x1, z0, z1) in enumerate(rects):
        if not (start <= x0 < x1 <= end and 0 <= z0 < z1 <= height):
            return False
        if any(x0 < b and a < x1 and z0 < d and c < z1 for a, b, c, d in rects[:i]):
            return False
        area += (x1 - x0) * (z1 - z0)
    return area == (end - start) * height


def check_windows(plan, windows, case):
    pieces = gm.build_layout(plan)
    frames = [p for p in pieces if p["type"] == "window"]
    panes = [p for p in pieces if p.get("material") == "glass"]
    wings = plan["corridor"].get("wings", [])
    axes = {w["id"]: w["y"] for w in wings}
    expected = len(plan["rooms"]) + (3 if wings else 0)
    prova(f"{case}, porte e passaggi", sum(p["type"] == "door" for p in pieces) == expected)
    if wings:
        for wing in wings:
            # Convertire le pareti del livello in coordinate dell'ala per misurare il rettangolo coperto.
            local = gm._corridor_plan(plan, wing)
            walls = []
            for p in pieces:
                if p["folder"] == "Generato/Muri":
                    x, y, z = p["center"]
                    dy = y - wing["y"]
                    if abs(dy) <= plan["corridor"]["width"]/2 + plan["wall"]["thickness"]:
                        walls.append(dict(p, center=(x, dy, z)))
            for side in ("left", "right", "end"):
                prova(f"{case}, continuità {wing['id']} {side}",
                      wall_complete(local, walls, side, windows, open_start=True))
    else:
        for side in gm.SIDES:
            prova(f"{case}, continuità del muro {side}", wall_complete(plan, pieces, side, windows))
    prova(f"{case}, telai", sorted(p["room"] for p in frames) == sorted(windows))
    prova(f"{case}, vetri", sorted(p["room"] for p in panes) == sorted(windows))
    for room in plan["rooms"]:
        rid = room["id"]
        if rid not in windows:
            continue
        left = room["side"] == "left"
        x = room["at"] + 213
        edge = (plan["corridor"]["width"] + plan["wall"]["thickness"]) / 2
        y = axes.get(room.get("wing"), 0) + (-edge if left else edge)
        prova(f"{case}, telaio {rid}", any(p["room"] == rid and p["location"] == (x, y, 117)
                                           and p["yaw"] == (180 if left else 0) for p in frames))
        prova(f"{case}, vetro {rid}", any(p["room"] == rid and p["center"] == (x, y, 178)
                                          and p["size"] == (262, 1.4, 122) for p in panes))


# la pianta vera è valida e ha le luci
vera = gm.load_plan()
prova("la pianta vera è valida", gm.check_plan(vera) == [])
prova("la pianta vera ha le luci", any(p["type"] == "light" for p in gm.build_layout(vera)))

studios = {f"stanza_{i}" for i in range(1, 9)}
check_windows(vera, studios, "pianta vera")
small = copy.deepcopy(vera)
for room in small["rooms"]:
    if room["id"] == "stanza_1":
        room["room_width"] = 680
    if room["id"] == "stanza_5":
        room["width"] = 170
check_windows(small, studios - {"stanza_1", "stanza_5"}, "stanza stretta e porta larga")
# Proviamo anche una campata singola con misure indipendenti dai vincoli del set arredato.
module = gm._corridor_plan(vera, vera["corridor"]["wings"][0])
low = copy.deepcopy(module)
low["wall"]["height"] = 235
check_windows(low, set(), "soffitto basso")

for name, path, value in (
        ("ala inesistente", ("rooms", 0, "wing"), "corridoio"),
        ("stanza ripetuta", ("rooms", 4, "id"), "stanza_1"),
        ("studio in testata", ("rooms", 1, "side"), "end"),
        ("ali sovrapposte", ("corridor", "wings", 0, "y"), 460),
        ("porta fuori sala", ("rooms", 2, "at"), 4300),
        ("studio senza anta", ("rooms", 3, "entrance"), "opening"),
        ("varco senza larghezza", ("rooms", 8, "width"), 0),
        ("coordinata non finita", ("rooms", 0, "at"), float("nan")),
        ("rampa disallineata", ("cinema", "stairs", "offset", 2), -111),
        ("cinema sopra il pavimento", ("cinema", "offset", 2), -410),
        ("partenza sul portone", ("spawn", "x"), -1140)):
    invalid = copy.deepcopy(vera)
    node = invalid
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    prova(name, bool(gm.check_plan(invalid)))

# un passo delle luci sbagliato è un errore della pianta, non un ciclo senza fine
for passo in (0, -1, float("nan"), float("inf"), "600", True, None):
    errori = gm.check_plan(pianta_con_passo(module, passo))
    prova(f"passo {passo!r} rifiutato", any("spacing" in e for e in errori))
for passo in (0, -1):
    codice, riga = conti(pianta_con_passo(module, passo))
    prova(f"--conti con passo {passo} esce con 1", codice == 1)
    prova(f"--conti con passo {passo} dice ERRORE", riga.startswith("genera_mappa: ERRORE") and "spacing" in riga)

# un passo valido diverso cambia il numero delle luci
luci = lambda plan: sum(p["type"] == "light" for p in gm.build_layout(plan))  # noqa: E731
prova("passo 300 dà più luci di 600", luci(pianta_con_passo(module, 300)) > luci(pianta_con_passo(module, 600)))
codice, riga = conti(vera)
prova("--conti con la pianta vera esce con 0", codice == 0 and "pianta valida" in riga)

if falliti:
    print(f"pianta: FALLITE {len(falliti)} su {prove}: " + "; ".join(falliti))
    sys.exit(1)
print(f"pianta: OK, {prove} su {prove}")
