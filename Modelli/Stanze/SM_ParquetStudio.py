"""Parquet delle sale, origine di BuildStudio. Quote in centimetri, Y invertito."""
from pathlib import Path
import random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import FINISHES, GOLD, RUBBER, Rack

OAK='MI_RovereStudio'
COATS={**FINISHES,OAK:((1.,1.,1.),.457,0.)}
TOP=.285


def courses():
    # Teste ad almeno 41 cm da quelle del corso precedente. Evita anche il
    # ritorno a H fra corsi alterni e gli spezzoni corti sotto lo zoccolo.
    rng=random.Random(6801)
    last,prior=[],[]
    for row in range(39):
        for _ in range(8000):
            edges=[-437.,-437.+rng.randint(41,210)]
            while 437-edges[-1]>217:
                edges.append(edges[-1]+rng.choice((179,199,199,199,219)))
            if 437-edges[-1]<41:
                continue
            joints=edges[1:]
            if any(abs(a-b)<41 for a in joints for b in last):
                continue
            if any(abs(a-b)<14 for a in joints for b in prior):
                continue
            if row==38 and min(abs(j) for j in joints)<55:
                continue
            edges.append(437.)
            prior,last=last,joints
            yield row,edges
            break
        else:
            raise RuntimeError(f'Corso {row} da riposare')


def plank(m,start,end,near,far,cut=False):
    # Profilo continuo. Un unico guscio con due cartelle di 4 mm e anima da 8.
    # Nei quattro tratti centrali prima si apre il canale, poi esce il maschio.
    rings=[]
    for depth,recess,tongue,bevel in (
        (1.60,0,0,.047),(1.552,0,0,0),(1.2,0,0,0),
        (1.027,0,0,0),(1.003,.064,0,0),(.993,.54,0,0),
        (.957,.54,.408,0),(.908,.54,.465,0),
        (.692,.54,.465,0),(.643,.54,.408,0),
        (.607,.54,0,0),(.597,.064,0,0),(.573,0,0,0),
        (.4,0,0,0),(.096,0,0,0),(.069,0,0,.013),(.014,0,0,.068),(0,0,0,.102)
    ):
        a=start+.013+bevel+(recess if start>-437 and not cut else 0)
        b=end-.013-bevel+(tongue if end<437 and not cut else 0)
        c=near+.013+bevel+(recess if near>-387 and not cut else 0)
        d=far-.013-bevel+(tongue if far<507 and not cut else 0)
        z=TOP-depth
        if cut:
            # Sotto il coprifilo il vano si allarga di 3 cm prima dell'ultimo
            # corso. Le due orecchie del traverso arrivano sotto le spalle.
            lip=56.21-bevel
            step=-389.977+bevel
            rings.append([(a,c,z),(b,c,z),(b,step,z),(lip,step,z),(lip,d,z),
                          (-lip,d,z),(-lip,step,z),(a,step,z)])
        else:
            rings.append([(a,c,z),(b,c,z),(b,d,z),(a,d,z)])
    m.loft(OAK,rings,False)


def grain(data,first,last,sample,start,end,near,far,rng):
    # Tagli indipendenti sull'atlante. Non stirare la fibra sugli spezzoni.
    cx,cy=(start+end)/2,(near+far)/2
    sign=rng.choice((-1,1))
    u0=.5+rng.uniform(-1,1)*(.48-(end-start)/684)
    v0=(sample*240+120+rng.uniform(-2.2,2.2))/4096
    origin=rng.randrange(12)*285+142
    offset=rng.uniform(0,98)
    uv=data.uv_layers.active.data
    sides=8 if near<-390 else 4
    for p in range(first,last):
        face=data.polygons[p]
        layer,side=divmod(p-first,sides)
        cap=p>=last-2
        cross=not cap and side%2==1
        core=not cap and 2<=layer<13
        for loop in face.loop_indices:
            x,y,z=data.vertices[data.loops[loop].vertex_index].co*100
            h=TOP-z
            if core:
                # Legno di testa dell'anima in vista lungo i due fianchi.
                u=(origin+(y-cy)*10 if cross else 49+offset+10*(x-start))/4096
                extra=0 if sides==8 else (near-y,x-end,y-far,start-x)[side]
                v=(3840+186+12*h+24*extra)/4096
            elif cross:
                u=(origin+(y-cy)*10)/4096
                v=(3840+34+19*h)/4096
            else:
                edge=0 if cap else (1 if side==sides//2 else -1)*(h if h<.41 else 1.6-h)
                u=u0+sign*(x-cx)/342
                v=v0+sign*(y-cy+edge)*240/(26*4096)
            uv[loop].uv=(u,v)


def threshold(m):
    # Giunto elastico sotto l'anta. Due angolari ribattuti sotto il legno.
    for sign in (-1,1):
        section=[(.406,-1.725),(2.24,-1.725),(2.24,-1.615),(.789,-1.615),
                 (.756,-1.582),(.756,-.046),(.731,-.012),(.692,0),
                 (.465,0),(.421,-.016),(.406,-.048)]
        m.loft(GOLD,[[(x,-400+sign*y,TOP+z) for y,z in section[::sign]]
                     for x in (-53.34,53.34)],False)
    m.box(RUBBER,(0,-400,TOP-.69),(106.67,.806,1.35),.061,.037,steps=4)


def build(name='SM_ParquetStudio',sections=None):
    rng=random.Random(6802)
    m=Rack()
    mapping=[]
    recent=[]

    def record(label,first):
        if sections is not None:
            sections[label]=range(first,len(m.vertices))

    def board(label,*rect,cut=False):
        first=len(m.vertices)
        start=len(m.faces)
        plank(m,*rect,cut)
        sample=rng.choice([i for i in range(16) if i not in recent[-12:]])
        recent.append(sample)
        mapping.append((start,len(m.faces),sample,*rect))
        record(label,first)

    for row,edges in courses():
        cy=497-row*23
        for n,(a,b) in enumerate(zip(edges,edges[1:])):
            board(f'Corso {row+1:02} · doga {n+1}',a,b,max(-387,cy-11.5),min(507,cy+11.5))
    board('Soglia · traverso',-53.34,53.34,-399.23,-387,cut=True)
    first=len(m.vertices)
    threshold(m)
    record('Soglia · giunto',first)
    m.collision((0,60,.10),(878,898,.18))
    obj=m.coat(name,COATS,34000)
    for args in mapping:
        grain(obj.data,*args,rng)
    for p in range(mapping[-1][1],len(m.faces)):
        for i in obj.data.polygons[p].loop_indices:
            obj.data.uv_layers.active.data[i].uv*=5.3
    return obj


def bake(name,fabric_folder):
    from rovere_studio import textures
    build(name)
    textures(fabric_folder)


if __name__=='__main__':
    export_model(__file__,bake,with_textures=True)
