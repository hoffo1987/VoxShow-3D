"""099 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti.
Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e a richiesta.
Portale fra sala e bivio. X orizzontale, D = -Y verso la sala, Z dal pavimento in cm.
"""
import sys
import runpy
from math import acos, asin, atan2, cos, sin, pi, tau
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent))
from comune import Model, export_static
from SM_Accordo import Relief, screw
from rilievi_setto import surface

FRAME=runpy.run_path(str(HERE/'SM_Portone.py'))
slab,reverse,burst=(FRAME[k] for k in ('slab','reverse','burst'))
WOOD,OAK,GOLD,OXIDE,LIGHT='MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Opale'


def bend(side):
    # Campionare esattamente lo spigolo del grezzo, anche se le due luci sono diverse.
    cut=atan2(49,51)
    for i in range(49):
        t=i/24*cut if i<=24 else cut+(i-24)/24*(pi/2-cut)
        yield 211*side,215,side*t


def path(z=0,side=0,end=0):
    left=[(-211,z,-pi/2),*reversed(list(bend(-1)))]
    right=[*bend(1),(211,z,pi/2)]
    if not side:
        return left+right
    middle=(side*end,215,0)
    return left+[middle] if side<0 else [middle]+right


def sweep(a,key,mat,profile,*parents,z=0,side=0,end=0,slots=None):
    """Estrusione a profilo costante. Solo la schiena del massello torna a squadra."""
    rings=[]
    first=len(a.m.faces)
    uv=a.developed
    for x,h,t in path(z,side,end):
        u,v=sin(t),cos(t)
        wall=min(49/max(1e-8,abs(u)),51/max(1e-8,v))
        ring=[]
        distance=(x+211)+(215+46*pi/2)+46*t+(h-215)*(-1 if t>0 else 1)
        for r,d in profile:
            radius=wall if r is None else r
            ring.append((x+radius*u,-d,h+radius*v))
            uv[len(a.m.vertices)+len(ring)-1+len(rings)*len(profile)]=(distance,radius,d)
        rings.append(ring)
    a.m.loft(mat,rings,False)
    n=len(profile)
    for k in range(len(rings)-1):
        for j in range(n):
            slot=(slots or {}).get(j,mat)
            a.m.surface[first+k*n+j]=(slot,False)
    return a.mark(key,*parents)


def strip(a,key,slot,r,w,d,t,b,parent,**opts):
    profile=[(r+q,d+h) for q,h in ((b,0),(w-b,0),(w,b),(w,t-b),(w-b,t),(b,t),(0,t-b),(0,b))]
    return sweep(a,key,slot,profile,parent,**opts)


def body(a):
    # Piani di contatto e gole battute nello spessore dell’imbotte.
    profile=[(38.26,-10.25),(None,-10.25),(None,10.25),(38.26,10.25),
             (38.08,10.16),(38,9.97),(38,8.94),(38.09,8.8),(38.29,8.68),
             (38.29,8.28),(38.14,8.18),(38.04,8.04),(38.04,7.53),(38.15,7.39),
             (38.68,7.11),(38.85,6.85),(38.85,-6.85),(38.68,-7.11),(38.15,-7.39),
             (38.04,-7.53),(38.04,-8.04),(38.14,-8.18),(38.29,-8.28),(38.29,-8.68),
             (38.09,-8.8),(38,-8.94),(38,-9.97),(38.08,-10.16)]
    slots={i:GOLD for i in (9,10,11,12,13,17,18,19,20,21)}
    slots.update({i:OXIDE for i in (7,8,14,16,22,23)})
    sweep(a,'core',WOOD,profile,slots=slots)
    for s in (-1,1):
        # Piastra interna e viti rientrano fra i filetti.
        start=len(a.m.vertices)
        tag=f'cheek.{s}'
        base=slab(a,tag,GOLD,0,9.7,0,.39,12.76,18.86,.87,.13,'core')
        for q in (-1,1):
            for z in (2.12,17.28):
                screw(a,f'{tag}.bolt.{q}.{z}',q*4.74,z,.39,q*z,base,r=.51)
        slab(a,tag+'.line',OXIDE,0,14.86,.39,.455,11.44,.224,.108,.022,base)
        for p in a.m.vertices[start:]:
            p.x,p.y=s*(249.85+p.y),-s*p.x


