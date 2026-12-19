"""092 · Inventario numerato e totali prima della costruzione. Una voce per sessione.
Foto reali e brief prima di modellare. Blender tramite MCP per tutto, varianti e verifiche
incluse. Finitura da primo piano per ogni parte. UE e gioco solo a foyer finito e a richiesta.
Coordinate locali in cm. Per ciascun bassorilievo il fronte è a D = -Y prima della posa.
"""
from pathlib import Path
from math import cos, sin, tau, pi
import sys
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE))
from comune import Model, export_static
from SM_Accordo import Relief, BRASS, INK, WALNUT, AMBER, OXIDE, extrude, screw, turn, rounded
from SM_Partitura import bevel

CLOTH, IVORY, GLASS='MI_Tela','MI_Avorio','MI_Opale'


def drum(a,key,parent,mat,x,z,d,h,r,b=.11,n=64):
    assert h>2*b
    a.lathe(mat,x,z,[(d,r-b),(d+b,r),(d+h-b,r),(d+h-.27*b,r-.22*b),
                      (d+h,r-b)],n)
    return a.mark(key,*([parent] if parent else []))


def ring(a,key,parent,x,z,d,r,w,h,n=112,mat=BRASS):
    b=.39*min(w,h)
    a.lathe(mat,x,z,[(d,r-b),(d+b,r),(d+h-b,r),(d+h-.24*b,r-.24*b),
            (d+h,r-b),(d+h,r-w+b),(d+h-.24*b,r-w+.24*b),
            (d+h-b,r-w),(d,r-w)],n,True)
    return a.mark(key,parent)


def hang(a,round_back):
    # La battuta sul muro è 2 cm dietro il legno. I due ganci del disco
    # rimangono a cavallo del centro, fuori dalle fughe verticali della sala.
    for sign in (-1,1):
        x,w,offset=(sign*17,16,0) if round_back else (sign*72,32,20)
        def bracket(mat,profile):
            extrude(a,mat,x,w,[(y,z+offset) for y,z in profile])
        bracket(INK,[(0,30.72),(1.2,30.72),(1.2,29),(1.5,29),(1.5,30.98),
                     (1.41,31.08),(.32,31.08),(.32,34.49),(.24,34.57),(0,34.57)])
        clip=a.mark('clip.'+str(sign),'back')
        bracket(BRASS,[(2,25.4),(2,29.03),(1.69,29.03),(1.69,29),(1.09,29),
                (1.09,30.72),(.79,30.72),(.79,28.77),(.89,28.67),
                (1.69,28.67),(1.69,25.49),(1.78,25.4)])
        rail=a.mark('rail.'+str(sign),clip)
        for k in (-1,0,1):
            u=x+k*(w/2-2.85)
            screw(a,clip+'.screw.'+str(k),u,32.78+offset,-.32,k*1.41+sign,clip,-1,.49)
            screw(a,rail+'.screw.'+str(k),u,27.05+offset,-1.69,k*2.35-sign,rail,1,.49)
        px,z=(24*sign,-32) if round_back else (89*sign,-54)
        a.lathe(BRASS,px,z,[(-1.54,1.76),(-1.47,1.92),(-1.36,1.98),(-1.27,1.94),
             (-1.12,1.65),(-.47,1.65),(-.36,1.81),(-.29,2.07),(-.13,2.17),(0,2.17)])
        foot=a.mark('foot.'+str(sign),'back')
        drum(a,'pad.'+str(sign),foot,CLOTH,px,z,-2,.46,1.68,.083,36)


