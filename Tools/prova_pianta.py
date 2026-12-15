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


def pianta_con_passo(passo):
    plan = copy.deepcopy(gm.load_plan())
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


# la pianta vera è valida e ha le luci
vera = gm.load_plan()
prova("la pianta vera è valida", gm.check_plan(vera) == [])
prova("la pianta vera ha le luci", any(p["type"] == "light" for p in gm.build_layout(vera)))

# un passo delle luci sbagliato è un errore della pianta, non un ciclo senza fine
for passo in (0, -1, float("nan"), float("inf"), "600", True, None):
    errori = gm.check_plan(pianta_con_passo(passo))
    prova(f"passo {passo!r} rifiutato", any("spacing" in e for e in errori))
for passo in (0, -1):
    codice, riga = conti(pianta_con_passo(passo))
    prova(f"--conti con passo {passo} esce con 1", codice == 1)
    prova(f"--conti con passo {passo} dice ERRORE", riga.startswith("genera_mappa: ERRORE") and "spacing" in riga)

# un passo valido diverso cambia il numero delle luci
luci = lambda plan: sum(p["type"] == "light" for p in gm.build_layout(plan))  # noqa: E731
prova("passo 300 dà più luci di 600", luci(pianta_con_passo(300)) > luci(pianta_con_passo(600)))
codice, riga = conti(vera)
prova("--conti con la pianta vera esce con 0", codice == 0 and "pianta valida" in riga)

if falliti:
    print(f"pianta: FALLITE {len(falliti)} su {prove}: " + "; ".join(falliti))
    sys.exit(1)
print(f"pianta: OK, {prove} su {prove}")