def baseplate(a,key,side,wood):
    x=side*258.68
    seat=slab(a,key+'.pad',OXIDE,x,10.39,12.43,12.82,18.36,20.78,.57,.17,wood)
    apron=slab(a,key+'.shoe',GOLD,x,9.16,12.82,13.43,17.94,17.84,.77,.209,seat)
    field=slab(a,key+'.field',GOLD,x,9.16,13.43,13.68,16.67,16.57,.51,.092,apron)
    for k in (-1,1):
        for t in (-1,1):
            screw(a,f'{key}.shoe.bolt.{k}.{t}',x+k*6.67,9.16+t*6.39,13.68,k+t*3.4,field,r=.707)
        slab(a,f'{key}.shoe.line.{k}',OXIDE,x,9.16+k*4.96,13.68,13.739,14.81,.171,.071,.02,field)
    slab(a,key+'.cap',GOLD,x,19.41,12.82,14.32,18.04,1.96,.28,.24,seat)
    slab(a,key+'.cap.reveal',OXIDE,x,19.41,14.32,14.4,16.56,.357,.134,.034,key+'.cap')
    # Il ventaglio sul piede riprende la ferramenta del portone.
    for j in range(7):
        t=(j+.5)*pi/7
        pts=[]
        for r,q in ((1.38,-.15),(5.76,-.15),(5.76,.15),(1.38,.15)):
            pts.append((x+r*cos(t+q),6.12+r*sin(t+q)))
        section=surface(pts)
        a.pierced(OXIDE,[(d,section(w)) for d,w in ((13.68,.041),(13.738,0),(13.825,.086))])
        a.mark(f'{key}.sun.{j}',field)
    a.lathe(OXIDE,x,6.12,[(13.68,1.21),(13.76,1.24),(13.83,1.17)],40)
    hub=a.mark(key+'.sun.hub',field)
    screw(a,key+'.sun.pin',x,6.12,13.83,x,hub,r=.822)


def lamp(a,key,wood):
    # Le tre battute proseguono senza interruzione lungo i raggi dell'arco.
    cuts=dict(z=21.53,end=44.6)
    strip(a,key+'.lip',GOLD,38.77,1.59,12.43,.97,.218,wood,z=21.53)
    strip(a,key+'.fillet',OXIDE,40.55,.47,12.43,.33,.083,wood,z=21.53)
    strip(a,key+'.outer',OXIDE,55.31,1.26,12.43,.45,.129,wood,z=21.53)
    strip(a,key+'.outer.line',GOLD,55.59,.70,12.88,.337,.101,key+'.outer',z=21.53)
    for side in (-1,1):
        tag=f'{key}.light.{side}'
        cuts['side']=side
        bed=strip(a,tag+'.bed',OXIDE,41.51,9.42,12.43,.66,.146,wood,**cuts)
        cuts['z'],cuts['end']=22.28,45.21
        for i,r in enumerate((42.21,49.19)):
            strip(a,tag+'.rail.'+str(i),GOLD,r,1.04,13.09,.54,.174,bed,**cuts)
        trim=[(44.61,13.09),(47.86,13.09),(47.86,13.5),(47.78,13.65),
              (47.52,13.83),(47.29,13.91),(45.18,13.91),(44.86,13.81),
              (44.68,13.66),(44.61,13.45)]
        strip_opts=dict(z=25.3,side=side,end=48.24)
        sweep(a,tag+'.opal',LIGHT,trim,bed,**strip_opts)
        # Puntali con bordo dorato e fondo brunito.
        for j,(x,z,w,h) in enumerate(((side*257.235,23.72,4.54,2.85),(side*46.635,261.235,2.82,4.6))):
            seat=slab(a,f'{tag}.end.{j}',GOLD,x,z,13.09,14.29,w,h,.29,.125,bed)
            screw(a,seat+'.bolt',x,z,14.29,j+side*.77,seat,r=.693)
        def clamp(name,x,z,horizontal):
            # Un ponte con due piedini sulla gola. Rimangono 1,3 mm sopra il diffusore.
            def dims(w,h):
                return (h,w) if horizontal else (w,h)
            feet=[]
            for j in (-1,1):
                u,v=dims(2.054*j,0)
                feet.append(slab(a,f'{name}.leg.{j}',OXIDE,x+u,z+v,13.09,14.04,
                                 *dims(.482,.679),.103,.061,bed))
            clip=slab(a,name,OXIDE,x,z,14.04,14.31,*dims(5.154,1.128),.277,.102,*feet)
            slab(a,clip+'.line',GOLD,x,z,14.31,14.433,*dims(4.723,.419),.173,.049,clip)
        for i,z in enumerate((29.7,98.,166.,211.55)):
            clamp(f'{tag}.clasp.{i}',side*257.235,z,False)
        for i,x in enumerate((66,132,198)):
            clamp(f'{tag}.head.{i}',side*x,261.235,True)
        cuts['z'],cuts['end']=21.53,44.6