def record(a):
    drum(a,'back',None,WALNUT,0,0,0,1.49,51,.34,176)
    ring(a,'verso','back',0,0,-.12,46.8,.28,.12,168)
    hang(a,True)
    drum(a,'sandwich','back',BRASS,0,0,1.49,.21,50.96,.07,176)
    drum(a,'case','sandwich',WALNUT,0,0,1.7,1.4,50.95,.49,176)
    ring(a,'outer','case',0,0,3.10,50.2,1.41,.63,176)
    drum(a,'bed','case',CLOTH,0,0,3.10,.5,48.55,.18,176)
    ring(a,'piping','bed',0,0,3.6,47.78,.22,.144,168)
    ring(a,'inner','bed',0,0,3.6,43.68,1.46,2.4,168)
    for k in range(8):
        t=tau*(k+.5)/8
        x,z=45.61*cos(t),45.61*sin(t)
        key=ring(a,f'socket.{k}','bed',x,z,3.6,1.23,.32,.28,36)
        screw(a,key+'.bolt',x,z,3.6,t*.63,'bed',1,.84)
    # Quattro gruppi di solchi, con spazio lucido tra i brani. L'intero
    # profilo è una sola sezione tornita, compresi labbro e foro del perno.
    profile=[(3.6,41.47),(3.72,41.75),(4.94,41.75),(5.23,41.69),
             (5.41,41.56),(5.49,41.29),(5.5,40.93),(5.46,40.48)]
    for start,end,n in ((40.21,34.77,20),(34.11,27.35,25),(26.53,21.64,18),(20.89,16.33,17)):
        step=(start-end)/n
        for i in range(n):
            radius=start-step*i
            profile.extend([(5.46,radius),(5.432,radius-step*.36),
                            (5.432,radius-step*.52),(5.46,radius-step*.92)])
    profile.extend([(5.46,15.92),(5.52,15.69),(5.52,14.68),(5.46,14.4),
                    (5.46,1.63),(5.35,1.51),(3.6,1.51)])
    a.lathe(INK,0,0,profile,168,True)
    a.mark('vinyl','bed')
    ring(a,'runout','vinyl',0,0,5.52,15.39,.31,.093,128)
    # La lacca conserva il foro aperto intorno al perno centrale.
    ring(a,'label','vinyl',0,0,5.46,14.24,12.58,.65,140,OXIDE)
    ring(a,'rim','label',0,0,6.11,13.63,.18,.12)
    ring(a,'border','label',0,0,6.11,12.86,.68,.21)
    ring(a,'halo','label',0,0,6.11,5.49,.18,.14,72)
    ring(a,'hub','label',0,0,6.11,4.35,2.52,.68,80,IVORY)
    ring(a,'washer','hub',0,0,6.79,3.22,.74,.39,64)
    drum(a,'spindle','bed',INK,0,0,3.6,3.77,1.396,.157,56)
    screw(a,'pin',0,0,7.37,.603,'spindle',1,1.21)
    for i in range(13):
        t=pi/2+(i-6)*.196
        x,z=8.91*cos(t),8.91*sin(t)
        key=drum(a,f'dot.{i}','label',BRASS,x,z,6.11,.34,.556,.132,24)
        drum(a,key+'.inset',key,IVORY,x,z,6.45,.086,.298,.035,20)
    # Piccolo ventaglio di lamelle smaltate. Il riflesso del disco segue
    # invece la luce, senza bacchette sospese sul vinile.
    for i in range(-6,7):
        t=i*.171-pi/2
        length=1.3+3.46*(.5+.5*cos(i*1.4))*(1-abs(i)/12)
        r=6.57+length/2
        a.m.box(BRASS if i%2==0 else IVORY,(r*cos(t),-6.253,r*sin(t)),
                (length,.65,.286),.29,.108,5,(90,-t*180/pi,0))
        a.mark('fan.'+str(i),'label')

