"""100 · Prima inventario numerato e totali. Una voce per sessione. Fotografie e brief
prima di modellare. Sempre Blender tramite MCP, anche per le varianti. Ogni parte
da primo piano. Unreal e partita soltanto a foyer finito e su richiesta esplicita.
Quinte del foyer. Origine del seminato. I singoli moduli si disegnano in X e Z
con D = -Y verso l’osservatore, prima di posarli sul piano della parete o del soffitto.
"""
import sys
from pathlib import Path
from math import cos,sin,pi,tau
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE))
from comune import Model, export_static
from SM_Accordo import Relief, screw, rounded, turn

BRASS,WALNUT,OAK='MI_Ottone','MI_Noce','MI_Legno'
DARK,GLOW,FELT='MI_Metallo','MI_Opale','MI_Tela'


def slab(a,name,slot,x,z,base,face,w,h,r,b,*links,n=3):
    a.block(slot,x,z,base,face,w,h,r,b,n)
    return a.mark(name,*links)


def mount(a,key,x,z,seat,base):
    """Testa leggermente bombata affiorante dalla sede tornita."""
    a.lathe(BRASS,x,z,[(base,1.05),(base+.058,1.121),(base+.181,1.083),
                         (base+.212,.96),(base+.212,.756),(base,.756)],24,True)
    a.mark(key+'.rose',seat)
    screw(a,key,x,z,base,x+z,seat,r=.656)


def sconce(a,key,board):
    """Due mensole sul dorso. La presa di ciascuna arriva al piano fresato del manicotto."""
    spine=slab(a,key+'.spine',WALNUT,0,0,1.46,4.12,9.98,143,3.54,.456,board,n=8)
    base=slab(a,key+'.brass',BRASS,0,0,4.12,4.78,8.48,136.72,4.17,.249,spine,n=8)
    plate=slab(a,key+'.plate',DARK,0,0,4.78,5.08,7.36,135.6,3.604,.117,base,n=8)
    def shaft(k,slot,profile,*parents,ribs=False,mill=False):
        loops=[]
        for z,r in sorted(profile):
            row=[]
            for j in range(96 if ribs else 48):
                t=tau*j/(96 if ribs else 48)
                radius=r*(.974+.026*cos(t*12)) if ribs else r
                y=-10.64+radius*sin(t)
                row.append((radius*cos(t),min(y,-8.05) if mill else y,z))
            loops.append(row)
        a.m.loft(slot,loops)
        return a.mark(k,*parents)
    glass=shaft(key+'.opal',GLOW,[(-49.6,2.52),(-49.46,2.69),(-49.26,2.76),
                (49.26,2.76),(49.46,2.69),(49.6,2.52)],ribs=True)
    for s in (-1,1):
        k=key+'.'+str(s)
        mount(a,k+'.bolt',0,s*64.23,plate,5.08)
        a.lathe(BRASS,0,s*55.42,[(5.08,3.31),(5.21,3.41),(5.47,3.41),
                   (5.66,3.27),(5.72,3.17),(5.78,2.85),(6.06,2.63)],48)
        pad=a.mark(k+'.pad',plate)
        arm=slab(a,k+'.bracket',BRASS,0,s*55.42,6.06,8.05,2.24,3.62,.42,.156,pad)
        parent=glass
        for i,(slot,steps) in enumerate((
                (BRASS,[(49.6,2.83),(49.74,2.99),(50.84,2.99),(51.01,2.86),(51.17,2.53)]),
                (DARK,[(51.17,2.53),(51.31,2.61),(51.69,2.61),(51.76,2.5)]),
                (BRASS,[(51.76,2.52),(51.94,2.63),(52.36,2.63),(52.61,2.91),
                        (58.37,2.91),(58.72,2.58),(58.9,2.41)]),
                (DARK,[(58.9,2.41),(59.02,2.52),(59.42,2.52),(59.57,2.38)]),
                (BRASS,[(59.57,2.39),(59.78,2.46),(60.55,2.46),(60.71,2.28),
                        (60.79,1.81),(61.15,1.76),(61.32,1.43),(61.45,.42)]))):
            parent=shaft(f'{k}.part.{i}',slot,[(s*z,r) for z,r in steps],
                         parent,*([arm] if i==2 else []),mill=i==2)
        for t in (-1,1):
            slab(a,k+'.pin.'+str(t),BRASS,t*2.85,s*27,5.08,5.25,.25,47,.116,.058,plate)


