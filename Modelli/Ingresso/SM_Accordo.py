"""090 · Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere
e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e
controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito
su richiesta esplicita.

Pannello di legno e feltro sopra l'accoglienza. Tutte le quote sono in cm.
Asse locale D = -Y verso il pubblico. La parete rimane a Y = 1.
"""
import sys
from math import cos, sin, pi, tau
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

BRASS, INK, FELT = 'MI_Ottone','MI_Metallo','MI_Petrolio'
WALNUT, OAK, AMBER = 'MI_Noce','MI_Legno','MI_Ocra'
CERAMIC, ENAMEL, OXIDE = 'MI_Ceramica','MI_Smalto','MI_Argilla'


def circle(x,z,r,n):
    return [(x+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]


def rounded(w,h,r,n=13):
    for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            t=(i+j/n)*pi/2
            yield sx*(w/2-r)+r*cos(t),sz*(h/2-r)+r*sin(t)


def turn(points,x,z,angle):
    return [(x+u*cos(angle)-v*sin(angle),z+u*sin(angle)+v*cos(angle)) for u,v in points]


def area(points):
    return sum(x*v-z*u for (x,z),(u,v) in zip(points,points[1:]+points[:1]))/2


class Relief:
    def __init__(self,spans):
        self.m = Model()
        self.spans = spans if spans is not None else []

    def mark(self,name,*parents):
        self.spans.append((name,len(self.m.vertices),parents))
        return name

    def block(self,mat,x,z,d0,d1,w,h,r,roll,n=6):
        self.m.box(mat,(x,-.5*(d0+d1),z),(w,h,d1-d0),r,roll,n,(90,0,0))

    def lathe(self,mat,x,z,profile,n=48,closed=False):
        first=len(self.m.faces)
        rings=[[(u,-d,v) for u,v in circle(x,z,r,n)] for d,r in profile]
        self.m.loft(mat,rings,closed=closed)
        for k,((d,r),(e,t)) in enumerate(zip(profile,profile[1:]+profile[:int(closed)])):
            if abs(d-e)<1e-6:
                self.m.surface[first+k*n:first+(k+1)*n]=[(mat,False)]*n

    def band(self,mat,w,h,r,profile):
        rings=[[(x,-d,z) for x,z in rounded(w-2*t,h-2*t,r-t)] for d,t in profile]
        first=len(self.m.faces)
        self.m.loft(mat,rings,closed=True)
        n=len(rings[0])
        for i,((d,_),(e,_)) in enumerate(zip(profile,profile[1:]+profile[:1])):
            if d==e:
                self.m.surface[first+i*n:first+(i+1)*n]=[(mat,False)]*n

    def pierced(self,mat,sections):
        """Fori passanti con bisello. Contorno esterno antiorario e fori orari."""
        m=self.m
        for k,(d,contours) in enumerate(sections):
            start=len(m.vertices)
            for loop in contours:
                m.vertices.extend(Vector((x,-d,z)) for x,z in loop)
            if k in (0,len(sections)-1):
                loops=[[Vector(p) for p in loop] for loop in contours]
                points=sum(loops,[])
                for tri in tessellate_polygon(loops):
                    a,b,c=tri
                    positive=(points[b]-points[a]).cross(points[c]-points[a])>0
                    if positive!=bool(k):
                        a,c=c,a
                    m.face((start+a,start+b,start+c),mat)
            if k:
                prev=previous
                now=start
                for loop in contours:
                    n=len(loop)
                    for i in range(n):
                        j=(i+1)%n
                        m.face((prev+i,prev+j,now+j,now+i),mat,True)
                    prev+=n
                    now+=n
            previous=start

    def finish(self,name):
        obj=self.m.finish(name,180000)
        # Interrompere la continuità del disegno da una doga all'altra,
        # mantenendo la fibra longitudinale e la stessa scala delle mappe.
        uv=obj.data.uv_layers.active.data
        offsets=[]
        for tag,end,_ in self.spans:
            index=len(offsets)
            u,v=(index*.013471%1,index*.005411%1) if tag.startswith('bar.') else (0,0)
            offsets.extend([(u,v)]*(end-index))
        for polygon in obj.data.polygons:
            metal=self.m.surface[polygon.index][0]==BRASS
            for i in polygon.loop_indices:
                if metal:
                    u,v=uv[i].uv
                    uv[i].uv=(u*1.6,v*5.5)
                else:
                    shift=offsets[obj.data.loops[i].vertex_index]
                    if shift!=(0,0):
                        uv[i].uv+=Vector(shift)
        return obj


def screw(a,key,x,z,d,angle,parent,sign=1,r=.4):
    # La testa è divisa in due calotte a D. Taglio reale, fondo scuro.
    a.lathe(INK,x,z,sorted([(d,r*.94),(d+sign*r*.11,r),(d+sign*r*.26,r*.95)]),24)
    base=a.mark(key+'.base',parent)
    for i in range(2):
        rings=[]
        for t,rho in ((.26,.87),(.45,.87),(.51,.81),(.55,.704)):
            top=pi/2-.117/rho
            section=[(r*rho*cos(theta),r*rho*sin(theta))
                     for theta in (-top+j*top/8 for j in range(17))]
            pts=turn(section,x,z,angle+i*pi)
            rings.append([(u,-d-t*sign*r,v) for u,v in pts])
        a.m.loft(BRASS,rings[::sign])
        a.mark(key+'.cap.'+str(i),base)


def sector(r1,r2,theta,angle,corner,offset):
    """Scasso curvo. I raccordi di testa seguono i tratti di raggio costante."""
    # Profilo in coordinate polari, con raggi ai quattro vertici.
    points=[]
    for i,(sr,sa) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(7):
            t=(i+j/6)*pi/2
            r=(r2-corner if sr==1 else r1+corner)+(corner+offset)*cos(t)
            q=sa*(theta-corner/r)+(corner+offset)*sin(t)/r
            points.append((r*cos(angle+q),r*sin(angle+q)))
        if i in (1,3):
            r=r1-offset if i==1 else r2+offset
            arc=theta-corner/r
            for j in range(1,21):
                q=angle+sa*arc*(1-j/10.5)
                points.append((r*cos(q),r*sin(q)))
    return points


def extrude(a,mat,x,w,profile):
    if area(profile)<0:
        profile=profile[::-1]
    a.m.loft(mat,[[(u,y,z) for y,z in profile] for u in (x-w/2,x+w/2)],False)


def dash(a,mat,x,z,d,l,w,h,angle):
    rings=[]
    for t,b in ((0,1),(h*.67,.91),(h,.56)):
        pts=turn(rounded(l,w,.43*w,1),x,z,angle)
        rings.append([(x+b*(u-x),-d-t,z+b*(v-z)) for u,v in pts])
    a.m.loft(mat,rings)


def frame(a):
    # Le tre battute delle coste serrano il filetto fra due corsi in noce.
    for mat,name,parent,d0,d1,r in (
        (WALNUT,'back',None,.4,2.52,.38),
        (BRASS,'edging','back',2.52,2.72,.071),
        (WALNUT,'case','edging',2.72,4.15,.42)):
        a.block(mat,0,0,d0,d1,220,110,13,r,14)
        a.mark(name,*([parent] if parent else []))
    a.band(WALNUT,219,109,12.5,[(4.15,.12),(4.29,0),(4.85,0),(5.16,.11),(5.40,.38),
                               (5.5,.71),(5.45,.95),(5.31,1.18),(5.12,1.28),(4.15,1.28)])
    a.mark('rim','case')
    a.block(INK,0,0,4.15,5.50,216,106,11,.17,14)
    a.mark('tray','case')
    a.band(BRASS,215.38,105.38,10.69,[(5.5,.05),(5.57,0),(5.75,0),(5.83,.07),
             (5.865,.15),(5.865,.38),(5.81,.48),(5.68,.52),(5.5,.52)])
    a.mark('fillet','tray')
    a.block(FELT,0,0,5.50,5.84,213.8,103.8,10,.143,14)
    a.mark('cloth','tray')

    # Punto sellaio a 8 mm dal bordo del feltro.
    outline=list(rounded(212.2,102.2,9.2,9))
    k=0
    for p,q in zip(outline,outline[1:]+outline[:1]):
        start=Vector(p)
        step=Vector(q)-start
        n=max(1,round(step.length/1.61))
        for i in range(n):
            x,z=start+step*((i+.5)/n)
            # Il filo entra nel panno da entrambi i lati. Non affidarsi
            # alla tangenza di un segmento piatto con il triangolo del fondo.
            u,v=step.normalized()
            arc=[(-.446,5.798,.046),(-.39,5.856,.051),(-.3,5.878,.052),
                 (.3,5.878,.052),(.39,5.856,.051),(.446,5.798,.046)]
            a.m.tube('MI_Tela',[(x+u*t,-d,z+v*t,r) for t,d,r in arc],6)
            a.mark('thread.'+str(k),'cloth')
            k+=1


def mounting(a):
    for side in (-1,1):
        x=side*39
        suffix=str(side)
        # In YZ. Due battute di 2,1 mm a quote 29 e 30,72.
        extrude(a,INK,x,36,[(-.40,30.72),(.25,30.72),(.25,29),(.46,29),
          (.46,30.89),(.36,31),(-.18,31),(-.18,34.49),(-.26,34.57),(-.4,34.57)])
        clip=a.mark('clip.'+suffix,'back')
        extrude(a,BRASS,x,36,[(1,25.4),(1,29.03),(.78,29.03),(.78,29),
          (.135,29),(.135,30.72),(-.075,30.72),(-.075,28.86),(.035,28.72),
          (.78,28.72),(.78,25.49),(.87,25.4)])
        rail=a.mark('rail.'+suffix,clip)
        for i in range(3):
            u=x+(i-1)*15
            screw(a,clip+'.screw.'+str(i),u,32.78,.18,i*1.41+side,clip,-1,.49)
            screw(a,rail+'.screw.'+str(i),u,27.05,-.78,i*2.35-side,rail,1,.49)
        px=79*side
        a.lathe(BRASS,px,-39,[(-.38,1.92),(-.33,2),(-.24,2.05),(-.17,2.01),
               (-.13,1.90),(-.07,1.77),(.17,1.77),(.2,2.20),(.29,2.26),(.4,2.26)])
        ring=a.mark('foot.'+suffix,'back')
        a.lathe('MI_Tela',px,-39,[(-1,1.65),(-.965,1.72),(-.89,1.76),(-.41,1.76),(-.38,1.73)])
        a.mark('pad.'+suffix,ring)
    # Filetto interno sul dorso, fuori dall’area dei quattro supporti.
    a.band(BRASS,214,104,10,[(-.001,.041),(.026,0),(.4,0),(.4,.26),
                             (.071,.26),(.008,.20),(-.001,.16)])
    a.mark('verso','back')


def waveform(a):
    a.block(INK,0,0,5.84,6.14,146.8,1.08,.48,.116,6)
    a.mark('axis.dark','cloth')
    a.block(BRASS,0,0,6.14,6.28,146,.19,.085,.051,3)
    a.mark('axis.line','axis.dark')
    for i in range(-19,20):
        x=i*3.86
        h=6+(.55+.45*cos(i*1.52))*(54-25*abs(i/19)+17*cos(i*.42))
        depth=7.21+.53*(h/77)+.28*cos(i*.93)+.19*sin(i*1.436)
        mat=AMBER if (i+21)%6<2 else OAK
        for sign in (-1,1):
            z=sign*(h/4+1.25)
            key=f'{i}.{sign}'
            a.block(mat,x,z,5.84,depth,2.52,h/2,1.228,.267,7)
            bar=a.mark('bar.'+key,'cloth')
            a.lathe(BRASS,x,sign*2.57,[(depth,.315),(depth+.068,.315),
                (depth+.118,.278),(depth+.154,.206),(depth+.162,.149)],16)
            a.mark('inlay.'+key,bar)


def flange(a,x,phase):
    # Le tre sedi della chiave e le tre finestre sono passanti.
    sections=[]
    for d,trim in ((7.26,.055),(7.315,0),(7.45,0),(7.495,.017),(7.51,.055)):
        bore=[]
        for i in range(3):
            mid=phase+i*tau/3+pi/3
            notch=[(-.159,2.80),(-.132,2.834),(-.112,3.124),(-.081,3.20),
                   (.081,3.20),(.112,3.124),(.132,2.834),(.159,2.80)]
            for j in range(1,21):
                notch.append((.159+(tau/3-.318)*j/21,2.8))
            bore.extend((x+(r+trim)*cos(mid+t),(r+trim)*sin(mid+t)) for t,r in notch)
        loops=[circle(x,0,11.38-trim,112),bore[::-1]]
        for k in range(3):
            arc=sector(5.25,10.06,.766,phase+k*tau/3,.74,trim)
            loops.append([(x+u,v) for u,v in reversed(arc)])
        sections.append((d,loops))
    a.pierced(BRASS,sections)


def reel(a,side):
    x=side*90
    key='reel.'+str(side)
    phase=1.41 if side<0 else -.42
    # La controflangia piena rimane solidale al pannello.
    a.lathe(INK,x,0,[(5.84,11.27),(5.895,11.39),(5.99,11.39),(6.03,11.34)],96)
    lower=a.mark(key+'.back','cloth')
    a.lathe(BRASS,x,0,[(6.03,11.26),(6.075,11.26),(6.14,11.19),(6.14,10.87),(6.03,10.82)],96,True)
    a.mark(key+'.lower.lip',lower)
    # Gli strati affiorano a raggi diversi sullo stesso avvolgimento.
    r=9.68 if side<0 else 7.48
    a.lathe(OXIDE,x,0,[(6.03,r-.06),(6.09,r),(7.024,r),(7.09,r-.053)],96)
    spool=a.mark(key+'.tape',lower)
    for i in range(1,1+int((r-5.22)/.235)):
        radius=r-.235*i
        a.lathe(OXIDE if i%5 else WALNUT,x,0,[(7.09,radius+.053),(7.119,radius+.03),
            (7.12,radius-.026),(7.09,radius-.053)],80,True)
        a.mark(key+'.turn.'+str(i),spool)
    a.lathe(INK,x,0,[(7.09,4.95),(7.21,4.95),(7.26,4.87)],80)
    hub=a.mark(key+'.hub',spool)
    flange(a,x,phase)
    top=a.mark(key+'.plate',hub)
    a.lathe(INK,x,0,[(7.51,11.047),(7.524,11.025),(7.524,10.945),(7.51,10.92)],112,True)
    a.mark(key+'.rim',top)
    for k in range(3):
        t=phase+k*tau/3
        screw(a,key+'.bolt.'+str(k),x+3.983*cos(t),3.983*sin(t),7.51,t+.735,top)
        b=t+pi/3
        for j in (-1,0,1):
            rho=8.32 if j==0 else 8.29
            theta=b+j*.053
            dash(a,INK,x+rho*cos(theta),rho*sin(theta),7.51,1.81 if j==0 else 1.15,.187,.05,theta)
            a.mark(key+f'.mark.{k}.{j}',top)
    a.lathe(INK,x,0,[(7.26,2.68),(7.565,2.68),(7.67,2.632),(7.71,2.5)],72)
    adapter=a.mark(key+'.adapter',hub)
    # Grip con 64 coste. La gola e la boccola hanno una battuta separata.
    rings=[]
    for d,r,scale in ((7.71,2.375,0),(7.766,2.407,1),(8.064,2.407,1),(8.113,2.323,0)):
        rings.append([(x+(r-.068*(i%2)*scale)*cos(tau*i/128),-d,(r-.068*(i%2)*scale)*sin(tau*i/128))
                      for i in range(128)])
    a.m.loft(BRASS,rings,False)
    knob=a.mark(key+'.grip',adapter)
    a.lathe(BRASS,x,0,[(8.113,2.288),(8.166,2.332),(8.257,2.331),(8.313,2.263),(8.33,2.114),
           (8.307,2.017),(8.16,1.812),(8.113,1.785)],72,True)
    a.mark(key+'.bell',knob)
    a.lathe(ENAMEL,x,0,[(8.113,1.751),(8.271,1.751),(8.339,1.68),(8.381,1.54),(8.39,1.3)],64)
    cap=a.mark(key+'.cap',knob)
    dash(a,BRASS,x+.723*cos(phase),.723*sin(phase),8.39,.9,.154,.059,phase)
    a.mark(key+'.needle',cap)

    for i in range(10):
        theta=i*tau/10
        px,pz=x+15*cos(theta),15*sin(theta)
        a.lathe(BRASS,px,pz,[(5.84,.646),(5.914,.69),(6.044,.673),(6.111,.591)],24)
        foot=a.mark(f'bead.{side}.{i}.seat','cloth')
        a.lathe(CERAMIC,px,pz,[(6.111,.5),(6.204,.5),(6.288,.449),(6.346,.33),(6.369,.205)],24)
        a.mark(f'bead.{side}.{i}',foot)


def build(name,record=None):
    a=Relief(record)
    frame(a)
    mounting(a)
    waveform(a)
    for sign in (-1,1):
        reel(a,sign)
    return a.finish(name)


if __name__ == '__main__':
    export_static(__file__,build)
