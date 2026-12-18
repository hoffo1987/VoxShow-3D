"""Prima biella della postazione. Ruota sul perno fisso e porta il mozzo del gomito."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from braccio import BASE, ELBOW, linkage
from microfonia import export_audio


def build(name):
    return linkage(name, BASE, ELBOW)


if __name__ == "__main__":
    export_audio(__file__, build)
