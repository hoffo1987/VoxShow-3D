"""La voce e Il traghetto. Origine comune fra le opere, fronte verso −Y, quote in cm."""
from math import cos, sin, tau, pi, atan2, radians, degrees, dist
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from regia import Rack, FRONT, GOLD, DARK, TEAL, RUBBER, FINISHES
from mathutils import Vector

WOOD='MI_NoceCornice'
ART, MOUNT, CORE = 'MI_Schermo','MI_Cotone','MI_Anima'
BACK, TAG, TAPE = 'MI_Kraft','MI_Edizione','MI_NastroCarta'
SHADES={
    **FINISHES, WOOD:((1,1,1),.334,0.), ART:((1,1,1),.824,0.), MOUNT:((.92,.832,.66),.83,0.),
    CORE:((.992,.947,.818),.87,0.), BACK:((.337,.171,.089),.86,0.),
    TAPE:((.526,.326,.168),.73,0.), TAG:((1,1,1),.74,0.)
}
W,H=33.,41.5
CENTER=1.


def frame(m,x,index):
    # Quattro listelli distinti, con battuta a L. Si risale dal dorso
    # lungo il fianco esterno fino al toro e alla scozia scavati nel noce.
    wood=[(1.59,1.43),(.12,1.43),(.062,1.411),(.018,1.362),(0,1.31),
          (0,-1.908),(.019,-1.994),(.092,-2.083),(.156,-2.132),(.18,-2.184),
          (.204,-2.239),(.257,-2.293),(.33,-2.325),(.412,-2.33),
          (.498,-2.311),(.542,-2.278),(.617,-2.195),(.686,-2.179),
          (.789,-2.165),(.947,-2.124),(1.127,-2.073),(1.276,-2.053),
          (1.446,-2.05),(1.563,-2.068),(1.655,-2.102),(1.705,-2.149),
          (1.764,-2.171),(1.83,-2.172),(1.904,-2.141),(1.943,-2.106),
          (1.98,-2.045),(1.98,-1.802),(1.65,-1.802),(1.65,1.365)]
    line=[(.59,-2.165),(.59,-2.216),(.606,-2.231),(.678,-2.231),(.695,-2.216),(.695,-2.157)]
    enamel=[(1.954,-1.802),(1.954,-2.032),(1.975,-2.074),(2.01,-2.087),
            (2.24,-2.087),(2.259,-2.055),(2.259,-1.802)]
    lip=[(2.241,-1.802),(2.241,-2.066),(2.27,-2.122),(2.313,-2.157),(2.365,-2.169),
         (2.464,-2.169),(2.505,-2.156),(2.549,-2.119),(2.577,-2.055),
         (2.577,-1.964),(2.541,-1.816),(2.502,-1.802)]
    seal=[(1.87,-1.801),(2.542,-1.801),(2.547,-1.78),(1.87,-1.78)]
    corners=((1,1),(1,-1),(-1,-1),(-1,1))
    for j,(sx,sz) in enumerate(corners):
        nx,nz=corners[(j+1)%4]
        for slot,profile in ((WOOD,wood),(GOLD,line),(TEAL,enamel),(GOLD,lip),(DARK,seal)):
            start=len(m.faces)
            def end(a,b):
                return [(x+a*(W-d-(.012 if nx!=sx else 0)),y,
                         b*(H-d-(.012 if nz!=sz else 0))) for d,y in profile]
            m.loft(slot,[end(sx,sz),end(nx,nz)],False)
            if slot==WOOD:
                # Sviluppo del noce su costa, gola e faccia a vista.
                distances=[0]
                for a,b in zip(profile,profile[1:]+profile[:1]):
                    distances.append(distances[-1]+dist(a,b))
                for i,(l,r) in enumerate(zip(distances,distances[1:])):
                    m.rails[start+i]=(j,index,x,l,r)
                    if 5<=i<=29:
                        m.surface[start+i]=(slot,True)
            if slot==GOLD:
                for i in range(len(profile)):
                    m.trim[start+i]=(j,x)
            if profile is lip:
                for i in range(1,9):
                    m.surface[start+i]=(slot,True)
        # Il fondo scuro chiude lo spiraglio fra le due estremità tagliate a 45°.
        m.box(DARK,(x+sx*(W-.819),-.233,sz*(H-.819)),(1.484,1.484,3.291),.061,.026,3,FRONT)


