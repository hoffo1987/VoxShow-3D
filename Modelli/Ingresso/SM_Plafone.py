"""103 · Inventario e totali prima della costruzione. Una voce per sessione, fotografie e
brief prima di modellare. Sempre Blender MCP, anche per varianti, appoggi ed esportazione.
Qualità da primo piano per tutte le parti. UE e gioco a foyer finito e su richiesta esplicita.
Perno al soffitto. Quote in cm, D positivo verso il pavimento.
"""
import sys
from pathlib import Path
from math import cos, sin, pi, tau, sqrt

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE))
from comune import Model, export_static
from SM_Accordo import Relief, rounded, turn, screw

DARK,BRASS,MILK="MI_Metallo","MI_Ottone","MI_Opale"


def plate(a,key,mat,x,v,depth,seat=None,n=48,closed=False):
    a.lathe(mat,x,v,depth,n,closed)
    return a.mark(key,*([seat] if seat else []))


def block(a,key,mat,x,v,d,e,w,h,r,b,seat,n=6,angle=0):
    first=len(a.m.vertices)
    a.block(mat,0,0,d,e,w,h,r,b,n)
    for p in a.m.vertices[first:]:
        u,t=p.x,p.z
        p.x=x+u*cos(angle)-t*sin(angle)
        p.z=v+u*sin(angle)+t*cos(angle)
    return a.mark(key,seat)


def trim(a,key,mat,w,h,r,d,e,b,width,seat,x=0,v=0,n=12):
    """I bordi esterno e interno sono entrambi raggiati. La battuta è piana."""
    assert width<r-b and 0<2*b<min(e-d,width)
    rings=[]
    profile=((d,b),(d+b,0),(e-b,0),(e-.24*b,.32*b),(e,b),(e,width-b),
             (e-.24*b,width-.32*b),(e-b,width),(d+b,width),(d,width-b))
    for z,t in profile:
        rings.append([(x+u,-z,v+q) for u,q in rounded(w-2*t,h-2*t,r-t,n)])
    first=len(a.m.faces)
    a.m.loft(mat,rings,closed=True)
    count=len(rings[0])
    for i in (4,9):
        j=first+i*count
        a.m.surface[j:j+count]=[(mat,False)]*count
    return a.mark(key,seat)


def boss(a,key,x,z,d,parent,angle,r):
    """Rotella dentata con rondella e vite a taglio."""
    bed=plate(a,key+'.washer',DARK,x,z,[(d,1.66*r),(d+.08*r,1.74*r),(d+.21*r,1.67*r)],parent)
    first=d+.21*r
    rings=[]
    for h,size,t in ((0,1.35,0),(.09,1.47,0),(.16,1.46,.082),(.45,1.46,.082),
                     (.50,1.46,0),(.61,1.32,0)):
        row=[]
        for i in range(56):
            radius=r*(size+(1 if i%2 else -1)*t)
            u=i*tau/56
            row.append((x+radius*cos(u),-first-r*h,z+radius*sin(u)))
        rings.append(row)
    a.m.loft(BRASS,rings,False)
    knob=a.mark(key+'.grip',bed)
    screw(a,key+'.slot',x,z,first+.61*r,angle,knob,r=r)


def map_edges(a,first,sections):
    """Sviluppo dei fianchi di ciascuna battuta, comprese le pareti delle asole."""
    # Sulla costa passare da X a Y al variare della normale spezza la satinatura.
    # Seguire invece il perimetro con un solo taglio sul lato rivolto al centro.
    stride=sum(map(len,sections[0][1]))
    for loop in sections[1][1]:
        count=len(loop)
        start=min(range(count),key=lambda j:sum(u*u for u in loop[j]))
        u=0.
        for j in range(count):
            i=(start+j)%count
            k=(i+1)%count
            next_u=u+(a.m.vertices[first+stride+k]-a.m.vertices[first+stride+i]).length*.0176
            height=0.
            for level in range(len(sections)-1):
                left=first+level*stride+i
                right=first+level*stride+k
                # Il bisello a 45° ha lo stesso sviluppo in ogni punto del giro.
                scale=1 if level==1 else sqrt(2)
                h=height+(sections[level+1][0]-sections[level][0])*scale*.0348
                a.edges_uv[left,right]=((u,height),(next_u,height),(next_u,h),(u,h))
                height=h
            u=next_u
        first+=count