def frieze(a,key,wood,s):
    tag=f'{key}.frieze.{s}'
    seat=strip(a,tag,WOOD,51.47,3.32,12.43,.57,.124,wood,z=21.53,side=s,end=44.6)
    # I piccoli chiodi lasciano luce al centro del fregio.
    for i,z in enumerate((24.4,49,76,103,130,157,184,211)):
        screw(a,f'{tag}.fix.{i}',s*264.13,z,13,s*z,seat,r=.657)
    for i,x in enumerate((48,80,112,144,176,208)):
        screw(a,f'{tag}.tie.{i}',s*x,268.13,13,x,seat,r=.657)
    for j in range(13):
        t=(j+1)*pi/28
        x=s*(211+53.13*sin(t))
        z=215+53.13*cos(t)
        if j in (0,6,12):
            screw(a,f'{tag}.turn.{j}',x,z,13,s*t,seat,r=.712)
            continue
        first=len(a.m.vertices)
        burst(a,f'{tag}.spark.{j}',0,0,13,1.98 if j%2 else 1.24,1.057,seat)
        for v in a.m.vertices[first:]:
            v.x,v.z=x+v.x*cos(t)+s*v.z*sin(t),z+v.z*cos(t)-s*v.x*sin(t)
    for i,z in enumerate((36.7,62.5,89.5,116.5,143.5,170.5,197.5)):
        for k in (-1,0,1):
            slab(a,f'{tag}.reed.{i}.{k}',GOLD if k==0 else OAK,s*(264.13+.83*k),z,
                 13,13.33,.586,18.42-(3 if k else 0),.274,.115,seat)
    for i,x in enumerate((64,96,128,160,192)):
        for k in (-1,0,1):
            slab(a,f'{tag}.head.{i}.{k}',GOLD if k==0 else OAK,s*x,268.13+.83*k,
                 13,13.33,24.3-(4 if k else 0),.586,.274,.115,seat)


def crown(a,key,wood):
    z=263.13
    # Brevi ali a tre scalini, impronta interamente sul coprifilo.
    quarter=[(8,6.6),(10,4.72),(19.3,4.51),(20.5,3.54),(31.3,3.32),
             (32.6,2.24),(41.65,2.01),(43.58,.24)]
    side=quarter+[(x,-h) for x,h in reversed(quarter)]
    cross=surface([(x,z+h) for x,h in side+[(-x,h) for x,h in reversed(side)]])
    a.pierced(OXIDE,[(d,cross(q)) for d,q in ((12.43,.15),(12.58,0),(12.96,0),(13.14,.185))])
    ground=a.mark(key,wood)
    for s in (-1,1):
        for i,(l,h) in enumerate(((10.22,3.43),(16.4,1.91),(30.36,0))):
            for j in ([1,-1] if h else [0]):
                slab(a,f'{key}.wing.{s}.{i}.{j}',GOLD,s*(7.04+l/2),z+j*h,
                     13.14,13.63,l,.982,.47,.164,ground)
        screw(a,f'{key}.stud.{s}',s*39.54,z,13.14,s*.6,ground,r=.79)
    a.lathe(GOLD,0,z,[(13.14,5.97),(13.24,6.08),(13.54,6.08),(13.66,6.01),
                      (13.7,5.75),(13.843,5.75),(14.01,5.59)],80)
    disc=a.mark(key+'.disc',ground)
    a.lathe(OXIDE,0,z,[(14.01,5.41),(14.08,5.39),(14.15,5.27)],80)
    enamel=a.mark(key+'.face',disc)
    for j in range(8):
        t=(j+.5)*tau/8
        screw(a,f'{key}.pin.{j}',4.69*cos(t),z+4.69*sin(t),14.15,t,enamel,r=.362)
    a.lathe(GOLD,0,z,[(14.15,4.02),(14.26,4.02),(14.31,3.902),(14.26,3.79),(14.15,3.79)],72,True)
    a.mark(key+'.bezel',enamel)
    burst(a,key+'.star',0,z,14.15,3.39,3.42,enamel)