def edition(m,x):
    # Numero di tiratura a matita e impronta a secco nel margine, ai lati della didascalia.
    number=[[(0,.62),(.14,.68),(.378,.646),(.016,.006)],[(.036,.319),(.323,.357)],
            [(.504,-.068),(.747,.78)],[(.88,.565),(.968,.692),(1.142,.693),(1.205,.589),
                                      (1.15,.423),(.809,.011),(.98,.066),(1.143,.053)],
            [(1.74,.676),(1.453,.656),(1.347,.391),(1.54,.454),(1.675,.398),
             (1.662,.214),(1.55,.064),(1.395,.009),(1.293,.07)]]
    for j,stroke in enumerate(number):
        if j>=3:
            for _ in range(2):
                stroke=[stroke[0]]+[tuple((1-t)*u+t*v for u,v in zip(a,b)) for a,b in zip(stroke,stroke[1:]) for t in (.18,.82)]+[stroke[-1]]
        m.tube(DARK,[(x-26.86+1.23*u,-1.521,-38.038+1.23*v+.024*u,.019+.003*sin(u*6))
                     for u,v in stroke],7)
    a,b=x+25.976,-37.459
    for r in (1.064,.938):
        m.collar(CORE,(a,-1.533,b),(0,1,0),r,r-.042,.039,72)
    for k in range(-3,4):
        h=(1.288,.88,1.03,.51)[abs(k)]
        m.box(CORE,(a+k*.187,-1.537,b),(.111,h,.048),.054,.015,4,FRONT)


def print_set(m,x):
    edition(m,x)
    # Il bordo inferiore del cartoncino è più largo di quello superiore.
    corners=((1,1),(1,-1),(-1,-1),(-1,1))
    def ring(profile,slots):
        first=len(m.faces)
        rings=[[(x+a*w,y,offset+b*h) for w,h,offset,y in profile] for a,b in corners]
        m.loft(slots[0],rings,False,closed=True)
        for j in range(4):
            for i,slot in enumerate(slots):
                m.surface[first+j*len(slots)+i]=(slot,False)
    ring([(31.225,39.725,0,-1.361),(31.225,39.725,0,-1.521),
          (27.972,36.267,CENTER,-1.521),(27.812,36.107,CENTER,-1.361)],
         [CORE,MOUNT,CORE,CORE])
    ring([(31.209,39.71,0,-1.26),(31.209,39.71,0,-1.36),
          (27.624,35.919,CENTER,-1.36),(27.524,35.819,CENTER,-1.26)],
         [TEAL,TEAL,CORE,BACK])
    # Foglio stampato, supporto neutro e dorso in fibra.
    m.box(ART,(x,-1.241,CENTER),(56.08,.036,72.7))
    m.box(CORE,(x,-1.157,0),(62.46,.13,79.48))
    m.box(CORE,(x,-.06,0),(62.42,2.064,79.42))
    m.box(BACK,(x,1.197,0),(62.435,.448,79.441))
    for a in (-1,1):
        m.box(TAPE,(x+a*30.851,1.442,0),(1.88,80.34,.04),.055,.009,3,FRONT)
        m.box(TAPE,(x,1.466,a*39.268),(63.531,1.90,.035),.046,.009,3,FRONT)
    # Etichetta dell'edizione e alone chiaro del bordo del foglio gommato.
    m.box(CORE,(x,1.434,-20),(14.128,7.128,.026),.089,.01,4,FRONT)
    m.box(TAG,(x,1.451,-20),(14,7,.011),.046,.004,3,FRONT)


def bolt(m,x,z,y,r,angle):
    m.rod(DARK,(x,1.28,z),(x,y+.076,z),r*.472,16)
    m.collar(DARK,(x,y+.025,z),(0,1,0),r*1.173,r*.515,.052,22)
    # Intaglio a croce realmente scavato. Perimetri corrispondenti fino al fondo brunito.
    rings=[]
    sides=36
    for level,radius in ((-.06,.75),(.19,.984),(.31,1),(.42,.929),(.503,.79),
                         (.545,.713),(.556,.659),(.509,.596),(.199,.479)):
        ring=[]
        for i in range(sides):
            a=tau*i/sides
            d=radius if len(rings)<6 else min(radius,.12/max(1e-5,min(abs(cos(a)),abs(sin(a)))))
            t=a+radians(angle)
            ring.append((x+r*d*cos(t),y+level*r,z-r*d*sin(t)))
        rings.append(ring)
    start=len(m.faces)
    m.loft(GOLD,rings,True)
    for i in range(start+7*sides,start+8*sides):
        m.surface[i]=(DARK,False)
    # Ventaglio al fondo della croce per evitare triangoli di area nulla sui tratti diritti.
    edge=m.faces.pop()
    m.surface.pop()
    tip=len(m.vertices)
    m.vertices.append(Vector((x,y+.157*r,z)))
    for a,b in zip(edge,edge[1:]+edge[:1]):
        m.face((a,b,tip),DARK)