def backing(a):
    feet=[]
    for i in (-1,1):
        for j in (-1,1):
            x,v=26*i,26*j
            key=f'mount.{i}.{j}'
            # Due asole passanti sulla battuta. Il metallo del fondo si vede nei tagli.
            def pads(b):
                outline=turn(rounded(12-2*b,7-2*b,1.32-b,8),x,v,0)
                holes=[turn(rounded(3.12+2*b,1.16+2*b,.55+b,6),x+k*2.85,v,.095*k*i*j)[::-1]
                       for k in (-1,1)]
                return [outline,*holes]
            sections=[(d,pads(b)) for d,b in ((0,.084),(.084,0),(.49,0),(.62,.094))]
            first=len(a.m.vertices)
            a.pierced(BRASS,sections)
            map_edges(a,first,sections)
            feet.append(a.mark(key+'.ceiling'))
    feet.append(plate(a,'feed.ceiling',BRASS,0,0,
        [(0,4.81),(.08,4.87),(.51,4.87),(.62,4.72),(.62,2.1),(.48,2.02),(.11,2.02),(0,2.16)],
        n=64,closed=True))
    a.block(DARK,0,0,.62,1.34,70,70,3,.16,14)
    base=a.mark('plate',*feet)
    trim(a,'collar',BRASS,15,15,3.8,.29,.62,.061,.49,base)
    for k in range(4):
        t=k*pi/2
        screw(a,'socket.'+str(k),5.87*cos(t),5.87*sin(t),.62,.31*k,base,sign=-1,r=.46)
        for j in (-1,1):
            x,z=19*j,32.45
            screw(a,f'rear.{k}.{j}',x*cos(t)-z*sin(t),z*cos(t)+x*sin(t),.62,k*.45+j,base,sign=-1,r=.63)
        for i in range(-5,6):
            x,z=2.21*i,28.32
            block(a,f'fin.{k}.{i}',DARK,x*cos(t)-z*sin(t),z*cos(t)+x*sin(t),
                  .235,.62,1.01,6.32-.09*i*i,.45,.152,base,3,t)
        x,z=0,33.42
        block(a,'rule.'+str(k),BRASS,-z*sin(t),z*cos(t),.46,.62,25.9,.26,.115,.045,base,4,t)
    # L'anello interno del passacavo rimane arretrato rispetto al soffitto.
    plate(a,'grommet',DARK,0,0,[(.19,1.7),(.26,1.86),(.62,1.86),(.62,.93),(.27,.93),(.19,1.11)],
          base,closed=True)
    return base


def side(a,k,case):
    """Piano tangente al carter a 39 cm. Gli oblò rimangono entro i 40 cm della fascia."""
    start=len(a.m.vertices)
    for j in (-1,0,1):
        x=j*24
        z=-6.21
        name=f'port.{k}.{j}'
        trim(a,name+'.rim',BRASS,17.74,4.78,2.34,39,39.82,.094,.49,case,x,z,n=8)
        trim(a,name+'.seal',DARK,16.58,3.62,1.76,39,39.63,.042,.17,case,x,z,n=8)
        glass=block(a,name+'.lens',MILK,x,z,39,39.41,16.04,3.08,1.5,.117,case,12)
        for i in range(-8,9):
            h=2.67 if abs(i)<8 else 1.96
            block(a,name+'.flute.'+str(i),MILK,x+.881*i,z,39.41,39.674,.66,h,.318,.124,glass,3)
        for end in (-1,1):
            boss(a,name+'.bolt.'+str(end),x+end*10.02,z,39,case,k*.81+end*.36,.51)
    for j in (-1,1):
        block(a,f'side.{k}.{j}',BRASS,0,-6.21+3.26*j,39,39.15,68.2,.17,.078,.045,case,5)
    # D e V qui sono gli assi esterno e verticale dell’oblò.
    for p in a.m.vertices[start:]:
        x,y,z=p
        t=k*pi/2
        p.xyz=x*cos(t)-y*sin(t),y*cos(t)+x*sin(t),z


def lantern(a,plate_key):
    skirt=block(a,'skirt',DARK,0,0,1.34,1.96,80,80,4.4,.198,plate_key,16)
    brass=block(a,'shoulder',BRASS,0,0,1.96,2.30,79.48,79.48,4.25,.126,skirt,16)
    case=block(a,'case',DARK,0,0,2.30,10.12,78,78,4,.196,brass,16)
    gold=block(a,'lip',BRASS,0,0,10.12,10.53,79.44,79.44,4.14,.11,case,16)
    face=block(a,'cover',DARK,0,0,10.53,11.44,80,80,4.4,.24,gold,16)
    trim(a,'outer',BRASS,78.69,78.69,4.08,11.44,11.67,.054,.36,face)
    trim(a,'inner',BRASS,70.76,70.76,3.16,11.44,11.81,.088,.85,face)
    trim(a,'seal',DARK,68.78,68.78,2.36,11.44,11.67,.052,.29,face)
    for k in range(4):
        t=pi/2*k
        def at(x,z):
            return x*cos(t)-z*sin(t),z*cos(t)+x*sin(t)
        boss(a,'corner.'+str(k),*at(36.65,36.65),11.44,face,.73*k+.63,.91)
        for j in (-1,1):
            for i,l in enumerate((21.6,26.8,29.3)):
                block(a,f'wing.{k}.{j}.{i}',BRASS,*at(j*(2.1+l/2),36.07+i*.87),
                      11.44,11.59,l,.24,.113,.048,face,4,t)
        plate(a,f'pip.{k}',BRASS,*at(0,36.94),[(11.44,.81),(11.49,.89),(11.63,.79)],face)
    return case,face


