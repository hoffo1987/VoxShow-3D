"""Materiali e proiezioni fisiche della libreria di regia."""

from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import subprocess

from regia import FINISHES as BASE, Rack
from catalogo_archivio import ATLAS, CLOTH, SIZE, TINTS

WALNUT, PRINT, CORK='MI_Canaletto','MI_Catalogo','MI_Sughero'
FINISHES={
    **BASE, WALNUT: ((1.,1.,1.),.354,0.), PRINT: ((1.,1.,1.),.543,.017),
    CORK: ((1.,1.,1.),.758,0.), **{n:(t,.666,0.) for n,t in zip(CLOTH,TINTS)}
}


class Archive(Rack):
    def __init__(self):
        super().__init__()
        self.art={}
        self.grain={}

    def label(self,key,x,y,z,w,h,depth=.038,angle=0,reverse=False):
        first=len(self.vertices)
        self.box(PRINT,(x,y,z),(w,h,depth),min(.135,w*.19,h*.19),
                 min(.014,depth*.335),3,(90,0,180 if reverse else 0))
        left,top,pw,ph=ATLAS[key]
        for j in range(first,len(self.vertices)):
            a,b,c=self.vertices[j]
            u,v=(a-x)/w,(c-z)/h
            if angle:
                u,v=-v,u
            if reverse:
                u=-u
            self.art[j]=((left+1+(.5+u)*(pw-2))/SIZE,1-(top+1+(.5-v)*(ph-2))/SIZE)

    def panel(self,center,size,radius,roll,axis,shift=0,steps=6,rotation=(0,0,0)):
        start=len(self.vertices)
        self.box(WALNUT,center,size,radius,roll,steps,rotation)
        for j in range(start,len(self.vertices)):
            x,y,z=self.vertices[j]
            a,b,c=center
            if axis=='shelf':
                u=.5+x/151
                v=.5+(y+.74*(z-c)+shift)/80
                if int(c/37)%2:
                    u=1-u
            elif axis=='side':
                u=.5+(z-96)/201
                v=.5+(y+.65*(x-a)+shift)/84
                if x<0:
                    u=1-u
            elif axis=='door':
                u=.5+(z-24+.381*(y-b)+shift)/92
                v=.5+(abs(x)-32.5+.49*(y-b))/76
            elif axis=='rail':
                u=.5+(z-96)/201
                v=.48+(abs(x)-67+.847*(y+18)+shift)/52
            else:
                u=.5+(z-96)/202
                v=.5+(x+.83*(y-b)+shift)/146
            assert 0<=u<=1 and 0<=v<=1,(axis,u,v)
            self.grain[j]=(u,v)

    def complete(self,name):
        obj=self.coat(name,FINISHES,490000)
        data=obj.data
        uv=data.uv_layers.active.data
        for face in data.polygons:
            slot=data.materials[face.material_index].name
            for i in face.loop_indices:
                idx=data.loops[i].vertex_index
                if slot==PRINT:
                    uv[i].uv=self.art[idx]
                elif slot==WALNUT:
                    uv[i].uv=self.grain[idx]
                else:
                    uv[i].uv*=8.73 if slot in CLOTH else 12.9 if slot==CORK else 5.86
        return obj


def generate(folder):
    exe=which('python')
    if not exe:
        raise RuntimeError("Per il catalogo dell'archivio servono Python, Pillow e NumPy")
    with TemporaryDirectory(dir=folder) as temp:
        script=Path(__file__).with_name('stampa_archivio.py')
        subprocess.run([exe,str(script),temp],check=True)
        for path in Path(temp).glob('*.png'):
            path.replace(folder/path.name)