def corner(a,key,s,wing):
    # Il pennacchio appoggia sull'anima e sul risvolto a muro.
    def shape(b):
        # Rifare le intersezioni fra l'arco e i due lati a ogni risalto.
        # Un offset della spezzata farebbe uscire le punte dal bordo.
        r=57.94+b
        right=56.97-b
        top=50.64-b
        start=asin(top/r)
        end=acos(right/r)
        outline=[(s*(211+right),215+top)]
        for j in range(41):
            t=start+(end-start)*j/40
            outline.append((s*(211+r*cos(t)),215+r*sin(t)))
        return [outline[::s]]
    a.pierced(OAK,[(d,shape(u)) for d,u in ((10.25,.148),(10.42,0),(11.49,0),(11.72,.18))])
    plank=a.mark(key,'core',wing)
    a.pierced(GOLD,[(d,shape(u)) for d,u in ((11.72,.52),(11.83,.48),(12.04,.604))])
    lip=a.mark(key+'.lip',plank)
    a.pierced(OXIDE,[(d,shape(u)) for d,u in ((12.04,1.064),(12.16,1.101),(12.32,1.27))])
    bed=a.mark(key+'.dark',lip)
    x,z=264.54,262.27
    for j in range(7):
        t=.446+j*.077
        dx,dz=211+60.6*cos(t)-x,215+60.6*sin(t)-z
        length=(dx**2+dz**2)**.5
        u,v=dx/length,dz/length
        points=[(s*(x+u*r-w*v),z+v*r+w*u) for r,w in
                ((3.48,-.173),(length,-.548),(length,.548),(3.48,.173))]
        frame=surface(points)
        a.pierced(GOLD,[(d,frame(b)) for d,b in ((12.32,.031),(12.437,0),(12.527,.084))])
        a.mark(f'{key}.ray.{j}',bed)
    a.lathe(GOLD,x*s,z,[(12.32,1.41),(12.412,1.48),(12.59,1.432),(12.684,1.303)],40)
    pin=a.mark(key+'.pin',bed)
    screw(a,pin+'.bolt',x*s,z,12.684,-.74*s,pin,r=.814)


def face(a,key):
    # Sul retro del coprifilo la battuta sopra il vano è a 10,25 cm.
    wings=[]
    for s in (-1,1):
        a.m.box(WOOD,(264.11*s,-10.125,132.98),(8.22,.25,265.96))
        wings.append(a.mark(f'{key}.return.{s}','core'))
    wood=sweep(a,key,OAK,[(38.4,10.25),(57.21,10.25),(57.37,10.45),
               (57.37,11.86),(57.29,12.09),(57.06,12.34),(56.83,12.43),
               (38.61,12.43),(38.33,12.32),(38.15,12.08),(38.06,11.85),
               (38.06,10.57),(38.21,10.36)],'core',*wings)
    for side in (-1,1):
        corner(a,f'{key}.corner.{side}',side,wings[side>0])
        baseplate(a,f'{key}.{side}',side,wood)
        frieze(a,key,wood,side)
    lamp(a,key,wood)
    crown(a,key+'.crown',wood)