def emblem(a,glass):
    # La corona in ottone è forata. Il centro scuro rimane sotto la stella.
    bed=plate(a,'medal',DARK,0,0,[(12.32,4.89),(12.48,5.04),(12.64,4.9)],glass,n=96)
    plate(a,'bead',BRASS,0,0,[(12.64,4.72),(12.75,4.79),(12.83,4.66),
                  (12.83,4.39),(12.72,4.31),(12.64,4.39)],bed,n=96,closed=True)
    # Quattro punte bisellate e una sommità piana.
    layers=[]
    for d,r in ((12.64,4.025),(12.723,4.06),(12.963,3.15),(13,2.87)):
        loop=[]
        for j in range(96):
            t=tau*j/96
            radius=r*(abs(cos(t))**.81+abs(sin(t))**.81)**(-2.51)
            loop.append((radius*cos(t),-d,radius*sin(t)))
        layers.append(loop)
    a.m.loft(BRASS,layers,True)
    a.mark('star',bed)
    for k in range(4):
        t=k*pi/2
        for i in range(-2,3):
            x=i*.89
            length=(2.91,5.43,9.12,5.43,2.91)[i+2]
            v=5.75+.5*length
            block(a,f'ray.{k}.{i}',BRASS,x*cos(t)-v*sin(t),x*sin(t)+v*cos(t),
                  12.32,12.445,.332,length,.15,.043,glass,5,t)
        # Tratti attorno al medaglione nello stesso passo del fregio a pavimento.
        for j in range(2,5):
            u=t+j*pi/12
            plate(a,f'point.{k}.{j}',BRASS,5.91*cos(u)*sqrt(2),5.91*sin(u)*sqrt(2),
                  [(12.32,.19),(12.36,.213),(12.47,.169)],glass,n=16)


def lens(a,face):
    # Lente spessa con due spalle, bordo a gradini. Gli anelli sono disgiunti.
    glass=block(a,'diffuser',MILK,0,0,11.44,12.32,63.4,63.4,2.33,.364,face,24)
    trim(a,'fresnel',MILK,67.92,67.92,2.91,11.44,12.052,.181,1.69,face,n=24)
    trim(a,'line',BRASS,64.25,64.25,1.92,11.44,12.132,.034,.21,face,n=20)
    trim(a,'fillet',BRASS,60.9,60.9,3.012,12.32,12.47,.047,.29,glass,n=20)
    trim(a,'step',MILK,59.9,59.9,2.754,12.32,12.57,.097,.593,glass,n=20)
    for k in range(4):
        t=pi*k/2
        for i in range(-3,4):
            length=5.5-.88*abs(i)
            x=25.2-.5*length/sqrt(2)+i*.81
            z=25.2-.5*length/sqrt(2)-i*.81
            block(a,f'fan.{k}.{i}',BRASS,x*cos(t)-z*sin(t),x*sin(t)+z*cos(t),
                 12.32,12.482,.354,length,.156,.057,glass,5,t-pi/4)
    emblem(a,glass)


def build(name,record=None):
    a=Relief(record)
    a.edges_uv={}
    a.m=Model()
    case,face=lantern(a,backing(a))
    lens(a,face)
    for p in a.m.vertices:
        x,d,v=p
        p.xyz=x,-v,d
    for k in range(4):
        side(a,k,case)
    ob=a.m.finish(name,190000)
    uv=ob.data.uv_layers.active.data
    for f in ob.data.polygons:
        if a.m.surface[f.index][0]==BRASS:
            if len(f.vertices)==4:
                edge=tuple(f.vertices[:2])
                if edge in a.edges_uv:
                    for j,coord in zip(f.loop_indices,a.edges_uv.pop(edge)):
                        uv[j].uv=coord
                    continue
            for j in f.loop_indices:
                u,v=uv[j].uv
                uv[j].uv=(u*1.76,v*3.48)
    assert not a.edges_uv
    # Il formato FBX rappresenta entrambi gli zeri con lo stesso segno.
    for loop in uv:
        u,v=loop.uv
        if not u or not v:
            loop.uv=(u or 0.,v or 0.)
    return ob


if __name__=='__main__':
    export_static(__file__,build)
