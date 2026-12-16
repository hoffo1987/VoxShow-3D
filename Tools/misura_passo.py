"""Misura il passo di 03 dai CSV di VoxGaitProbe. Richiede solo Python 3.

    python Tools/misura_passo.py prima/gait.csv [dopo/gait.csv] [--json]

Il pavimento della prova è a quota zero. I quattro campioni longitudinali di
ciascuna scarpa seguono i pesi di foot e ball. La profondità è una stima sui
campioni, non la verifica di tutti i vertici. Nelle curve si misura nel mondo.
"""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path


SIDES = ("l", "r")
POINTS = ("rear", "heel", "sole", "toe")
BONES = ("pelvis",) + tuple(f"{bone}_{s}" for bone in ("thigh", "calf", "foot", "ball") for s in SIDES)


def read_sequence(path):
    def vector(name, axes):
        result = tuple(float(row[f"{name}_{a}"]) for a in axes)
        if not all(map(math.isfinite, result)):
            raise ValueError(f"{path}, fotogramma {number}, dato non finito in {name}")
        return result

    frames = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        # FName può mantenere le maiuscole del primo asset caricato.
        reader.fieldnames = [name.lower() for name in reader.fieldnames or []]
        for row in reader:
            number = int(row["frame"])
            time = float(row["time"])
            if number != len(frames) or not math.isfinite(time):
                raise ValueError(f"{path}, sequenza interrotta al fotogramma {number}")
            feet = {s: [vector(f"{p}_{s}", "xyz") for p in POINTS] for s in SIDES}
            pose = {}
            for bone in BONES:
                q = vector(bone, ("qx", "qy", "qz", "qw"))
                norm = math.hypot(*q)
                if abs(norm - 1) > 0.01:
                    raise ValueError(f"{path}, fotogramma {number}, rotazione non valida in {bone}")
                pose[bone] = tuple(x / norm for x in q)
            root = vector("root", "xyz") + (float(row["speed"]), float(row["yaw"]))
            if not all(map(math.isfinite, root)):
                raise ValueError(f"{path}, moto non valido al fotogramma {number}")
            frames.append((row["phase"], time, feet, pose, root))

    if len(frames) < 3 or frames[-1][1] <= frames[0][1]:
        raise ValueError(f"{path}, durata insufficiente")
    step = (frames[-1][1] - frames[0][1]) / (len(frames) - 1)
    if any(abs(f[1] - frames[0][1] - i * step) > 0.0011 for i, f in enumerate(frames)):
        raise ValueError(f"{path}, intervallo variabile fra fotogrammi")
    return frames, step


def relative(q, previous):
    # q * inverso(previous), nello spazio del genitore.
    x, y, z, w = q
    a, b, c, d = previous
    return (x*d - w*a - y*c + z*b, y*d - w*b - z*a + x*c,
            z*d - w*c - x*b + y*a, w*d + x*a + y*b + z*c)


def angle(q):
    # q e -q rappresentano la stessa rotazione.
    return math.degrees(2 * math.atan2(math.hypot(*q[:3]), abs(q[3])))


def contact(before, after, threshold):
    # Un solo punto per piede e intervallo. Confrontare due punti diversi
    # farebbe apparire come scivolamento la normale rullata dal tacco alla punta.
    heights = [max(p[2], q[2]) for p, q in zip(before, after)]
    index = min(range(len(heights)), key=heights.__getitem__)
    return index if heights[index] <= threshold else None


def analyze(frames, step, threshold):
    samples = []
    last = {}
    for i, (phase, _, feet, pose, _) in enumerate(frames):
        depth = max(0.0, -min(p[2] for s in SIDES for p in feet[s]))
        slip = {}
        turns = {}
        changes = {}
        if i:
            _, _, old_feet, old_pose, _ = frames[i-1]
            for side in SIDES:
                a, b = old_feet[side], feet[side]
                index = contact(a, b, threshold)
                if index is not None:
                    slip[side] = (index, math.dist(a[index][:2], b[index][:2]) / step)
            for bone, q in pose.items():
                turn = relative(q, old_pose[bone])
                turns[bone] = angle(turn)
                if i > 1:
                    changes[bone] = angle(relative(turn, last[bone]))
                last[bone] = turn
        samples.append((phase, depth, slip, turns, changes))
    return samples


def rounded(value):
    return round(value, 3) if value is not None else None


def summarize(samples, indices, step):
    depths = [(samples[i][1], i) for i in indices]
    depth, frame = max(depths)
    # I passi fra due fasi sono assegnati alla fase di arrivo.
    speeds = sorted(v for i in indices for _, v in samples[i][2].values())
    result = {
        "fotogrammi": len(indices),
        "intervalli_appoggio": len(speeds),
        "scivolamento_medio_cm_s": rounded(statistics.mean(speeds)) if speeds else None,
        "scivolamento_p95_cm_s": rounded(speeds[math.ceil(0.95 * len(speeds))-1]) if speeds else None,
        "scivolamento_cm": rounded(sum(speeds) * step) if speeds else None,
        "penetrazione_max_cm": rounded(depth),
        "fotogramma_penetrazione": frame if depth > 0 else None,
        "fotogrammi_oltre_1mm": sum(d > 0.1 for d, _ in depths),
    }
    # Il secondo valore quantifica il cambiamento della rotazione da un
    # intervallo al successivo. Comprende anche le accelerazioni intenzionali.
    for field, column in (("rotazione", 3), ("scatto", 4)):
        peak, frame, bone = max(((v, i, b) for i in indices for b, v in samples[i][column].items()),
                                default=(None, None, None))
        result[field + "_max_gradi"] = rounded(peak)
        result["fotogramma_" + field] = frame
        result["osso_" + field] = bone
    return result


