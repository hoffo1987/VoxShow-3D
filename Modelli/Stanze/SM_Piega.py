"""Una falda della tenda. Si distende fino al passo di 29,5 cm con i rapporti di VoxStudioWindow."""
from math import hypot, sin, cos, pi, tau, exp
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from serramenti import (Joinery, finish_maps, OAK, NUT, CUT, FELT, LINER, BRASS, STEEL, DARK,
                        RUBBER, FRONT, CORD, GOLD, TEAL, STITCH, FACE, BORDER, STRIPE, TAPE)


# Dal bordo superiore sul diritto fino alla tasca della stecca, ritorno sul rovescio.
PATH=((30.65,.21),(30.21,.38),(29.5,.57),(28,.814),(26,.968),(23,1.249),
      (20,1.56),(17,1.987),(14,2.553),(12,3.027),(10.1,3.767),(8.64,4.659),
      (7.66,5.483),(7.22,5.85),(7.08,5.917),(6.93,5.84),(6.8,5.874),(6.68,6.095),
      (6.49,6.246),(5.4,6.941),(4.39,7.36),(3.68,7.53),(3.04,7.567),
      (2.59,7.525),(2.27,7.449),(2.13,7.332),(2.016,7.219),(1.86,7.232),
      (1.72,7.25),(1.49,7.151),(1.16,6.942),(.77,6.567),(.432,6.042),(.21,5.55),
      (.038,4.766),(0.,4.18),(.073,3.358),(.263,2.601),(.553,1.96),(1.12,1.197),
      (1.79,.556),(2.44,.162),(3.06,-.019),(4.73,.024),(5.18,.068),(5.36,.001),
      (5.493,.03),(5.653,.176),(6.19,.207),(7.34,.283),(8.662,.326),(11.62,.421),
      (15.27,.418),(19.27,.283),(23.73,.106),(27.94,-.079),(29.53,-.213),(30.65,-.308))
LENGTH=[0.]
for (h,d),(v,w) in zip(PATH,PATH[1:]+PATH[:1]):
    LENGTH.append(LENGTH[-1]+hypot(v-h,w-d))
EDGE=(118.6,119.18,119.31,119.47,119.71,120.4,120.76,121.317,121.86,122.5,123.7,
      124.407,124.59,124.777,125.26,125.988,126.13,126.286,126.787,127.6,128.466,
      129.351,129.58,129.72,129.901,130.417,130.957,131.26,131.437,131.5)
COLUMNS=[-x for x in EDGE[::-1]]+[i*.9 for i in range(-131,132)]+list(EDGE)


def cloth(x,h,d):
    t=(x+131.5)/263.
    edge=abs(x)
    fall=max(0.,1-h/30.65)
    # Cinque punti di richiamo e una piccola freccia fra una coppia di nastri e la successiva.
    span=sin(pi*x/53.)**2
    sag=.482*span+.393*sin(pi*t)**2+.114*sin(tau*7*t)+.052*cos(tau*13*t)
    z=h-fall*sag
    ripple=(.409*sin(4*tau*t+.063*h)+.258*sin(10*tau*t+.151*h)
            +.13*sin(21*tau*t-.087*h)+.045*sin(tau*58*t+.173*h))
    # Il davanti fa pancia mentre il rovescio resta più vicino ai richiami.
    y=d+(.244+.067*d)*ripple+(.32*span+.078*sin(14*tau*t))*(.19+.108*d)
    y+=.098*exp(-((edge-119.43)/.23)**2)-.102*exp(-((edge-129.661)/.224)**2)
    y+=.176*max(0.,min(1.,(edge-129.9)/1.354))
    if edge>131.25:
        y-=.147*((edge-131.25)/.25)**2*(1 if d>1 else -1)
    return x,-y,z


