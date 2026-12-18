"""Materiali in scala e coordinate di stampa della postazione di montaggio."""

from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import subprocess

from regia import FINISHES, WOOD, Rack

BOARD, CAPS, HIDE, DISPLAY = "MI_Terminale", "MI_Tasti", "MI_CuoioOttanio", "MI_Schermo"
FINISH = {
    **FINISHES,
    BOARD: ((1.,1.,1.),.39,.27),
    CAPS: ((1.,1.,1.),.515,.025),
    HIDE: ((.014,.078,.084),.59,0.)
}


class Terminal(Rack):
    def complete(self,name,limit):
        obj = self.coat(name,FINISH,limit)
        data = obj.data
        uv = data.uv_layers.active.data
        wood,ink,hide,display,keys = [data.materials.find(t) for t in (WOOD,BOARD,HIDE,DISPLAY,CAPS)]
        for face in data.polygons:
            slot = face.material_index
            if slot in (display,keys):
                continue
            if slot not in (ink,wood):
                for i in face.loop_indices:
                    uv[i].uv *= 8 if slot==hide else 5.85
                continue
            cx,cy,cz = face.center
            for i in face.loop_indices:
                x,y,z = data.vertices[data.loops[i].vertex_index].co
                if slot==ink:
                    if cy<0:
                        u,v = .5+x/.64, (z-.1223+.13)/.16
                    elif cz>.15:
                        u,v = .5-x/.64, (z-.194+.076)/.16
                    else:
                        u,v = .5-(x-.135)/.64,(z-.137+.022)/.16
                elif cz<.025:
                    u,v = .5+x/.49,.5+(y+.3+.64*z)/.25
                else:
                    u,v = .5+x/.66,.5+(z-.30+.89*y)/.45
                uv[i].uv = (u,v)
        self.map_looms(data,uv)
        return obj


def generate(folder, part='computer'):
    """Pubblica solo le finiture usate dal singolo FBX, anche in esportazione parallela."""
    from banco_ottico import generate as base
    with TemporaryDirectory(dir=folder) as temp:
        dest=Path(temp)
        base(dest,False)
        if part!='mouse':
            exe=which('python')
            if not exe:
                raise RuntimeError("Servono Python con Pillow e NumPy per le serigrafie")
            subprocess.run([exe,str(Path(__file__).with_name('finiture_pc.py')),str(dest),part],check=True)
        for file in dest.glob('*.png'):
            file.replace(folder/file.name)
