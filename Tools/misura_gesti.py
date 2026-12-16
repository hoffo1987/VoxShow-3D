"""Misura i gesti di 03 nei CSV di VoxGaitProbe con le articolazioni delle mani.

    python Tools/misura_gesti.py prima/acting24/gait.csv [dopo/acting24/gait.csv] [--json]

Angoli in gradi, nel riferimento locale di ciascun osso. L'escursione è la
massima distanza angolare fra due pose della fase. Il riposo è la posa di
riferimento dello scheletro. La flessione del gomito si misura invece tra
braccio e avambraccio, con zero a braccio disteso. Per le dita si sommano le
tre rotazioni con segno attorno a -X locale nello stesso fotogramma. Nel
pollice questa componente descrive solo parte del movimento di opposizione.
"""

import argparse
import csv
import json
import math
from collections import Counter
from itertools import combinations, groupby
from pathlib import Path

from misura_passo import SIDES, angle, relative, rounded


ARMS = ("clavicle", "upperarm", "lowerarm", "hand")
HAIR = ("hair_fringe", "hair_crest", "hair_nape", "hair_side")
FINGERS = ("index", "middle", "ring", "pinky", "thumb")
FACE = ("mouth", "blink", "gaze", "gaze_y", "smile_l", "smile_r", "brow_l", "brow_r",
        "brow_down_r", "wide_l", "wide_r", "cheek_l", "cheek_r")
JOINTS = tuple(f"{bone}_{s}" for s in SIDES for bone in ARMS)
DIGITS = tuple(f"{finger}_0{n}_{s}" for s in SIDES for finger in FINGERS for n in range(1, 4))
ROOT = ("root_x", "root_y", "root_z", "speed", "yaw")


def read_sequence(path):
    fields = (*ROOT, "time", "elbow_l_deg", "elbow_r_deg", *FACE,
              *(b + "_angle_deg" for b in JOINTS), *(b + "_curl_deg" for b in DIGITS))
    frames = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        reader.fieldnames = [name.lower() for name in reader.fieldnames or []]
        # Le riprese precedenti al movimento delle ciocche restano confrontabili.
        if any(channel in reader.fieldnames for channel in HAIR):
            fields += HAIR
        for i, row in enumerate(reader):
            data = {key: float(row[key]) for key in fields}
            if int(row["frame"]) != i or not row["phase"] or not all(map(math.isfinite, data.values())):
                raise ValueError(f"{path}, dati non validi o sequenza interrotta al fotogramma {i}")
            pose, turns, changes = {}, {}, {}
            for bone in JOINTS + DIGITS:
                q = tuple(float(row[f"{bone}_q{a}"]) for a in "xyzw")
                norm = math.hypot(*q)
                if not math.isfinite(norm) or abs(norm - 1) > 0.01:
                    raise ValueError(f"{path}, rotazione non valida in {bone} al fotogramma {i}")
                pose[bone] = tuple(x / norm for x in q)
                if i:
                    turns[bone] = relative(pose[bone], frames[-1]["pose"][bone])
                if i > 1:
                    changes[bone] = angle(relative(turns[bone], frames[-1]["turns"][bone]))
            data.update(phase=row["phase"], pose=pose, turns=turns, changes=changes)
            frames.append(data)

    if len(frames) < 3 or frames[-1]["time"] <= frames[0]["time"]:
        raise ValueError(f"{path}, durata insufficiente")
    dt = (frames[-1]["time"] - frames[0]["time"]) / (len(frames) - 1)
    if any(abs(f["time"] - i * dt) > 0.00001 for i, f in enumerate(frames)):
        raise ValueError(f"{path}, tempi dei fotogrammi non regolari")
    if path.parent.name.lower() == "acting24" and (len(frames) != 288 or abs(dt - 1/24) > 0.00001):
        raise ValueError(f"{path}, acting24 richiede 288 fotogrammi a 24 fps")
    return frames, dt


def span(values):
    values = list(values)
    return [rounded(min(values)), rounded(max(values))]


def peak(events):
    value, frame, bone = max(events, key=lambda e: e[0], default=(None, None, None))
    return {"gradi": rounded(value), "fotogramma": frame, "osso": bone}