def surface(x,k):
    if x>=129.72:
        return TAPE
    if 120.76<x<121.317 or 124.59<x<126.13:
        return STRIPE
    if 119.31<x<119.71 or 124.407<x<124.59 or 126.13<x<126.286:
        return STITCH
    if x>=119.18:
        return BORDER
    if k in (14,15,25,26,45,46):
        return BORDER
    if k in (44,47):
        return TAPE
    return FACE


def curtain(m):
    m.loft(FACE,[[cloth(x,h,d) for h,d in PATH] for x in COLUMNS])
    width=len(PATH)
    for i,(l,r) in enumerate(zip(COLUMNS,COLUMNS[1:])):
        for k in range(width):
            m.surface[i*width+k]=surface(abs(l+r)/2,k),True
    m.surface[-1]=m.surface[-2]=(TAPE,False)
    m.mark('Lana bordata e tasca della stecca')


def point(x,distance):
    k=next(k for k in range(len(PATH)-1) if LENGTH[k+1]>=distance)
    t=(distance-LENGTH[k])/(LENGTH[k+1]-LENGTH[k])
    h,d=PATH[k]
    dh,dd=PATH[k+1][0]-h,PATH[k+1][1]-d
    u,v,z=cloth(x,h+dh*t,d+dd*t)
    norm=hypot(dh,dd)
    return u,v,z,dh/norm,dd/norm


def finish(m):
    for sign in (-1,1):
        for x in (120.006,128.461,130.413):
            for i in range(66):
                # L'ago entra da un lato e riaffiora al punto seguente.
                pts=[]
                for dt,bump,r in ((0,-.013,.018),(.097,.024,.036),(.31,.025,.037),(.413,-.01,.018)):
                    u,v,z,ny,nz=point(x*sign,.214+.521*i+dt)
                    pts.append((u,v+ny*bump,z+nz*bump,r))
                m.tube(STITCH,pts,6)
    m.mark('Impunture della cimosa')
    for x in (-106.,-53.,0.,53.,106.):
        # Passante cucito sul rovescio. La luce dell'occhiello resta visibile dal corridoio.
        _,y,z=cloth(x,4.68,.016)
        m.box(TAPE,(x,y+.058,z),(1.481,3.34,.224),.287,.092,4,FRONT)
        m.collar(BRASS,(x,y+.572,z),(0,0,1),.581,.385,.196,24)
        # Segmento di richiamo fra due tasche. La legatura rientra sotto
        # la stecca e la sua testa continua dietro il sormonto superiore.
        m.tube(CORD,[(x+dx,y+dy,z+dz,r) for dx,dy,dz,r in (
            (0.,-.032,-2.36,.083),(-.029,.25,-2.129,.087),(-.036,.489,-1.67,.092),
            (-.054,.552,-.84,.086),(.012,.566,.08,.092),(.015,.552,2.411,.089),
            (.049,.537,8.38,.086),(.083,.531,17.92,.086),(.107,.543,25.79,.084))],10)
        for k in range(4):
            m.rod(STITCH,(x-.051,y+.557,z-.943+.128*k),(x-.051,y+.557,z-.841+.128*k),.137,12)
        for t in (-1,1):
            m.box(STRIPE,(x,y+.169,z+t*1.207),(1.231,.112,.053),.051,.012,3,FRONT)
    m.mark('Nastri di richiamo e occhielli')


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        finish_maps(fabric_folder,name)
    m=Joinery(sections)
    curtain(m)
    finish(m)
    obj=m.done(name,86000)
    data=obj.data
    uv=data.uv_layers.active.data
    width=len(PATH)
    for f in data.polygons[:width*(len(COLUMNS)-1)]:
        slot=data.materials[f.material_index].name
        scale=6.3 if slot in (TAPE,STITCH) else 24.
        for loop in f.loop_indices:
            vertex=data.loops[loop].vertex_index
            k=vertex%width
            index=width if k==0 and f.index%width==width-1 else k
            uv[loop].uv=(COLUMNS[vertex//width]/scale,(30.65-LENGTH[index])/scale)
    return obj


if __name__=="__main__":
    export_model(__file__,build,with_textures=True)