def back(m,x,index):
    # Quattro tamponi adesivi alla quota esatta della parete.
    for a in (-1,1):
        for b in (-1,1):
            u,v=x+a*32.068,b*40.55
            m.tube(RUBBER,[(u,y,v,r) for y,r in ((1.429,.543),(1.486,.617),(1.633,.615),
                    (1.916,.485),(1.979,.438),(2.,.397))],28)
            m.collar(DARK,(u,1.557,v),(0,1,0),.63,.589,.086,28)
    # I fermagli girevoli premono sul bordo sigillato.
    def clip(u,v,angle,j):
        a=radians(angle)
        m.box(DARK,(u+.673*cos(a),1.536,v+.673*sin(a)),(2.488,.821,.103),
              .365,.039,6,(90,-angle,0))
        m.box(GOLD,(u+1.223*cos(a),1.589,v+1.223*sin(a)),(.804,.203,.073),
              .093,.029,3,(90,-angle,0))
        bolt(m,u,v,1.58,.286,angle+17*j+11*index)
    for side in (-1,1):
        for k,z in enumerate((-31.,-4.,30.)):
            clip(x+side*32.222,z,90+90*side,side*k+4)
        for k,t in enumerate((-17.,17.)):
            clip(x+t,side*40.73,-90*side,k+2)
    # Due anelli a D col capo avvolto attorno al filo teso.
    anchors=[]
    for side in (-1,1):
        u=x+side*32.271
        v=13.12
        angle=atan2(12.,30.)
        co,si=cos(angle),sin(angle)
        def local(a,b,y):
            return (u-side*(a*co-b*si),y,v+a*si+b*co)
        m.box(GOLD,local(.479,0,1.535),(1.944,1.216,.196),.483,.052,6,
              (90,-degrees(angle) if side<0 else degrees(angle),0))
        bolt(m,u,v,1.638,.328,27+19*side+5*index)
        hinge=Vector(local(1.367,0,1.718))
        m.collar(GOLD,hinge,Vector(local(1.367,1,1.718))-hinge,.188,.115,1.205,24)
        loop=[(1.367,0),(1.367,-.617)]
        for j in range(9):
            a=pi+pi*.5*j/8
            loop.append((1.633+.266*cos(a),-.689+.266*sin(a)))
        for j in range(29):
            a=-pi/2+pi*j/28
            loop.append((1.792+1.018*cos(a),.955*sin(a)))
        for j in range(9):
            a=pi/2+pi*.5*j/8
            loop.append((1.633+.266*cos(a),.689+.266*sin(a)))
        loop.extend([(1.367,.617),(1.367,.012)])
        m.tube(GOLD,[(*local(a,b,1.718),.092) for a,b in loop],10)
        # Otto spire sul cavo come nella fotografia LION.
        turns=[(2.92,-.069,1.85),(2.762,-.067,1.879),(2.661,-.039,1.798),
               (2.65,0,1.694),(2.711,.036,1.606),(2.838,.069,1.574),(2.981,.072,1.615)]
        for j in range(105):
            a=j*tau/13
            turns.append((3.073+.102*j/13,.091*cos(a),1.718+.091*sin(a)))
        m.tube(GOLD,[(*local(a,b,h),.043) for a,b,h in turns],8)
        anchors.append(local(2.904,0,1.718))
    # Raccordo in sommità del filo teso.
    px,py,pz=anchors[0]
    peak=pz+(x-px)*.4
    m.tube(GOLD,[(*anchors[0],.044),(x-.19,py,peak-.076,.044),
                  (x,py,peak-.032,.044),(x+.19,py,peak-.076,.044),(*anchors[1],.044)],12)


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        import banco_ottico
        import serigrafie_sala
        banco_ottico.metal(fabric_folder)
        serigrafie_sala.generate(fabric_folder)
    m=Rack()
    m.rails={}
    m.trim={}
    for index,x in enumerate((-40,40)):
        for part,args in ((frame,(index,)),(print_set,()),(back,(index,))):
            start=len(m.vertices)
            part(m,x,*args)
            if sections is not None:
                sections[index,part.__name__]=range(start,len(m.vertices))
    obj=m.coat(name,SHADES,95000)
    mesh=obj.data
    uv=mesh.uv_layers.active.data
    for p in mesh.polygons:
        slot=mesh.materials[p.material_index].name
        side=1 if p.center.x>0 else -1
        for k,i in enumerate(p.loop_indices):
            pt=mesh.vertices[mesh.loops[i].vertex_index].co
            u,v=uv[i].uv
            a,b,c=pt*100
            if p.index in m.rails:
                j,index,x,l,r=m.rails[p.index]
                u=.5+(c if j%2==0 else a-x)/88
                v=.006+(4*index+j)*.124+(.117 if j%2==0 else 0)
                v+=(l if k in (0,3) else r)*(-1 if j%2==0 else 1)/106
            elif p.index in m.trim:
                j,x=m.trim[p.index]
                u=(c if j%2==0 else a-x)/23
                v=(abs(a-x) if j%2==0 else abs(c))/23+b/28
            elif slot==ART and abs(p.normal.y)>.99:
                u,v=.5+side*.25+(a-40*side)/112.5,.5+(c-CENTER)/73.125
            elif slot==TAG and abs(p.normal.y)>.99:
                u,v=.5-(a-40*side)/14,.5-side*.25+(c+20)/14
            else:
                scale=8.332 if slot in (MOUNT,CORE,TAPE,BACK) else 5
                u,v=u*scale,v*scale
            uv[i].uv=(u,v)
    return obj


if __name__=="__main__":
    export_model(__file__,build,with_textures=True)