def door(a,x,k):
    key=f'leaf.{k}'
    x+=k*13.4
    a.block(BRASS,x,0,3.54,4.24,25.2,64,2.1,.29,10)
    a.mark(key,'medallion')
    a.block(INK,x,0,4.24,4.59,22.64,61.42,1.35,.143,8)
    base=a.mark(key+'.lacquer',key)
    # Il fermavetro e il pannello condividono la sagoma ad arco. Il bordo
    # interno è scavato, il vetro si appoggia direttamente sul fondo scuro.
    def arc(radius):
        return turn(rounded(2*radius,26.8+2*radius,radius-.026,12),x,3.66,0)
    a.pierced(BRASS,[(d,[arc(r),arc(inner)[::-1]]) for d,r,inner in
        ((4.59,9.98,8.94),(4.78,10.06,8.94),(5.10,9.98,8.94),
         (5.22,9.84,9.08),(5.26,9.61,9.32))])
    a.mark(key+'.bead',base)
    a.block(GLASS,x,3.66,4.59,4.94,17.42,44.22,8.68,.137,14)
    glass=a.mark(key+'.glass',base)
    ribs=[]
    for i in range(-5,6):
        if i==-4*k:
            continue
        w=i*1.41
        h=26.8+2*((8.21**2-w**2)**.5)
        a.block(GLASS,x+w,3.66,4.94,5.08,.57,h,.28,.066,3)
        ribs.append(a.mark(key+'.flute.'+str(i),glass))
    # Il ventaglio dell'anta grande in scala da insegna. Dieci luci
    # passanti, basamento e raggi ricavati da un'unica sottile lamina.
    def grille(inset):
        def radial(r,t):
            return x+r*cos(t),17.12+r*sin(t)
        radius=8.21-inset
        outer=[(x-radius,16.22+inset),(x+radius,16.22+inset)]
        outer+=[radial(radius,i*pi/64) for i in range(65)]
        cut=[outer]
        for j in range(10):
            u,v=j*pi/10,(j+1)*pi/10
            a1=(.148-inset)/1.53
            a2=(.148-inset)/7.54
            opening=[radial(1.53-inset,u+a1)]
            opening.extend(radial(7.54+inset,u+a2+(v-u-2*a2)*i/6) for i in range(7))
            opening.append(radial(1.53-inset,v-a1))
            cut.append(opening[::-1])
        return cut
    a.pierced(BRASS,[(5.08,grille(.018)),(5.23,grille(0)),(5.30,grille(.057))])
    crest=a.mark(key+'.fan',*ribs)
    drum(a,key+'.sun',crest,AMBER,x,17.33,5.30,.26,.927,.112,32)
    a.block(BRASS,x,-24.76,4.59,5.12,18.9,4.11,.79,.196,6)
    kick=a.mark(key+'.kick',base)
    for side in (-1,1):
        screw(a,key+'.rivet.'+str(side),x+side*7.72,-24.76,5.12,.91*k, kick,1,.54)
        # Attacchi dei maniglioni sul montante, lontani dal fermavetro.
        drum(a,key+'.hinge.'+str(side),key,INK,x+k*11.92,side*21,4.24,.23,.514,.064,20)
    # Spalle corte e due piastre su una fascia liscia tra le scanalature.
    u=x-k*5.64
    a.block(INK,u,-1,4.94,5.13,1.98,22.94,.97,.072,6)
    plate=a.mark(key+'.plate',glass)
    ends=[]
    for side in (-1,1):
        j=key+'.rose.'+str(side)
        z=-1+side*8.46
        drum(a,j,plate,INK,u,z,5.13,.19,1.44,.074,40)
        drum(a,j+'.collar',j,BRASS,u,z,5.32,.24,1.23,.094,36)
        ends.append(drum(a,j+'.post',j+'.collar',BRASS,u,z,5.56,.34,.68,.065,24))
    a.block(BRASS,u,-1,5.9,6.51,2.16,20.78,1.07,.256,8)
    pull=a.mark(key+'.pull',*ends)
    a.block(WALNUT,u,-1,6.51,6.82,1.36,14.61,.66,.129,7)
    a.mark(key+'.grip',pull)


def arrow(a,s):
    contour=[(39,-3.39),(90,-3.39),(74.12,-19.27),(78.83,-23.98),
             (102.81,0),(78.83,23.98),(74.12,19.27),(90,3.39),(39,3.39)]
    section=bevel([[(-s*x,z) for x,z in contour[::(-s)]]],.59)
    a.pierced(INK,[(1.92,section(.76)),(2.42,section(.76))])
    a.mark('arrow.shoe','face')
    a.pierced(BRASS,[(d,section(q)) for d,q in
              ((2.42,.51),(2.67,0),(3.98,0),(4.19,.17),(4.32,.59),(4.36,1))])
    a.mark('arrow','arrow.shoe')


