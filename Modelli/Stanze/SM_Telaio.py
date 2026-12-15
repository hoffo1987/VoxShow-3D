"""Telaio fisso centrato a terra nel vano. L'anta SM_Porta si monta separatamente."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import BOTTOM_GAP, door_dimensions, export_static, material, mesh


def build(name):
    width, height, depth, panel_width, panel_height = door_dimensions()
    # Restano 3,5 mm per lato e 2 mm in alto. Nessuna traversa a pavimento.
    jamb = (width - panel_width) / 2 - 0.0035
    head = height - panel_height - BOTTOM_GAP - 0.002
    post_height = height - head
    parts = [
        ((side * (width - jamb) / 2, 0, post_height / 2), (jamb, depth, post_height), 0)
        for side in (-1, 1)
    ]
    parts.append(((0, 0, height - head / 2), (width, depth, head), 0))
    metal = material("MI_Metallo")
    mesh(name, parts, [metal], bevel=0.001)
    # Un'unica scatola chiuderebbe il passaggio anche ad anta aperta.
    for index, part in enumerate(parts):
        mesh(f"UCX_{name}_{index:02}", [part])


if __name__ == "__main__":
    export_static(__file__, build)
