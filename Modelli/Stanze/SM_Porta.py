"""Anta vista dal corridoio (−Y). Il cardine sinistro è a terra, sullo spigolo verso la stanza."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import BOTTOM_GAP, PANEL_DEPTH, door_dimensions, export_static, material, mesh


def build(name):
    _, _, _, width, height = door_dimensions()
    if width < 0.40 or height < 1.20:
        raise ValueError("L'anta è troppo piccola per la maniglia")

    wood = material("MI_Legno")
    metal = material("MI_Metallo")
    panel = ((width / 2, -PANEL_DEPTH / 2, BOTTOM_GAP + height / 2), (width, PANEL_DEPTH, height), 0)
    parts = [panel]

    # Due leve rivolte verso il cardine. La piastra più lunga identifica il lato corridoio.
    x = width - 0.085
    for side, surface in ((-1, -PANEL_DEPTH), (1, 0)):
        plate_height = 0.225 if side == -1 else 0.135
        parts.extend([
            ((x, surface + side * 0.004, 1.0), (0.062, 0.008, plate_height), 1),
            ((x, surface + side * 0.027, 1.035), (0.032, 0.038, 0.032), 1),
            ((x - 0.052, surface + side * 0.057, 1.035), (0.144, 0.022, 0.025), 1),
        ])

    # Tre intarsi sul davanti richiamano le perforazioni della pellicola.
    for offset in (-0.033, 0, 0.033):
        parts.append(((width / 2 + offset, -PANEL_DEPTH - 0.002, height * 0.72), (0.015, 0.004, 0.058), 1))
    mesh(name, parts, [wood, metal], bevel=0.0018)
    # La collisione segue il pannello. La maniglia non aggancia chi passa.
    mesh(f"UCX_{name}_00", [panel])


if __name__ == "__main__":
    export_static(__file__, build)
