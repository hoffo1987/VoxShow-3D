"""Ferramenta, profili e finiture per il telo manuale dello studio, in cm."""

from math import cos, sin, tau
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import subprocess

from indici_telo import ATLAS, SIZE
from regia import FINISHES as BASE, DARK, FRONT, GOLD, RUBBER, STEEL, TEAL, Rack

FILM = 'MI_Schermo'
PRINT = 'MI_TargaTelo'
BLACK, BAND, THREAD = 'MI_FondoTelo', 'MI_BordoTelo', 'MI_FuneTelo'
FINISHES = {
    **BASE, PRINT: ((1.,1.,1.),.416,.271),
    BLACK: ((.014,.018,.022),.731,0.),
    BAND: ((.005,.007,.009),.842,0.),
    THREAD: ((.086,.072,.054),.68,.083)
}
WALL = 11/1.42


class Projection(Rack):
    def __init__(self):
        super().__init__()
        self.art = {}

    def sign(self,key,x,y,z,w,h,back=False):
        first = len(self.vertices)
        d = .037
        self.box(PRINT,(x,y,z),(w,h,d),min(h*.204,.213),.012,4,FRONT)
        left,top,pw,ph = ATLAS[key]
        for j in range(first,len(self.vertices)):
            a,b,c = self.vertices[j]
            u = .5+(a-x)/w*(-1 if back else 1)
            v = .5-(c-z)/h
            self.art[j] = ((left+1+u*(pw-2))/SIZE[0],1-(top+1+v*(ph-2))/SIZE[1])

    def complete(self,name):
        obj = self.coat(name,FINISHES,268000)
        data = obj.data
        uv = data.uv_layers.active.data
        for face in data.polygons:
            slot = data.materials[face.material_index].name
            if slot == FILM:
                continue
            for i in face.loop_indices:
                idx = data.loops[i].vertex_index
                if slot == PRINT:
                    uv[i].uv = self.art[idx]
                else:
                    uv[i].uv *= 9.1 if slot in (BAND,BLACK) else 22.8 if slot==THREAD else 5.86
        return obj


def generate(folder):
    exe = which('python')
    if not exe:
        raise RuntimeError("Per le targhe dello schermo servono Pillow e NumPy")
    with TemporaryDirectory(dir=folder) as temp:
        script = Path(__file__).with_name('stampa_schermo.py')
        subprocess.run([exe,str(script),temp],check=True)
        for path in Path(temp).glob('*.png'):
            path.replace(folder/path.name)


def front(m,slot,x,y,z,w,h,d,r,roll=.03):
    m.box(slot,(x,y,z),(w,h,d),r,roll,6,FRONT)


def section(m,slot,x0,x1,outline,smooth=False):
    """Estrusione parallela al rullo. La sezione è sul piano YZ."""
    a = len(m.surface)
    area = sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(outline,outline[1:]+outline[:1]))
    rim = outline if area>0 else list(reversed(outline))
    m.loft(slot,[[(x,y,z) for y,z in rim] for x in (min(x0,x1),max(x0,x1))],smooth)
    if smooth:
        for i in (a+len(rim),a+len(rim)+1):
            m.surface[i] = (slot,False)


def screw(m,p,axis,r,slot=STEEL):
    """Testa con cava esagonale, svasatura e rondella scura."""
    def at(t):
        return tuple(v+k*t*r for v,k in zip(p,axis))
    m.collar(RUBBER,at(.027),axis,1.173*r,.751*r,.148*r,24)
    m.tube(slot,[(*at(h),w*r) for h,w in
           ((-.121,.821),(.111,1.),(.241,.984),(.367,.812),(.39,.618))],24)
    m.rod(DARK,at(.355),at(.407),r*.489,6)
    m.rod(RUBBER,at(.4),at(.42),r*.363,6)


def knob(m,side,edge,y,z,r,marks):
    """Ghiera, corona godronata, indice di riferimento e asse incassato."""
    def center(d):
        return ((edge+d*r)*side,y,z)
    a = (side,0,0)
    m.collar(DARK,center(.053),a,r,r*.696,r*.165,48)
    m.collar(GOLD,center(.132),a,r*.961,r*.782,r*.081,48)
    m.collar(TEAL,center(.138),a,r*.8,r*.423,r*.14,48)
    m.collar(STEEL,center(.182),a,r*.451,r*.267,r*.145,40)
    for i in range(marks):
        angle = tau*i/marks
        ca,sa = cos(angle),sin(angle)
        m.rod(GOLD,((edge+.059*r)*side,y+.989*r*ca,z+.989*r*sa),
              ((edge+.147*r)*side,y+.989*r*ca,z+.989*r*sa),r*.041,7)
        if i%2==0:
            s = .497 if i%6==0 else .613
            m.rod(GOLD,((edge+.21*r)*side,y+s*r*ca,z+s*r*sa),
                  ((edge+.21*r)*side,y+.735*r*ca,z+.735*r*sa),r*(.031 if i%6==0 else .018),8)
    screw(m,center(.146),a,r*.286,GOLD)
    m.rod(RUBBER,center(.257),center(.289),r*.117,6)
    m.rod(GOLD,((edge+.171*r)*side,y,z+r*.86),((edge+.193*r)*side,y,z+r*.86),r*.057,18)
