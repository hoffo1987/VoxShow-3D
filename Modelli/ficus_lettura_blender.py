"""Accesso al ritratto del ficus 076 nel set condiviso di Blender MCP."""
from pathlib import Path
import runpy

portrait = runpy.run_path(str(Path(__file__).with_name('lettura_botanica.py')),
                          init_globals={'ritratto':'076 · Ficus Burgundy'})
scene,plant,ficus = portrait['scene'],portrait['plant'],portrait['subject']