def transom(a,key):
    """Il supporto della curva sporge 2,5 mm dal muro su entrambe le facce.
    La trabeazione più alta prende tutta la sala, ma fra le due insegne
    del bivio termina prima dei pannelli acustici.
    """
    hall=key=='hall'
    span,ceiling=(620,316.1) if hall else (560,320)
    prefix=key+'.lintel.'
    def board(name,slot,w,z0,z1,d0,d1,*parents):
        a.m.box(slot,(0,-(d0+d1)/2,(z0+z1)/2),(w,d1-d0,z1-z0))
        return a.mark(prefix+name,*parents)
    # Piani di battuta non smussati nelle congiunzioni a squadra.
    bed=board('seat',WOOD,536.74,266,273,10,10.25,'core',key)
    base=board('wall',WOOD,span,273,ceiling,10,12.5,bed)
    cap=board('soffit',WOOD,span,296.95,ceiling,12.5,14.9,base)
    board('light',LIGHT,588 if hall else 550,303.32,304.68,14.9,16,cap)
    board('shadow',OXIDE,591.6 if hall else 552,297,299,14.9,16,cap)
    width=583 if hall else 548
    for i,(z,h) in enumerate(((302.15,.62),(305.85,.62),(ceiling-1.6,.76))):
        slab(a,prefix+f'lip.{i}',GOLD,0,z,14.9,15.46,width,h,.28,.119,cap)
    slab(a,prefix+'roll',WOOD,0,(ceiling+306.95)/2-1.34,
         14.9,15.98,width,ceiling-309.63,1.29,.49,cap)
    # L'intarsio sotto il filo di luce.
    # Sul grande raggio la suddivisione dei piccoli filetti è visibile in macro.
    a.block(GOLD,0,285,12.5,13.18,535.8,22.64,9.24,.249,20)
    apron=a.mark(prefix+'rim',base)
    a.block('MI_Petrolio',0,285,13.18,13.62,534.05,20.89,8.38,.191,20)
    face=a.mark(prefix+'silk',apron)
    # Sole nascente a piombo sulla chiave. I raggi hanno castoni separati.
    origin=277.52
    for j in range(17):
        angle=pi*(j+1)/18
        r=15.78
        pts=[(u*cos(angle+t),origin+u*sin(angle+t))
             for u,t in ((4.6,-.032),(r,-.048),(r,.048),(4.6,.032))]
        shape=surface(pts)
        a.pierced(GOLD,[(d,shape(b)) for d,b in ((13.62,.038),(13.84,0),(14.09,.098))])
        a.mark(prefix+f'ray.{j}',face)
    for i,(r,d,e,mat) in enumerate(((3.85,13.62,14.06,GOLD),(3.22,14.06,14.31,OAK))):
        outline=[(r*cos(t*pi/36),origin+.19*i+r*sin(t*pi/36)) for t in range(37)]
        profile=surface(outline)
        a.pierced(mat,[(y,profile(w)) for y,w in ((d,.042),((d+e)/2,0),(e,.101))])
        hub=a.mark(prefix+f'sun.{i}',face if not i else hub)
    slab(a,prefix+'horizon',GOLD,0,276.75,13.62,14.01,49,.78,.38,.131,face)
    for s in (-1,1):
        end=prefix+f'end.{s}'
        # Tre filetti in ottone a gradini. Gli estremi rastremano verso le spalle.
        for i,(start,stop,height) in enumerate(((20,240,.42),(27,249,.95),(34,240,.42))):
            slab(a,end+f'.line.{i}',GOLD,s*(start+stop)/2,285+(i-1)*3.14,
                 13.62,14.04,stop-start,height,height*.43,min(.115,height*.24),face)
        a.lathe(GOLD,s*256.46,285,[(13.62,4.59),(13.83,4.68),(14.08,4.53)],48)
        pad=a.mark(end+'.pad',face)
        a.lathe(OXIDE,s*256.46,285,[(14.08,3.8),(14.34,3.72),(14.47,3.55)],48)
        ring=a.mark(end+'.ring',pad)
        burst(a,end+'.star',s*256.46,285,14.47,2.96,2.96,ring)
        # I due capitelli terminano sulle testate dei montanti laterali.
        centre,w,count=(289,39.4,9) if hall else (274,10,2)
        capital=slab(a,end+'.capital',OXIDE,s*centre,285,12.5,13.11,w,22.98,1.16,.22,base)
        for i in range(count):
            x=s*(centre+4.09*(i-(count-1)/2))
            flute=slab(a,end+f'.flute.{i}',OAK,x,285,13.11,15.17,3.11,21.08,1.05,.53,capital)
            if i in (0,count-1):
                slab(a,flute+'.bead',GOLD,x,285,15.17,15.56,.74,17.2,.36,.13,flute)


def finish(a,name):
    ob=a.m.finish(name,245000)
    data=ob.data
    uv=data.uv_layers.active.data
    # La fibra segue lo sviluppo della curva. Sul piano interno il secondo
    # asse è la profondità, sul fronte è il raggio. Non spezzare la vena a 45°.
    for p in data.polygons:
        if p.vertices[0] not in a.developed or abs(p.normal.z)>.99999 and p.center.z<.00001:
            continue
        coords=[a.developed[j] for j in p.vertices]
        u,r,d=zip(*coords)
        if max(u)-min(u)<.00001:
            continue
        use_depth=(max(d)-min(d))>(max(r)-min(r))
        for loop,(length,radius,depth) in zip(p.loop_indices,coords):
            uv[loop].uv=(length/100,(depth if use_depth else radius)/100)
    # FBX canonicalizza −0.0. Uniformare il segno anche nel sorgente.
    for loop in uv:
        u,v=loop.uv
        if not u or not v:
            loop.uv=(u or 0.,v or 0.)
    return ob


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    a.developed={}
    body(a)
    face(a,'hall')
    reverse(a.m,lambda:face(a,'fork'))
    transom(a,'hall')
    reverse(a.m,lambda:transom(a,'fork'))
    return finish(a,name)


if __name__=="__main__":
    export_static(__file__,build)