def summarize(frames, ids):
    def joint(bone):
        poses = (frames[i]["pose"][bone] for i in ids)
        excursion = max((angle(relative(a, b)) for a, b in combinations(poses, 2)), default=0.0)
        return {
            "escursione_gradi": rounded(excursion),
            "dal_riposo_max": peak((frames[i][bone + "_angle_deg"], i, bone) for i in ids),
            "rotazione_max": peak((angle(frames[i]["turns"][bone]), i, bone) for i in ids if i),
            "scatto_max": peak((frames[i]["changes"][bone], i, bone) for i in ids if i > 1),
        }

    # I cambi di posa a cavallo di due fasi si assegnano alla fase di arrivo.
    result = {
        "fotogrammi": len(ids), "inizio": ids[0], "fine": ids[-1],
        "articolazioni": {bone: joint(bone) for bone in JOINTS},
        "flessione_gomito_gradi": {s: span(frames[i][f"elbow_{s}_deg"] for i in ids) for s in SIDES},
        "falangi_gradi": {b: span(frames[i][b + "_curl_deg"] for i in ids) for b in DIGITS},
        "dita_gradi": {}, "espressioni": {key: span(frames[i][key] for i in ids) for key in FACE},
        "pesi_ciocche": {key: span(frames[i][key] for i in ids) for key in HAIR if key in frames[0]},
    }
    for side in SIDES:
        for finger in FINGERS:
            keys = [f"{finger}_0{n}_{side}_curl_deg" for n in range(1, 4)]
            result["dita_gradi"][f"{finger}_{side}"] = span(sum(frames[i][k] for k in keys) for i in ids)
    for name, bones in (("braccia", JOINTS), ("dita", DIGITS)):
        result[f"scatto_{name}_max"] = peak((frames[i]["changes"][b], i, b)
                                           for i in ids if i > 1 for b in bones)
    return result


def compare(paths):
    runs = [read_sequence(path) for path in paths]
    first, step = runs[0]
    # Mantieni separate le due frenate, le corse e le soste di acting24.
    parts = [(phase, list(ids)) for phase, ids in groupby(range(len(first)), lambda i: first[i]["phase"])]
    counts = Counter(phase for phase, _ in parts)
    seen = Counter()
    groups = {"totale": range(len(first))}
    for phase, ids in parts:
        seen[phase] += 1
        groups[phase if counts[phase] == 1 else f"{phase}_{seen[phase]}"] = ids

    reports = []
    for path, (frames, dt) in zip(paths, runs):
        if abs(dt - step) > 0.00001 or [f["phase"] for f in frames] != [f["phase"] for f in first]:
            raise ValueError("Il confronto richiede stessa frequenza, stessi fotogrammi e stesse fasi")
        if any(abs(a[k] - b[k]) > 0.001 for a, b in zip(first, frames) for k in ROOT):
            raise ValueError("Il confronto richiede la stessa traiettoria, velocità e rotazione dell'attore")
        reports.append({"file": str(path), "fps": rounded(1 / dt),
                        "fasi": {name: summarize(frames, ids) for name, ids in groups.items()}})
    return reports


def display(reports):
    def interval(pair):
        return f"{pair[0]:.1f}..{pair[1]:.1f}"

    def motion(joint):
        return f"{joint['escursione_gradi']:5.1f} {joint['dal_riposo_max']['gradi']:5.1f}"

    def event(data):
        if data["gradi"] is None:
            return "-"
        return f"{data['gradi']:.1f} {data['osso']}@{data['fotogramma']}"

    tags = ("prima", "dopo") if len(reports) == 2 else ("",)
    for tag, report in zip(tags, reports):
        print(f"{tag} {report['file']} ({report['fps']} fps)")
    print("\nGradi. Esc = escursione, max = angolo massimo dal riposo. Intervalli minimo..massimo.")
    print("Fase        Prova   Lato  Polso esc/max   Gomito esc/max   Flessione    Indice        Mignolo")
    for phase in reports[0]["fasi"]:
        for side in SIDES:
            for tag, report in zip(tags, reports):
                info = report["fasi"][phase]
                joints, fingers = info["articolazioni"], info["dita_gradi"]
                print(f"{phase:11} {tag:7} {side:4} {motion(joints['hand_' + side]):>13}"
                      f" {motion(joints['lowerarm_' + side]):>16} {interval(info['flessione_gomito_gradi'][side]):>12}"
                      f" {interval(fingers['index_' + side]):>13} {interval(fingers['pinky_' + side]):>13}")
    print("\nScatto = variazione fra rotazioni successive in gradi, anche intenzionale. Osso@fotogramma.")
    print("Fase        Prova    Braccia                 Dita")
    for phase in reports[0]["fasi"]:
        for tag, report in zip(tags, reports):
            info = report["fasi"][phase]
            print(f"{phase:11} {tag:8} {event(info['scatto_braccia_max']):23} {event(info['scatto_dita_max'])}")
    print("\nEspressioni, minimo..massimo")
    for phase in reports[0]["fasi"]:
        for tag, report in zip(tags, reports):
            values = report["fasi"][phase]["espressioni"]
            print(f"{phase:11} {tag:6} " + " ".join(f"{k}={a:g}..{b:g}" for k, (a, b) in values.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("prima", type=Path)
    parser.add_argument("dopo", type=Path, nargs="?")
    parser.add_argument("--json", action="store_true", help="include anche singole falangi e picchi per articolazione")
    args = parser.parse_args()
    try:
        reports = compare([p for p in (args.prima, args.dopo) if p])
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(reports, indent=2, ensure_ascii=False))
    else:
        display(reports)


if __name__ == "__main__":
    main()