def wall(a,key,x,y,nx,ny,z,length,h,count,phase,clamped=False):
    """Le lame variano sia in profondità sia in larghezza. Due nastri sul dorso
    tengono il feltro staccato dai giunti fra i pannelli esistenti."""
    start=len(a.m.vertices)
    tags=[]
    for i in (-1,1):
        u=(length*(.26 if key.startswith("portal") else .32)*i if not clamped else ((i*7-8)*(-ny if ny else nx)*(1 if y>0 else -1)))
        tags.append(slab(a,f'{key}.wall.{i}',DARK,u,0,0,.68,4.14,h-6,.58,.092))
    bed=slab(a,key+'.felt',FELT,0,0,.68,1.46,length,h,.72,.127,*tags)
    for i in (-1,1):
        k=key+'.edge.'+str(i)
        cap=slab(a,k,WALNUT,0,i*(h*.5-2.54),1.46,5.19,length-.48,4.44,.68,.216,bed)
        lip=slab(a,k+'.lip',BRASS,0,i*(h*.5-2.54),5.19,5.53,
                 length-1.42,2.571,.87,.104,cap)
        for s in (-1,1):
            screw(a,f'{k}.bolt.{s}',s*(length*.5-2.73),i*(h*.5-2.54),
                  5.53,z+s+i,lip,r=.798)
    lamp=key.startswith('lamp')
    for i in range(count):
        if lamp and i==3:
            continue
        if lamp:
            u=(i-3)*5.42+(2.2 if i>3 else -2.2)
            step=5.42
        else:
            step=(length-.56)/count
            u=(i-(count-1)*.5)*step
        wave=.5+.5*cos(phase+i*.68)
        extent=3.76+2.67*wave-(.75 if key.startswith("door") else 0)
        w=step*(.689+.115*wave)
        slot=OAK if (i+phase)%5<1.6 else WALNUT
        shaft=slab(a,f'{key}.slat.{i}',slot,u,0,1.46,extent,w,h-10.14,.781,.336,bed)
        if wave>.846:
            rail=slab(a,shaft+'.tape',BRASS,u,0,extent,extent+.267,1.28,h-11.65,.532,.108,shaft)
            slab(a,shaft+'.line',DARK,u,0,extent+.267,extent+.373,.214,h-22,.101,.039,rail)
            for s in (-1,1):
                screw(a,f'{shaft}.pin.{s}',u,s*(h*.5-8),extent+.267,u+s,rail,r=.432)
    if lamp:
        sconce(a,key+'.light',bed)
    for p in a.m.vertices[start:]:
        u,v,w=p
        p.xyz=x-ny*u-nx*v,y+nx*u-ny*v,z+w


def ceiling(a,first,x,y,z):
    for p in a.m.vertices[first:]:
        u,v,w=p
        p.xyz=x+u,y-w,z+v


