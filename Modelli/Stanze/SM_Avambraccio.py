"""Seconda biella della postazione. Le forcelle lasciano liberi il gomito e la testata."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from braccio import ELBOW, WRIST, linkage
from microfonia import export_audio


def build(name):
    return linkage(name, ELBOW, WRIST)


if __name__ == "__main__":
    export_audio(__file__, build)
