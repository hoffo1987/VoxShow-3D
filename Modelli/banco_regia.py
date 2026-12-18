"""Finiture in scala del banco della regia. Tutte le quote di progetto sono in cm."""

from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import subprocess

from regia import GAUGE, WOOD, Rack
from terminale import FINISH, HIDE

TOP, CONTROL, FRAME = 'MI_Canaletto', 'MI_Ascolto', 'MI_Acetato'
FINISHES = {
    **FINISH,
    TOP: ((1.,1.,1.),.354,0.),
    CONTROL: ((1.,1.,1.),.364,.317),
    FRAME: ((1.,1.,1.),.211,0.)
}


class Desk(Rack):
    def complete(self,name,limit):
        obj=self.coat(name,FINISHES,limit)
        data=obj.data
        uv=data.uv_layers.active.data
        for face in data.polygons:
            slot=data.materials[face.material_index].name
            if slot not in (TOP,CONTROL,GAUGE,FRAME,WOOD):
                for i in face.loop_indices:
                    uv[i].uv *= 9.5 if slot==HIDE else 6.35
                continue
            cx,cy,cz=face.center*100
            for i in face.loop_indices:
                x,y,z=data.vertices[data.loops[i].vertex_index].co*100
                if slot==TOP:
                    u=.5+(x+.87*(75-z)*(1 if x>0 else -1))/160
                    v=.5+(y+.69*(75-z)*(1 if y>0 else -1))/80
                elif slot==FRAME:
                    u=.5+(x+.68*z)/17
                    v=.41+(y+.36*z)/8
                elif slot==GAUGE:
                    u=.5+(x-(41.68 if cx<45 else 48.38))/7.3728
                    v=1-(333-(z-80.9)*100/.72)/1024
                elif slot==CONTROL:
                    if cy < -25:
                        u=.5+((13.75-y-28.42) if cy>-29.3 else (14.75-y-30.18))/32
                        v=.5+(x-21.42)/16
                    else:
                        u=.5+(x-50)*(1 if cy<-11 else -1)/32
                        v=((11.4 if cy<-11 else 3.8)+z-80.15)/16
                elif cz>75:
                    u=.54+(y+11)/42
                    v=.62+(z-80+.47*(abs(x-50)-14))/24
                elif abs(cx)>61.2 and cz<71:
                    u=.061+z/81
                    v=.5+(y+.74*(abs(x)-64))/73
                    if x<0:
                        u,v=1-u,1-v
                elif cy>20:
                    u=.5+x/134
                    v=.5+(z-58+.54*(y-25))/54
                elif cy<-32:
                    u=.31+(z-65)/51
                    v=.5+(x+41.5+.31*(y+34))/46
                else:
                    u=.5+(x+41.5+.68*(z-65))/54
                    v=.5+(y+12+.4*(z-65))/55
                uv[i].uv=(u,v)
        self.map_looms(data,uv)
        return obj


def generate(folder,part='desk'):
    python=which('python')
    if not python:
        raise RuntimeError("Servono Python con Pillow e NumPy per le finiture del banco")
    with TemporaryDirectory(dir=folder) as temp:
        script=Path(__file__).with_name('finiture_scrivania.py')
        subprocess.run([python,str(script),temp,part],check=True)
        for file in Path(temp).glob('*.png'):
            file.replace(folder/file.name)


def lead(m,slot,points,radius,above=False):
    """Raccordo continuo tra le spine e i passacavi. Contatto con il piano."""
    path=[]
    for i,(b,c) in enumerate(zip(points,points[1:])):
        a=points[max(0,i-1)]
        d=points[min(len(points)-1,i+2)]
        for k in range(6):
            t=k/6
            coords=[]
            for p,q,r,s in zip(a,b,c,d):
                v=q+.5*t*((r-p)+t*((2*p-5*q+4*r-s)+t*(3*q-3*r+s-p)))
                coords.append(min(max(q,r)+.24,max(min(q,r)-.24,v)))
            if above and i<len(points)-3:
                coords[2]=max(coords[2],75+radius)
            path.append((*coords,radius))
    path.append((*points[-1],radius))
    m.tube(slot,path,12)