def raft(a,key,x,y,n,sign):
    """Quattro perni con spallamento prendono sul rivestimento a 316,1 cm."""
    start=len(a.m.vertices)
    depth=3.1 if sign*(1-2*n)>0 else 6.1
    studs=[]
    for i in (-1,1):
        for j in (-1,1):
            u,v=i*110,j*39
            tag=f'{key}.ceiling.{i}.{j}'
            a.lathe(DARK,u,v,[(0,5.4),(.126,5.59),(.58,5.59),(.733,5.37),(.84,4.91)],32)
            plate=a.mark(tag)
            a.lathe(BRASS,u,v,[(.84,3.7),(.947,3.853),(1.2,3.815),(1.37,2.77),
                                 (depth-.67,2.77),(depth-.51,3.77),(depth-.16,3.82),(depth,3.64)],32)
            studs.append(a.mark(tag+'.stud',plate))
    board=slab(a,key+'.base',WALNUT,0,0,depth,depth+5,310,132,36,.86,*studs,n=12)
    rim=slab(a,key+'.brass',BRASS,0,0,depth+5,depth+5.88,307.6,129.6,34.8,.29,board,n=12)
    back=slab(a,key+'.lip',DARK,0,0,depth+5.88,depth+6.85,305.8,127.8,33.9,.26,rim,n=12)
    d=depth+8.76
    mat=slab(a,key+'.felt',FELT,0,0,depth+6.85,d,303.7,125.7,32.85,.32,back,n=12)
    for j in range(23):
        wave=.5+.5*sin(4*pi*(23*n+j)/45+sign*.85)
        w,h=4.53,43+41*wave
        u,v=(j-11)*12,sign*(5-8*wave)
        slat=slab(a,f'{key}.reed.{j}',OAK if j%5 else WALNUT,u,v,d,d+3.16,
                   w,h,2.176,.478,mat,n=5)
        if not j%5:
            slab(a,slat+'.filet',BRASS,u,v,d+3.16,d+3.393,.694,h-8,.32,.101,slat)
        for s in (-1,1):
            a.lathe(BRASS,u,v+s*(h/2-2.38),[(d+3.16,.764),(d+3.27,.813),
                  (d+3.39,.77),(d+3.48,.49),(d+3.51,.223)],16)
            a.mark(f'{slat}.button.{s}',slat)
    for k in (-1,1):
        tag=key+'.track.'+str(k)
        v=k*54.
        track=slab(a,tag,BRASS,0,v,d,d+.89,236.,4.32,2.122,.224,mat,n=7)
        if k==sign:
            seat=slab(a,tag+'.seat',DARK,0,v,d+.89,d+1.23,222,2.83,1.39,.117,track,n=5)
            slab(a,tag+'.opal',GLOW,0,v,d+1.23,d+2.12,219,2.15,1.06,.39,seat,n=8)
        else:
            slab(a,tag+'.line',WALNUT,0,v,d+.89,d+1.39,222,2.43,1.18,.182,track,n=6)
        for i in (-1,1):
            mount(a,f'{tag}.fix.{i}',114*i,v,track,d+.89)
    ceiling(a,start,x,y,316.1)

def roundel(a):
    """Due vetri a coste concentriche. I fissaggi rimangono sulla spalla piana."""
    start=len(a.m.vertices)
    def step(name,slot,profile,parent=None,ribs=0):
        if ribs:
            rings=[]
            for d,r,q in profile:
                ring=[]
                for j in range(12*ribs):
                    t=tau*j/(12*ribs)
                    radius=r-q*(.5+.5*cos(ribs*t))**2
                    ring.append((radius*cos(t),-d,radius*sin(t)))
                rings.append(ring)
            a.m.loft(slot,rings)
        else:
            a.lathe(slot,0,0,profile,128)
        return a.mark('rose.'+name,*([parent] if parent else []))
    pad=step('ceiling',DARK,[(0,57.43),(.23,57.86),(.58,58),(2.71,58),(3.38,57.77),(3.82,57.11)])
    outer=step('wood',WALNUT,[(3.82,54.64),(4.25,54.95),(5.27,54.95),
                               (5.66,54.65),(6.09,53.42),(6.65,53.02),(7.22,52.74)],pad)
    trim=step('rim',BRASS,[(7.22,52.33),(7.45,52.52),(8.27,52.49),(8.51,52.12)],outer)
    shell=step('shade',GLOW,[(8.51,51.45,0),(8.76,51.55,.18),(9.29,51.37,.46),
               (10.02,50.48,.76),(10.73,48.26,.68),(10.99,46.94,.39),(11.1,46.02,0)],trim,32)
    rail=step('bezel',BRASS,[(11.1,45.75),(11.25,45.98),(12.47,45.93),(12.88,45.67),
                           (13.19,45.04),(13.28,44.78)],shell)
    dial=step('dial',DARK,[(13.28,43.56),(13.55,43.6),(14.03,43.28),(14.23,42.69)],rail)
    for r in (32,40):
        a.lathe(BRASS,0,0,[(14.23,r+.32),(14.39,r+.32),(14.58,r+.196),
                           (14.62,r),(14.58,r-.196),(14.39,r-.32),(14.23,r-.32)],128,True)
        a.mark('rose.ring.'+str(r),dial)
    for i in range(12):
        t=tau*i/12
        if not i%2:
            screw(a,f'rose.bolt.{i}',56.02*cos(t),56.02*sin(t),3.82,t+.53,pad,r=.85)
        mount(a,f'rose.socket.{i}',36*cos(t),36*sin(t),dial,14.23)
        for k in range(1,5):
            phi=t+tau*k/60
            loops=[[(u,-d,v) for u,v in turn(rounded(4.05 if k in (2,3) else 2.71,.69,.32,3),
                     36*cos(phi),36*sin(phi),phi)] for d in (14.23,14.55)]
            a.m.loft(BRASS,loops)
            a.mark(f'rose.tick.{i}.{k}',dial)
    lantern=step('opal',GLOW,[(14.23,30.77,0),(14.52,30.97,.23),(15.26,30.13,.6),
                      (15.98,27.53,.81),(16.72,22.69,.55),(17.16,18.75,.22),(17.28,16.98,0)],dial,24)
    hub=step('core',WALNUT,[(17.28,16.28),(17.56,16.46),(18.07,16.38),(18.55,15.87),
                           (18.92,12.41),(19.09,11.38)],lantern)
    cap=step('button',BRASS,[(19.09,10.96),(19.41,11.06),(20.02,11.06),(20.18,10.76)],hub)
    face=step('face',DARK,[(20.18,9.96),(20.48,9.78),(20.56,9.59)],cap)
    loops=[]
    for d,r in ((20.56,8.85),(20.75,8.98),(21.12,8.02),(21.4,6.26)):
        loops.append([(r*cos(t)**3,-d,r*sin(t)**3) for t in (tau*i/48 for i in range(48))])
    a.m.loft(BRASS,loops)
    a.mark('rose.star',face)
    ceiling(a,start,574,0,320)


