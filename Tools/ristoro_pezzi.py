"""Catalogo del 041. Un indice deterministico fra l'esportazione da Blender e la partita."""
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Source/VoxShow/Private/Character/VoxLoungeItems.inl"
FBX = ROOT / "Saved/Modelli/fbx"
SOURCES = ROOT / "Modelli/Ristoro"


def catalog():
    rows = ["// Da Tools/ristoro_pezzi.py. Modello, pezzo, nome, materia, kg, base e corsa di estrazione in cm."]
    for path in sorted(SOURCES.glob("SM_*.py")):
        if "from loose import mark" not in path.read_text(encoding="utf-8-sig"):
            continue
        model = path.stem
        pieces = json.loads((FBX / (model+".pieces.json")).read_text(encoding="utf-8"))
        if not pieces:
            raise ValueError(f"{model}: nessun elemento separato")
        for i, p in enumerate(pieces, 1):
            if p["nome"] != f"{model}_P{i:03}" or p["collisioni"] < 1:
                raise ValueError(f"{model}: verificare {p['nome']}")
            args = [json.dumps(s, ensure_ascii=False) for s in (model, p["nome"], p["label"])]
            args += [p["matter"], str(float(p["kg"]))+"f"]
            args += [str(round(c, 3)) for c in p["base"] + p["pull"]]
            rows.append("VOX_ITEM(" + ", ".join(args) + ")")
        print(f"{model}: {len(pieces)}")
    if len(rows) < 2:
        raise ValueError("Catalogo vuoto")
    return "\n".join(rows)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scrivi", action="store_true", help="Aggiorna il catalogo dopo una modifica in Blender")
    args = parser.parse_args()
    text = catalog()
    if args.scrivi:
        OUT.write_text(text, encoding="utf-8")
    elif text != OUT.read_text(encoding="utf-8"):
        raise ValueError("Rifare il catalogo con --scrivi e ricompilare il gioco")
    print(f"Ristoro: {text.count('VOX_ITEM(')} pezzi")