def signboard(a,s):
    a.block(WALNUT,0,0,0,1.32,234,142,18,.48,16)
    a.mark('back')
    a.band(BRASS,228,136,15,[(-.13,.09),(-.08,0),(0,0),(0,.31),(-.13,.28)])
    a.mark('verso','back')
    hang(a,False)
    a.band(BRASS,232.7,140.7,17.35,[(1.32,.07),(1.57,0),(1.88,.08),(2.04,.26),
                                   (2.12,.51),(2.12,.74),(2.04,.99),(1.82,1.16),(1.32,1.16)])
    a.mark('rim','back')
    a.block(CLOTH,0,0,1.32,1.92,230,138,16,.21,15)
    a.mark('face','back')
    x=28*s
    drum(a,'shield','face',WALNUT,x,0,1.92,.92,53,.34,152)
    ring(a,'surround','shield',x,0,2.84,52.26,2.55,1.28,152)
    drum(a,'medallion','shield',CLOTH,x,0,2.84,.7,49.29,.19,144)
    ring(a,'thread','medallion',x,0,3.54,47.73,.41,.13,144)
    for j in range(8):
        t=tau*j/8
        u,z=x+44.87*cos(t),44.87*sin(t)
        ring(a,f'collar.{j}','medallion',u,z,3.54,1.33,.32,.28,32)
        screw(a,'stud.'+str(j),u,z,3.54,t*.59+s,'medallion',1,.928)
    for k in (-1,1):
        door(a,x,k)
        a.block(BRASS,0,65*k,1.92,2.53,198,1.35,.66,.253,8)
        a.mark('rule.'+str(k),'face')
        for side in (-1,1):
            t=f'end.{k}.{side}'
            u=side*102.8
            ring(a,t,'face',u,k*65,1.92,1.84,.53,.42,40)
            drum(a,t+'.core','face',AMBER,u,k*65,1.92,.53,1.11,.217,32)
    arrow(a,s)
    count=4 if s==1 else 6
    for i in range(count):
        z=(i-(count-1)/2)*7.4
        w=19-abs(z)*.26
        u=s*(108-w/2)
        a.block(BRASS,u,z,1.92,2.59,w,3.16,1.54,.27,6)
        key=a.mark('tick.'+str(i),'face')
        a.block(AMBER,u,z,2.59,3.1,w-1.12,2.05,.99,.22,6)
        a.mark(key+'.enamel',key)


def build(name,record_parts=None):
    spans=record_parts if record_parts is not None else []
    a=Relief(spans)
    a.m=Model()
    for prefix,s in (('lp',0),('four',1),('six',-1)):
        first=len(a.m.vertices)
        start=len(spans)
        if s:
            signboard(a,s)
        else:
            record(a)
        for i in range(start,len(spans)):
            tag,end,parents=spans[i]
            spans[i]=(prefix+'.'+tag,end,[prefix+'.'+p for p in parents])
        for i in range(first,len(a.m.vertices)):
            x,y,z=a.m.vertices[i]
            # Stessa rotazione per le due spalle. Si ribaltano solo freccia
            # e disposizione degli elementi, così le normali restano uscenti.
            if s and y<0:
                y*=.94
            a.m.vertices[i]=Vector((381-y,s*455+x,161+z) if s else (x-153,308+y,174+z))
    obj=a.m.finish(name,360000)
    uv=obj.data.uv_layers.active.data
    grips=set()
    start=0
    for tag,end,_ in spans:
        if tag.endswith('.grip'):
            grips.update(range(start,end))
        start=end
    for i,p in enumerate(obj.data.polygons):
        if a.m.surface[i][0]==BRASS:
            for j in p.loop_indices:
                u,v=uv[j].uv
                uv[j].uv=(u*1.7,v*5.5)
        elif p.vertices[0] in grips:
            for j in p.loop_indices:
                u,v=uv[j].uv
                uv[j].uv=(v,-u)
    return obj


if __name__=='__main__':
    export_static(__file__,build)
