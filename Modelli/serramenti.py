"""Attrezzi e campioni per le tre mesh della parete di regia. Tutte le quote in cm."""
from math import sin, cos, tau, pi
from pathlib import Path
from tempfile import TemporaryDirectory
from regia import Rack, FINISHES, STEEL, GOLD, DARK, TEAL, RUBBER, FRONT

OAK, NUT, FELT, BRASS = "MI_Legno","MI_Noce","MI_Tela","MI_Ottone"
FACE, BORDER, STRIPE = "MI_Petrolio","MI_Parete","MI_Ocra"
TAPE, CORD, STITCH = "MI_CimosaSala","MI_FuneSala","MI_PuntoSala"
CUT, LINER = "MI_TestaDoghe","MI_FeltroCosta"
FINISH = {
    **FINISHES, OAK:((.232,.094,.043),.415,0.), NUT:((.146,.059,.029),.386,0.),
    FELT:((.044,.078,.091),.88,0.), BRASS:((.53,.245,.069),.39,.68),
    FACE:((.029,.105,.124),.84,0.), BORDER:((.016,.058,.077),.85,0.),
    STRIPE:((.43,.238,.089),.76,0.), TAPE:((.044,.137,.144),.805,0.),
    CORD:((.071,.102,.107),.73,0.), STITCH:((.73,.421,.172),.69,0.),
    CUT:((.254,.114,.048),.52,0.), LINER:((.026,.036,.038),.925,0.)
}


def finish_maps(folder,model):
    import numpy as np
    from banco_ottico import metal
    from superfici import field,write
    # Scritture atomiche quando i tre esportatori partono insieme.
    with TemporaryDirectory(dir=folder) as temp:
        dest=Path(temp)
        metal(dest)
        x,y,n=field(1024,1024,6400)
        if model!='SM_Listelli':
            # Tela diagonale spezzata a spina, refolo fiammato e torsione del filo.
            a=72*x+.047*n(33,8)+.045*n(101,14)
            b=92*y+.063*n(20,25)+.032*n(12,120)
            cross=np.cos((np.floor(a)*np.sign(np.sin(tau*x*3))-np.floor(b))*pi*.5+.7)
            f=np.cos(tau*a)
            g=np.cos(tau*b)
            grain=n(1007,1009)
            yarn=np.maximum(f*.58+cross*.36,g*.58-cross*.36)
            t=.72+.21*yarn+.051*grain+.047*n(19,122)+.046*n(131,11)
            write(dest,'CimosaSala',(t,t,t),.767*yarn+.13*grain+.083*np.sin(2*tau*(a+b)),
                  .5+.073*grain-.074*yarn)
        if model=='SM_Listelli':
            r=np.sqrt((x+.06)**2+(y-.7)**2)+.004*n(13,13)
            year=tau*(38*r+.62*np.sin(r*13)+.042*n(71,73))
            band=np.maximum(0,np.cos(year))**5
            pore=np.maximum(n(866,861)-1.4+.68*band,0)
            grain=n(1012,1013)
            t=np.maximum(.12,.766-.208*band+.091*np.sin(year)+.052*grain+.054*n(10,11)-.23*pore)
            write(dest,'TestaDoghe',(t,t**1.1,t**1.2),.048*grain-.128*pore-.105*band,
                  .5+.038*grain+.087*band,False)
            # Feltro agugliato, con piccoli ciuffi in direzioni diverse.
            speck=n(994,1009)
            nap=speck*.61+n(88,108)*.39
            for k in range(1,6):
                a=tau*(x*(91+k*9)+y*(58-k*22)+n(26,42))
                nap+=np.maximum(0,np.cos(a))**4*.39*n(44,37)
            t=np.clip(.69+.19*nap,.11,1.)
            write(dest,'FeltroCosta',(t,t,t),.28*nap,.5-.093*nap)
        for path in dest.glob('*.png'):
            path.replace(folder/path.name)


class Joinery(Rack):
    def __init__(self,sections):
        super().__init__()
        self.parts=sections
        self.start=0
        self.charts={}

    def mark(self,label):
        if self.parts is not None:
            self.parts[label]=range(self.start,len(self.vertices))
        self.start=len(self.vertices)

    def grain(self,start,axis,offset,scale=1.):
        for face in range(start,len(self.faces)):
            self.charts[face]=(axis,offset,scale)

    def bolt(self,x,y,z,r,sign=-1,turn=0.,slot=BRASS):
        self.collar(DARK,(x,y+.016*sign,z),(0,1,0),1.25*r,r*.778,.063,24)
        self.tube(slot,[(x,y+sign*r*d,z,r*w) for d,w in
                        ((-.21,.79),(.03,.997),(.129,.941),(.193,.799),(.219,.541))],28)
        self.box(DARK,(x,y+sign*.214*r,z),(1.39*r,.142*r,.065*r),
                 .055*r,.016*r,3,(90,turn,0))

    def done(self,name,limit):
        body=self.coat(name,FINISH,limit)
        data=body.data
        uv=data.uv_layers.active.data
        for f in data.polygons:
            slot=data.materials[f.material_index].name
            side=max(range(3),key=lambda j:abs(f.normal[j]))
            chart=self.charts.get(f.index)
            for loop in f.loop_indices:
                p=data.vertices[data.loops[loop].vertex_index].co
                u,v=((p.y,p.z),(p.x,p.z),(p.x,p.y))[side]
                if slot in (OAK,NUT):
                    axis,shift,scale=chart or (0,0.,1.)
                    if axis!=side:
                        u,v=p[axis],p[3-side-axis]
                    u,v=u/scale+shift,v+.619*shift
                elif slot==CUT:
                    u,v=(p.x+.46)/.92,(p.y+.055)*16
                elif slot in (FELT,LINER):
                    u,v=u/.146,v/.146
                elif slot in (STITCH,TAPE,CORD):
                    u,v=u/.063,v/.063
                elif slot==BRASS:
                    u,v=u*2.7,v*2.7
                elif slot in (FACE,BORDER,STRIPE):
                    continue
                else:
                    u,v=u*5,v*5
                uv[loop].uv=u,v
        return body