def compare(paths, threshold):
    runs = [read_sequence(path) for path in paths]
    frames, step = runs[0]
    groups = {"totale": list(range(len(frames)))}
    for i, frame in enumerate(frames):
        groups.setdefault(frame[0], []).append(i)
    # La vista play ha due rilasci distinti. Un solo valore può nascondere la
    # frenata più debole. I tratti laterali comprendono anche le inversioni.
    stops = groups.get("brake", [])
    if stops:
        starts = [i for i in stops if not i or frames[i-1][0] != "brake"]
        if len(starts) > 1:
            for number, (a, b) in enumerate(zip(starts, starts[1:] + [len(frames)]), 1):
                groups[f"brake_{number}"] = [i for i in stops if a <= i < b]
    if "diagonal" in groups and "reverse" in groups:
        groups["zigzag"] = sorted(groups["diagonal"] + groups["reverse"])
    reports = []
    measurements = []
    for path, (current, dt) in zip(paths, runs):
        if abs(dt - step) > 0.00001 or [f[0] for f in current] != [f[0] for f in frames]:
            raise ValueError("Il confronto richiede stessa frequenza, stessi fotogrammi e stesse fasi")
        if any(math.dist(a[4], b[4]) > .001 for a, b in zip(frames, current)):
            raise ValueError("Il confronto richiede la stessa traiettoria, velocità e rotazione dell'attore")
        samples = analyze(current, dt, threshold)
        measurements.append(samples)
        reports.append({"file": str(path), "fps": rounded(1 / dt), "soglia_cm": threshold,
                        "fasi": {name: summarize(samples, ids, dt) for name, ids in groups.items()}})
    if len(reports) == 2:
        # La correzione può spostare la fase di appoggio. Oltre ai due totali
        # confrontiamo i soli intervalli con lo stesso punto a terra nei due filmati.
        first, second = measurements
        for name, ids in groups.items():
            pairs = [(point[1], second[i][2][side][1])
                     for i in ids for side, point in first[i][2].items()
                     if side in second[i][2] and second[i][2][side][0] == point[0]]
            for index, report in enumerate(reports):
                group = report["fasi"][name]
                group["intervalli_comuni"] = len(pairs)
                group["scivolamento_comune_cm_s"] = rounded(statistics.mean(p[index] for p in pairs)) if pairs else None
    return reports


def display(reports):
    for report in reports:
        print(f"\n{report['file']} ({report['fps']} fps, soglia {report['soglia_cm']} cm)")
        print("Fase          N  Appoggi  cm/s medi    p95   cm tot  Sotto cm  >1mm   Rot °  Scatto °  Frame  Osso")
        for phase, info in report["fasi"].items():
            fields = ("fotogrammi", "intervalli_appoggio", "scivolamento_medio_cm_s", "scivolamento_p95_cm_s",
                      "scivolamento_cm", "penetrazione_max_cm", "fotogrammi_oltre_1mm", "rotazione_max_gradi",
                      "scatto_max_gradi", "fotogramma_scatto")
            cells = []
            for key, width in zip(fields, (4, 8, 10, 7, 8, 10, 6, 8, 10, 7)):
                value = info[key]
                label = "-" if value is None else f"{value:.2f}" if isinstance(value, float) else str(value)
                cells.append(label.rjust(width))
            print(f"{phase:11}" + "".join(cells) + "  " + (info["osso_scatto"] or "-"))
    print("Appoggi = intervalli per piede. Sotto cm = penetrazione massima. Scatto = variazione fra due rotazioni.")
    if len(reports) == 2:
        print("\nSolo appoggi comuni, stesso punto e stesso intervallo. Velocità media in cm/s.")
        print("Fase        Intervalli     Prima      Dopo")
        for phase, info in reports[0]["fasi"].items():
            velocities = [report["fasi"][phase]["scivolamento_comune_cm_s"] for report in reports]
            row = "".join(f"{v:10.2f}" if v is not None else "         -" for v in velocities)
            print(f"{phase:11}{info['intervalli_comuni']:11}{row}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("prima", type=Path)
    parser.add_argument("dopo", type=Path, nargs="?")
    parser.add_argument("--soglia", type=float, default=1.5, help="quota massima di appoggio in cm (1,5)")
    parser.add_argument("--json", action="store_true", help="stampa i dati in formato JSON")
    args = parser.parse_args()
    if not math.isfinite(args.soglia) or args.soglia < 0:
        parser.error("La soglia deve essere un valore finito non negativo")
    try:
        reports = compare([p for p in (args.prima, args.dopo) if p], args.soglia)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(reports, indent=2, ensure_ascii=False))
    else:
        display(reports)


if __name__ == "__main__":
    main()
