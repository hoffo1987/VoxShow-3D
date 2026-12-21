"""093 · Inventario e totali prima della costruzione. Una voce alla volta, foto e brief
prima di modellare. Sempre Blender tramite MCP per modelli, varianti e controlli.
Finitura da primo piano per tutte le parti. UE e gioco solo a foyer finito e a richiesta.
"""
import runpy
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'Saved/093'
QA=runpy.run_path(str(HERE/'controllo_setto.py'))


def audit(obj,spans,label):
    return QA['inspect'](obj,spans,label,OUT,1.03,.2/1.03,0,165)


def verify(stats):
    QA['verify'](stats)
    assert stats['sporgenza_cm']<=5.25
    assert stats['attacchi']==58
    assert max(map(abs,stats['limiti_setto_cm'][:2]))<91


def roundtrip(scene):
    return QA['roundtrip'](scene,'SM_VoxShow',OUT,audit,verify)