def build(name,record=None):
    a=Relief(record)
    a.m=Model()
    for s in (-1,1):
        # Coordinate Blender in cm, asse Y invertito rispetto alla pianta del gioco.
        wall(a,f'foyer.{s}',-297,310*s,0,-s,158,103,286,16,1.8-s)
        wall(a,f'portal.{s}',305,310*s,0,-s,158,88,286,13,4.1-s)
        wall(a,f'glass.{s}',-487,211*s,0,-s,162.6,210,292,21,2.4-s)
        wall(a,f'door.{s}',-356,240*s,1,0,155.5,126,281,17,1.45-s)
        wall(a,f'lamp.{s}',101+s*130,310,0,-1,177,44,154,7,3.8+s)
        wall(a,f'mark.{s}',784,255.5*s,-1,0,157,40,285,8,3.1-s,True)
        for k in (-1,1):
            wall(a,f'sign.{s}.{k}',376,455*s+k*149,1,0,157,49.2,287,9,4.8-s-k)
        for n in range(2):
            raft(a,f'raft.{s}.{n}',-163+n*324,209*s,n,-s)
    roundel(a)
    obj=a.m.finish(name,390000)
    mesh=obj.data
    uv=mesh.uv_layers.active.data
    names=[]
    for tag,n,_ in a.spans:
        names.extend([(tag,(len(names)*.01425)%1)]*(n-len(names)))
    for face in mesh.polygons:
        tag,offset=names[face.vertices[0]]
        slot=a.m.surface[face.index][0]
        if slot not in (WALNUT,OAK,BRASS):
            continue
        vertical=('.slat.' in tag or '.spine' in tag)
        rotation=(vertical and abs(face.normal.z)<.7 or '.reed.' in tag or
                  '.edge.' in tag and abs(face.normal.x)>.7)
        for j in face.loop_indices:
            u,v=uv[j].uv
            if slot==OAK and abs(face.normal.z)>.7:
                pass
            elif slot==OAK:
                u,v=-v,u
            if rotation:
                u,v=v,-u
            uv[j].uv=(u*1.6,v*5.5) if slot==BRASS else (u+offset,v+offset*.436)
    return obj


if __name__=='__main__':
    export_static(__file__,build)
